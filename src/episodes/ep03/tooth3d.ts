/**
 * Ep03 · procedural 3D mandibular first molar (signed distance fields → marching cubes).
 *
 * Anatomy (simplified but proportionate, crown ≈ 11 mm MD × 10 mm BL, roots ≈ 2× crown height):
 * five cusps (MB, DB, D buccal; ML, DL lingual), central fossa and grooves, cervical constriction,
 * two roots (mesial with MB + ML canals, distal with one canal) and a furcation. Enamel only on
 * the crown, thinning to zero at the CEJ; pulp chamber with horns under the cusps.
 *
 * Every clinical state is a different SDF (cut in section, caries, MOD loss + root canal filling,
 * crown preparation, ceramic crown, onlay, direct filling). Geometry is built once per state and
 * cached; colours (tissue layers) are computed per vertex from the same fields.
 */
import * as THREE from "three";
import { MarchingCubes } from "three/examples/jsm/objects/MarchingCubes.js";

type V = [number, number, number];

/* ------------------------------------------------------------------ SDF toolkit */
const len3 = (x: number, y: number, z: number) => Math.sqrt(x * x + y * y + z * z);
const smin = (a: number, b: number, k: number) => {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};
const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);
const sstep = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const roundBox = (x: number, y: number, z: number, c: V, h: V, r: number) => {
  const qx = Math.abs(x - c[0]) - h[0] + r;
  const qy = Math.abs(y - c[1]) - h[1] + r;
  const qz = Math.abs(z - c[2]) - h[2] + r;
  return len3(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - r;
};
const ellipsoid = (x: number, y: number, z: number, c: V, r: V) => {
  const px = (x - c[0]) / r[0];
  const py = (y - c[1]) / r[1];
  const pz = (z - c[2]) / r[2];
  const k0 = len3(px, py, pz);
  const k1 = len3(px / r[0], py / r[1], pz / r[2]);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
/** Tapered capsule along a polyline (radius per point); zs squashes z (roots are wide bucco-lingually). */
const taper = (x: number, y: number, z: number, pts: V[], rs: number[], zs = 1) => {
  let best = 1e9;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i];
    const b = pts[i + 1];
    const bx = b[0] - a[0];
    const by = b[1] - a[1];
    const bz = (b[2] - a[2]) * zs;
    const px = x - a[0];
    const py = y - a[1];
    const pz = (z - a[2]) * zs;
    const t = Math.min(1, Math.max(0, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz)));
    const d = len3(px - bx * t, py - by * t, pz - bz * t) - (rs[i] + (rs[i + 1] - rs[i]) * t);
    if (d < best) best = d;
  }
  return best;
};
const capsule = (x: number, y: number, z: number, a: V, b: V, r: number) => taper(x, y, z, [a, b], [r, r]);

/* ------------------------------------------------------------------ anatomy */
const CUSPS: { c: V; r: V }[] = [
  { c: [-0.27, 0.57, 0.21], r: [0.2, 0.17, 0.2] }, // MB
  { c: [0.07, 0.59, 0.24], r: [0.2, 0.17, 0.2] }, // DB
  { c: [0.34, 0.54, 0.16], r: [0.17, 0.15, 0.17] }, // D
  { c: [-0.24, 0.61, -0.2], r: [0.21, 0.18, 0.2] }, // ML
  { c: [0.2, 0.6, -0.21], r: [0.2, 0.17, 0.2] }, // DL
];

export const crownSdf = (x: number, y: number, z: number) => {
  let c = roundBox(x, y, z, [0, 0.36, 0], [0.5, 0.25, 0.44], 0.2);
  c = smin(c, ellipsoid(x, y, z, [0, 0.03, 0], [0.42, 0.26, 0.36]), 0.15);
  for (const k of CUSPS) c = smin(c, ellipsoid(x, y, z, k.c, k.r), 0.1);
  c = smax(c, -ellipsoid(x, y, z, [0, 0.77, 0], [0.3, 0.1, 0.13]), 0.06);
  const g = Math.min(
    capsule(x, y, z, [-0.36, 0.75, 0], [0.36, 0.74, 0], 0.026),
    capsule(x, y, z, [-0.1, 0.74, 0], [-0.1, 0.63, 0.42], 0.022),
    capsule(x, y, z, [0.22, 0.73, 0.02], [0.29, 0.62, 0.36], 0.02),
    capsule(x, y, z, [0.0, 0.75, 0], [0.0, 0.66, -0.42], 0.022),
  );
  return smax(c, -g, 0.025);
};

