"""v3 step 1/3: merge every mesh of a micro-CT GLB (Melbourne Dental School export) into one V, F array.
bvenv/bin/python mel_merge.py <model.glb> <out.npz>"""
import bpy, sys, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
Vs, Fs, n = [], [], 0
for ob in bpy.context.scene.objects:
    if ob.type != "MESH": continue
    me = ob.data
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    V = (np.array(ob.matrix_world) @ np.c_[V, np.ones(len(V))].T).T[:, :3]
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T)
    Vs.append(V); Fs.append(T.reshape(-1, 3) + n); n += len(V)
V = np.concatenate(Vs); F = np.concatenate(Fs)
print("objects", len(Vs), "V", len(V), "F", len(F), "min", V.min(0).round(1), "max", V.max(0).round(1))
np.savez_compressed(sys.argv[2], V=V.astype(np.float32), F=F.astype(np.int32))
