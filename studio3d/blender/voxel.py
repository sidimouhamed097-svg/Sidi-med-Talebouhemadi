"""
Dt Sidi Studio · 3D library · volumetric (voxel) tools for clinical sequences.

Licensed tooth meshes are turned into voxel solids. That way clinical procedures (access cavity, canal
shaping, sections) are real boolean operations on the real anatomy, and each stage is re-meshed with
marching cubes and coloured by tissue (enamel / dentin / pulp) on every cut face.

  mesh_arrays(objs)                       world-space vertices + triangles (welded)
  voxelize(P, F, origin, step, shape)     inside test by ray parity along z (closed or nearly closed meshes)
  majority_voxelize(...)                  parity along x, y and z, majority vote (meshes with small holes)
  to_mesh(name, vol, origin, step, colfn) marching cubes → Blender mesh with a "Col" vertex colour
  grid_points(origin, step, shape)        voxel centre coordinates
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def mesh_arrays(objs, weld=1e-5):
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    P = np.array([v.co[:] for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return P, F


def _parity(bvh, origin, step, shape, axis):
    """inside-mask by casting rays along one axis through every voxel column"""
    nx, ny, nz = shape
    inside = np.zeros(shape, bool)
    axes = [0, 1, 2]
    a1, a2 = [k for k in axes if k != axis]
    d = Vector([1.0 if k == axis else 0.0 for k in axes])
    lo = origin[axis] - step
    n_axis = shape[axis]
    coords_axis = origin[axis] + step * np.arange(n_axis)
    for i in range(shape[a1]):
        for j in range(shape[a2]):
            p = [0.0, 0.0, 0.0]
            p[a1] = origin[a1] + step * i
            p[a2] = origin[a2] + step * j
            p[axis] = lo
            o = Vector(p)
            hits = []
            for _ in range(64):
                loc, nrm, idx, dist = bvh.ray_cast(o, d)
                if loc is None:
                    break
                hits.append(loc[axis])
                o = loc + d * 1e-5
            if len(hits) < 2:
                continue
            col = np.zeros(n_axis, bool)
            for k in range(0, len(hits) - 1, 2):
                col |= (coords_axis > hits[k]) & (coords_axis < hits[k + 1])
            idx = [slice(None)] * 3
            idx[a1] = i
            idx[a2] = j
            inside[tuple(idx)] = col
    return inside


def voxelize(P, F, origin, step, shape, axis=2):
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    return _parity(bvh, np.asarray(origin, float), step, tuple(shape), axis)


def majority_voxelize(P, F, origin, step, shape):
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    o = np.asarray(origin, float)
    votes = sum(_parity(bvh, o, step, tuple(shape), a).astype(np.int8) for a in (0, 1, 2))
    return votes >= 2


def grid_points(origin, step, shape):
    ix = [origin[k] + step * np.arange(shape[k]) for k in range(3)]
    return np.meshgrid(*ix, indexing="ij")


def to_mesh(name, vol, origin, step, colfn=None, smooth=1.0, level=0.5):
    """marching cubes of a (boolean or float) volume; colfn(points Nx3) → Nx3 linear RGB"""
    from scipy.ndimage import gaussian_filter
    from skimage.measure import marching_cubes

    v = vol.astype(np.float32)
    if smooth:
        v = gaussian_filter(v, smooth)
    v = np.pad(v, 1)
    verts, faces, _, _ = marching_cubes(v, level)
    verts = (verts - 1) * step + np.asarray(origin)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces[:, ::-1].tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if colfn is not None:
        c = np.clip(colfn(verts), 0, 1)
        if c.shape[1] == 3:  # RGB, or RGBA (alpha carries a per-vertex gloss for mat_surface)
            c = np.concatenate([c, np.ones((len(c), 1))], 1)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", c.ravel().astype(np.float32))
    return me


def sample(vol, origin, step, pts, order=1):
    """trilinear sample of a volume at world points"""
    from scipy.ndimage import map_coordinates

    q = (np.asarray(pts) - np.asarray(origin)) / step
    return map_coordinates(vol.astype(np.float32), q.T, order=order, mode="nearest")


def sdf_from_mesh(P, F, origin, step, inside, band=3.0):
    """signed distance (mm, negative inside) with sub-voxel accuracy near the surface:
    exact nearest-triangle distance (BVH) inside a narrow band, Euclidean distance transform elsewhere"""
    from scipy.ndimage import distance_transform_edt

    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    d_in = distance_transform_edt(inside) * step
    d_out = distance_transform_edt(~inside) * step
    sdf = np.where(inside, -d_in, d_out).astype(np.float32)
    idx = np.argwhere(np.abs(sdf) < band * step)
    pts = np.asarray(origin) + idx * step
    out = np.empty(len(pts), np.float32)
    for i, p in enumerate(pts):
        loc, nrm, fi, dist = bvh.find_nearest(Vector(p))
        out[i] = dist if dist is not None else band * step
    sgn = np.where(inside[tuple(idx.T)], -1.0, 1.0)
    sdf[tuple(idx.T)] = out * sgn
    return sdf


def sdf_mesh(name, sdf, origin, step, colfn=None, level=0.0):
    """marching cubes of a signed distance field (no smoothing needed)"""
    from skimage.measure import marching_cubes

    v = np.pad(sdf, 1, constant_values=float(sdf.max()))
    verts, faces, _, _ = marching_cubes(v, level)
    verts = (verts - 1) * step + np.asarray(origin)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces[:, ::-1].tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if colfn is not None:
        c = np.clip(colfn(verts), 0, 1)
        if c.shape[1] == 3:  # RGB, or RGBA (alpha carries a per-vertex gloss for mat_surface)
            c = np.concatenate([c, np.ones((len(c), 1))], 1)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", c.ravel().astype(np.float32))
    return me