const ROOT_M: V[] = [[-0.27, 0.06, 0], [-0.31, -0.7, 0], [-0.22, -1.36, 0]];
const ROOT_D: V[] = [[0.27, 0.06, 0], [0.31, -0.65, 0], [0.26, -1.3, 0]];
export const rootSdf = (x: number, y: number, z: number) =>
  smin(taper(x, y, z, ROOT_M, [0.21, 0.16, 0.06], 0.62), taper(x, y, z, ROOT_D, [0.2, 0.15, 0.06], 0.62), 0.05);

/** Whole tooth. */
export const toothSdf = (x: number, y: number, z: number) => smin(crownSdf(x, y, z), rootSdf(x, y, z), 0.13);

/** Enamel thickness (crown only, zero at the CEJ). */
const enamelT = (y: number) => 0.11 * sstep(0.04, 0.38, y);
export const dentinSdf = (x: number, y: number, z: number) => toothSdf(x, y, z) + enamelT(y);

const CANAL_MB: V[] = [[-0.27, 0.13, 0.06], [-0.31, -0.7, 0.06], [-0.22, -1.33, 0.04]];
const CANAL_ML: V[] = [[-0.27, 0.13, -0.08], [-0.31, -0.7, -0.08], [-0.22, -1.33, -0.06]];
const CANAL_D: V[] = [[0.27, 0.13, 0.03], [0.31, -0.65, 0.03], [0.26, -1.27, 0.02]];
export const canalSdf = (x: number, y: number, z: number) =>
  Math.min(
    taper(x, y, z, CANAL_MB, [0.05, 0.035, 0.016]),
    taper(x, y, z, CANAL_ML, [0.05, 0.035, 0.016]),
    taper(x, y, z, CANAL_D, [0.06, 0.042, 0.018]),
  );
export const chamberSdf = (x: number, y: number, z: number) => {
  let c = roundBox(x, y, z, [0, 0.21, 0], [0.31, 0.1, 0.2], 0.08);
  for (const h of [[-0.22, 0.34, 0.12], [-0.2, 0.35, -0.1], [0.1, 0.34, 0.13], [0.17, 0.35, -0.1]] as V[])
    c = smin(c, ellipsoid(x, y, z, h, [0.07, 0.09, 0.07]), 0.06);
  return c;
};
export const pulpSdf = (x: number, y: number, z: number) => smin(chamberSdf(x, y, z), canalSdf(x, y, z), 0.06);

/** Proximal caries (mesial + distal), grown by s (0..1). */
export const cariesSdf = (x: number, y: number, z: number, s: number) =>
  Math.min(
    ellipsoid(x, y, z, [-0.52, 0.47, 0.03], [0.12 + 0.2 * s, 0.1 + 0.18 * s, 0.16 + 0.12 * s]),
    ellipsoid(x, y, z, [0.52, 0.45, 0.0], [0.1 + 0.2 * s, 0.09 + 0.16 * s, 0.14 + 0.12 * s]),
  );

/** MOD cavity + access opening into the chamber (what caries removal + endodontic access leave). */
export const cavitySdf = (x: number, y: number, z: number) =>
  Math.min(
    roundBox(x, y, z, [0, 0.64, 0], [0.8, 0.24, 0.17], 0.06),
    roundBox(x, y, z, [0, 0.45, 0], [0.27, 0.3, 0.18], 0.07),
    chamberSdf(x, y, z),
  );
/** Small endodontic access only (minimal loss). */
export const accessSdf = (x: number, y: number, z: number) =>
  Math.min(roundBox(x, y, z, [0, 0.55, 0], [0.17, 0.3, 0.12], 0.06), chamberSdf(x, y, z));

/** Crown preparation: axial reduction above the finish line, flat occlusal reduction. */
const prepReduce = (y: number) => 0.075 * sstep(0.05, 0.13, y);
export const prepSdf = (x: number, y: number, z: number) => smax(toothSdf(x, y, z) + prepReduce(y), y - 0.47, 0.05);
/** Onlay preparation: only the cusps are reduced; axial walls stay. */
export const onlayPrepSdf = (x: number, y: number, z: number) => smax(toothSdf(x, y, z) + 0.05 * sstep(0.36, 0.42, y), y - 0.5, 0.05);

/* ------------------------------------------------------------------ colours */
export const COL = {
  enamel: new THREE.Color("#efe7d6"),
  enamelCervical: new THREE.Color("#e6d6b8"),
  dentin: new THREE.Color("#dcb985"),
  root: new THREE.Color("#d9bf93"),
  pulp: new THREE.Color("#b8464f"),
  gp: new THREE.Color("#d8763c"),
  caries: new THREE.Color("#3d230f"),
  cariesEdge: new THREE.Color("#9a6428"),
  core: new THREE.Color("#c9d7d9"),
  ceramic: new THREE.Color("#f4f0e8"),
  restoration: new THREE.Color("#8fd3c7"),
};

export type Paint = {
  /** caries growth (0 none … 1 deep) */
  caries?: number;
  /** canals filled with gutta-percha */
  gp?: boolean;
  /** show a vital pulp (red) */
  pulp?: boolean;
  /** core build-up colour inside the old cavity */
  core?: boolean;
  /** colour everything as one material (e.g. ceramic) */
  solid?: THREE.Color;
  /** restoration tint for this region (access/cavity) */
  fill?: "access" | "cavity";
  fillColor?: THREE.Color;
};

const tmp = new THREE.Color();
/** Soft coverage of a region (sdf < 0) over ±w, so colour boundaries are anti-aliased. */
const cover = (d: number, w = 0.011) => Math.min(1, Math.max(0, 0.5 - d / (2 * w)));
export const paintAt = (x: number, y: number, z: number, p: Paint, out: THREE.Color) => {
  if (p.solid) return out.copy(p.solid);
  // base: enamel over dentin/root
  const d = dentinSdf(x, y, z);
  out.copy(COL.enamel).lerp(COL.enamelCervical, 1 - sstep(0.06, 0.3, y));
  tmp.copy(COL.root).lerp(COL.dentin, sstep(-0.04, 0.08, y));
  out.lerp(tmp, cover(d));
  if (p.caries && p.caries > 0) {
    const c = cariesSdf(x, y, z, p.caries);
    if (c < 0.03) {
      const k = c < -0.02 ? 1 : (0.03 - c) / 0.05;
      tmp.copy(COL.caries).lerp(COL.cariesEdge, Math.min(1, Math.max(0, (c + 0.08) / 0.1)));
      out.lerp(tmp, Math.min(1, k) * 0.92);
    }
  }
  const canal = canalSdf(x, y, z);
  if (p.pulp) out.lerp(COL.pulp, cover(pulpSdf(x, y, z)));
  if (p.gp) out.lerp(COL.gp, cover(canal));
  if (p.core) out.lerp(COL.core, cover(cavitySdf(x, y, z)) * (1 - cover(canal)));
  if (p.fill) {
    const f = p.fill === "access" ? accessSdf(x, y, z) : cavitySdf(x, y, z);
    out.lerp(p.fillColor ?? COL.restoration, cover(f) * (1 - cover(canal)));
  }
  return out;
};

/* ------------------------------------------------------------------ meshing */
type Sdf = (x: number, y: number, z: number) => number;
const BOUNDS = { c: [0, -0.3, 0] as V, s: [0.72, 1.22, 0.62] as V };

const cache = new Map<string, THREE.BufferGeometry>();

/** Mesh an SDF with marching cubes (cached by key). Vertex colours from `paint`. */
export const meshSdf = (key: string, sdf: Sdf, paint: Paint, res = 136): THREE.BufferGeometry => {
  const hit = cache.get(key);
  if (hit) return hit;
  const mc = new MarchingCubes(res, new THREE.MeshBasicMaterial(), false, false, 900000);
  mc.isolation = 0;
  const half = res / 2;
  const f = mc.field as Float32Array;
  const [cx, cy, cz] = BOUNDS.c;
  const [sx, sy, sz] = BOUNDS.s;
  for (let k = 0; k < res; k++) {
    const z = ((k - half) / half) * sz + cz;
    for (let j = 0; j < res; j++) {
      const y = ((j - half) / half) * sy + cy;
      for (let i = 0; i < res; i++) {
        const x = ((i - half) / half) * sx + cx;
        // cheap reject far from the tooth
        f[i + j * res + k * res * res] = Math.abs(x) > 0.7 || Math.abs(z) > 0.6 || y > 0.86 || y < -1.46 ? -0.2 : -sdf(x, y, z);
      }
    }
  }
  mc.update();
  const n = mc.count;
  const pos = new Float32Array(n * 3);
  const nor = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  const P = mc.positionArray as Float32Array;
  const N = mc.normalArray as Float32Array;
  const c = new THREE.Color();
  for (let v = 0; v < n; v++) {
    const x = P[v * 3] * sx + cx;
    const y = P[v * 3 + 1] * sy + cy;
    const z = P[v * 3 + 2] * sz + cz;
    let nx = N[v * 3] / sx;
    let ny = N[v * 3 + 1] / sy;
    let nz = N[v * 3 + 2] / sz;
    const l = Math.hypot(nx, ny, nz) || 1;
    nx /= l;
    ny /= l;
    nz /= l;
    pos[v * 3] = x;
    pos[v * 3 + 1] = y;
    pos[v * 3 + 2] = z;
    nor[v * 3] = nx;
    nor[v * 3 + 1] = ny;
    nor[v * 3 + 2] = nz;
    paintAt(x - nx * 0.012, y - ny * 0.012, z - nz * 0.012, paint, c);
    col[v * 3] = c.r;
    col[v * 3 + 1] = c.g;
    col[v * 3 + 2] = c.b;
  }
  mc.geometry.dispose();
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  cache.set(key, g);
  return g;
};

/** Re-colour an existing geometry with another paint (no re-meshing). */
export const repaint = (key: string, base: THREE.BufferGeometry, paint: Paint): THREE.BufferGeometry => {
  const hit = cache.get(key);
  if (hit) return hit;
  const g = base.clone();
  const pos = g.getAttribute("position") as THREE.BufferAttribute;
  const nor = g.getAttribute("normal") as THREE.BufferAttribute;
  const col = new Float32Array(pos.count * 3);
  const c = new THREE.Color();
  for (let v = 0; v < pos.count; v++) {
    paintAt(pos.getX(v) - nor.getX(v) * 0.012, pos.getY(v) - nor.getY(v) * 0.012, pos.getZ(v) - nor.getZ(v) * 0.012, paint, c);
    col[v * 3] = c.r;
    col[v * 3 + 1] = c.g;
    col[v * 3 + 2] = c.b;
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  cache.set(key, g);
  return g;
};

/* ------------------------------------------------------------------ the clinical states */
/** Section plane (mesio-distal, through the distal canal and the mesio-buccal canal). */
export const CUT_Z = 0.06;
const cut = (sdf: Sdf): Sdf => (x, y, z) => Math.max(sdf(x, y, z), z - CUT_Z);
const minus = (a: Sdf, b: Sdf, k = 0.02): Sdf => (x, y, z) => smax(a(x, y, z), -b(x, y, z), k);
const intersect = (a: Sdf, b: Sdf): Sdf => (x, y, z) => Math.max(a(x, y, z), b(x, y, z));

const lostTooth: Sdf = minus(toothSdf, cavitySdf, 0.03);
const cariedSection = cut(toothSdf);
/** Ceramic crown: the original contour minus the preparation, ending at the finish line (y≈0.06). */
const crownShell: Sdf = (x, y, z) => smax(smax(toothSdf(x, y, z) - 0.006, -prepSdf(x, y, z), 0.01), 0.058 - y, 0.008);

export const G = {
  intact: () => meshSdf("intact", toothSdf, {}),
  section: () => meshSdf("section", cariedSection, { pulp: true }),
  sectionCaries: (s: 1 | 2) => repaint(`sectionCaries${s}`, G.section(), { pulp: true, caries: s === 1 ? 0.45 : 1 }),
  lostSection: () => meshSdf("lostSection", cut(lostTooth), { gp: true }),
  lost: () => meshSdf("lost", lostTooth, { gp: true }),
  /** the structure that was lost (ghost) */
  lostVolume: () => meshSdf("lostVolume", intersect(toothSdf, (x, y, z) => cavitySdf(x, y, z) + 0.004), { solid: COL.restoration }, 112),
  prep: () => meshSdf("prep", prepSdf, { core: true, gp: true }),
  crown: () => meshSdf("crown", crownShell, { solid: COL.ceramic }),
  /** comparison: minimal loss + direct filling */
  direct: () => meshSdf("direct", toothSdf, { fill: "access", fillColor: COL.restoration }, 120),
  /** comparison: moderate loss + onlay */
  onlayBase: () => meshSdf("onlayBase", (x, y, z) => onlayPrepSdf(x, y, z), { core: true }, 120),
  onlay: () => meshSdf("onlay", (x, y, z) => smax(smax(toothSdf(x, y, z) - 0.004, -onlayPrepSdf(x, y, z), 0.01), 0.37 - y, 0.01), { solid: COL.restoration }, 120),
  /** comparison: extensive loss + full crown */
  crownTeal: () => meshSdf("crownTeal", crownShell, { solid: COL.restoration }, 120),
  prepSmall: () => meshSdf("prepSmall", prepSdf, { core: true }, 120),
};
