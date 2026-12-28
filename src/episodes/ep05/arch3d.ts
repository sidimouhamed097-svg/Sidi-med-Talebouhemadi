/**
 * Ep05 · procedural mixed dentition of a 6-year-old (lower arch), built with signed distance fields
 * and marching cubes (the Ep03 technique, evolved: any bounds, any paint, more tooth types).
 *
 * Units: 1 unit ≈ 11 mm. Each tooth is modelled in its own frame: CEJ at y = 0, +y occlusal,
 * +x distal, +z buccal. Proportions from standard crown/root dimensions (mandibular):
 *   primary A 4.2 mm · B 4.1 · C 5.0 · D 7.7 · E 9.9 (MD) · permanent first molar 11.2 mm.
 * Development of the first permanent molar (standard chronology): crown complete ≈ 2.5–3 y,
 * eruption ≈ 6–7 y, root complete ≈ 9–10 y. It erupts DISTAL to the second primary molar and has
 * no primary predecessor; the premolars (and the canine) develop under the primary teeth.
 */
import * as THREE from "three";
import { MarchingCubes } from "three/examples/jsm/objects/MarchingCubes.js";

export type V = [number, number, number];
type Sdf = (x: number, y: number, z: number) => number;
type PaintFn = (x: number, y: number, z: number, nx: number, ny: number, nz: number, out: THREE.Color) => void;

/* ------------------------------------------------------------------ SDF toolkit */
const len3 = (x: number, y: number, z: number) => Math.sqrt(x * x + y * y + z * z);
export const smin = (a: number, b: number, k: number) => {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};
export const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);
export const sstep = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const roundBox = (x: number, y: number, z: number, c: V, h: V, r: number) => {
  const qx = Math.abs(x - c[0]) - h[0] + r;
  const qy = Math.abs(y - c[1]) - h[1] + r;
  const qz = Math.abs(z - c[2]) - h[2] + r;
  return len3(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - r;
};
export const ellipsoid = (x: number, y: number, z: number, c: V, r: V) => {
  const px = (x - c[0]) / r[0];
  const py = (y - c[1]) / r[1];
  const pz = (z - c[2]) / r[2];
  const k0 = len3(px, py, pz);
  const k1 = len3(px / r[0], py / r[1], pz / r[2]);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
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
/** distance to a polyline (no radius), plus the arc position of the closest point */
const segDist = (x: number, y: number, z: number, a: V, b: V) => {
  const bx = b[0] - a[0];
  const by = b[1] - a[1];
  const bz = b[2] - a[2];
  const L2 = bx * bx + by * by + bz * bz;
  const t = Math.min(1, Math.max(0, ((x - a[0]) * bx + (y - a[1]) * by + (z - a[2]) * bz) / L2));
  return [len3(x - a[0] - bx * t, y - a[1] - by * t, z - a[2] - bz * t), t * Math.sqrt(L2)];
};
/** cheap value noise (for trabecular bone and plaque texture) */
const hash = (x: number, y: number, z: number) => {
  const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return s - Math.floor(s);
};
export const noise3 = (x: number, y: number, z: number) => {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fy = y - iy;
  const fz = z - iz;
  const u = fx * fx * (3 - 2 * fx);
  const v = fy * fy * (3 - 2 * fy);
  const w = fz * fz * (3 - 2 * fz);
  const l = (a: number, b: number, t: number) => a + (b - a) * t;
  return l(
    l(l(hash(ix, iy, iz), hash(ix + 1, iy, iz), u), l(hash(ix, iy + 1, iz), hash(ix + 1, iy + 1, iz), u), v),
    l(l(hash(ix, iy, iz + 1), hash(ix + 1, iy, iz + 1), u), l(hash(ix, iy + 1, iz + 1), hash(ix + 1, iy + 1, iz + 1), u), v),
    w,
  );
};

/* ------------------------------------------------------------------ permanent first molar ("6") */
/*
 * Mandibular first permanent molar, rebuilt from its anatomy (local frame: −x mesial, +x distal,
 * +z buccal, CEJ at y = 0; 1 unit ≈ 11 mm):
 *  · crown MD ≈ 11.2 mm, BL ≈ 10.5 mm, cervico-occlusal ≈ 7.5 mm; buccal height of contour in the
 *    cervical third, lingual in the middle third; buccal profile converges occlusally;
 *  · five cusps: MB, DB, D (buccal, smallest = D) and ML, DL (lingual, taller and more pointed);
 *  · central fossa, mesial/distal triangular fossae and pits, marginal ridges; central groove,
 *    MB + DB grooves (the MB groove ends in the buccal pit), lingual groove;
 *  · root trunk ≈ 3 mm, then two well-separated roots: mesial (broad bucco-lingually, grooved on
 *    its mesial and distal faces, apex curving distally) and distal (straighter); ≈ 14 mm long.
 */
type Cusp = { x: number; z: number; h: number; c: number };
const CUSPS: Cusp[] = [
  { x: -0.27, z: 0.24, h: 0.69, c: 1.55 }, // MB
  { x: 0.06, z: 0.27, h: 0.67, c: 1.6 }, // DB
  { x: 0.34, z: 0.19, h: 0.61, c: 1.9 }, // D
  { x: -0.23, z: -0.22, h: 0.75, c: 1.45 }, // ML
  { x: 0.2, z: -0.23, h: 0.73, c: 1.5 }, // DL
];
const smax2 = (a: number, b: number, k: number) => smax(a, b, k);
/** occlusal surface height (cusp cones meeting in developmental grooves, marginal ridges) */
const occH = (x: number, z: number) => {
  let h = -9;
  for (const k of CUSPS) {
    const d = Math.hypot(x - k.x, (z - k.z) * 1.05);
    // convex dome near the tip, steeper inclines toward the grooves
    h = smax2(h, k.h - k.c * 0.9 * Math.pow(d, 1.85) - 0.18 * d * d, 0.03);
  }
  // triangular ridges: from each cusp tip toward the central fossa
  for (const k of CUSPS) {
    const [dl, tl] = segDist(x, 0, z, [k.x, 0, k.z], [k.x * 0.35, 0, k.z * 0.25]);
    const L = Math.hypot(k.x * 0.65, k.z * 0.75) || 1;
    h += 0.022 * Math.exp(-((dl / 0.045) ** 2)) * (1 - 0.6 * (tl / L));
  }
  // marginal ridges (mesial, distal) bounding the triangular fossae
  const mr = (x0: number, H: number) => {
    const dz = Math.max(0, Math.abs(z) - 0.2);
    return H - 2.4 * Math.pow(Math.hypot(x - x0, dz), 1.5);
  };
  h = smax2(h, mr(-0.41, 0.6), 0.04);
  h = smax2(h, mr(0.43, 0.56), 0.04);
  return h;
};
/** fissure lines in the occlusal plane (x, z); y is computed from the surface */
const FISS_XZ: [number, number][][] = [
  [[-0.38, 0.02], [-0.18, 0.02], [0.0, 0.03], [0.2, 0.02], [0.38, 0.03]], // central groove (mesial pit → distal pit)
  [[-0.1, 0.03], [-0.1, 0.22], [-0.1, 0.4]], // mesiobuccal groove → buccal pit
  [[0.21, 0.02], [0.24, 0.2], [0.27, 0.36]], // distobuccal groove
  [[0.0, 0.03], [-0.01, -0.22], [-0.02, -0.42]], // lingual groove
];
const wig = (L: [number, number][], seed: number): [number, number][] => {
  const out: [number, number][] = [];
  for (let i = 0; i < L.length - 1; i++) {
    for (let k = 0; k < 4; k++) {
      const t = k / 4;
      const x = L[i][0] + (L[i + 1][0] - L[i][0]) * t;
      const z = L[i][1] + (L[i + 1][1] - L[i][1]) * t;
      const j = (i === 0 && k === 0 ? 0 : 1) * 0.012 * Math.sin((i * 4 + k) * 2.3 + seed);
      const dx = L[i + 1][0] - L[i][0];
      const dz = L[i + 1][1] - L[i][1];
      const n = Math.hypot(dx, dz) || 1;
      out.push([x - (dz / n) * j, z + (dx / n) * j]);
    }
  }
  out.push(L[L.length - 1]);
  return out;
};
for (let i = 0; i < FISS_XZ.length; i++) FISS_XZ[i] = wig(FISS_XZ[i], i * 1.7);
const FISS_DEPTH = 0.075; // fissure floor below the groove surface (≈ 0.8 mm: deep, narrow)
/** fissure system: central groove + buccal (MB, DB) + lingual groove; y = fissure floor */
export const FISSURES: V[][] = FISS_XZ.map((L) => L.map(([x, z]) => [x, occH(x, z) - FISS_DEPTH, z] as V));
/** central pit (where sealant starts and fissure caries is shown) */
export const PIT: V = [0.0, occH(0, 0.03) - FISS_DEPTH, 0.03];
const fissureDist = (x: number, y: number, z: number, upTo = 99) => {
  // distance to the fissure lines; upTo limits each line to an arc length from the central pit
  // (used to grow sealant along the grooves)
  let best = 1e9;
  for (let f = 0; f < FISSURES.length; f++) {
    const L = FISSURES[f];
    let acc = f === 0 ? -0.38 : 0; // the central groove grows both ways from the pit
    for (let i = 0; i < L.length - 1; i++) {
      const [d, t] = segDist(x, y, z, L[i], L[i + 1]);
      const s = Math.abs(acc + t);
      acc += len3(L[i + 1][0] - L[i][0], L[i + 1][1] - L[i][1], L[i + 1][2] - L[i][2]);
      if (s <= upTo && d < best) best = d;
    }
  }
  return best;
};
const fissure2D = (x: number, z: number) => {
  let best = 1e9;
  for (const L of FISS_XZ)
    for (let i = 0; i < L.length - 1; i++) {
      const [d] = segDist(x, 0, z, [L[i][0], 0, L[i][1]], [L[i + 1][0], 0, L[i + 1][1]]);
      if (d < best) best = d;
    }
  return best;
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** crown horizontal outline at height y: half widths (MD a, buccal bB, lingual bL) */
const outline = (y: number) => {
  const a = lerp(lerp(0.41, 0.51, sstep(0.0, 0.32, y)), 0.45, sstep(0.38, 0.72, y));
  const bB = lerp(lerp(0.37, 0.475, sstep(0.0, 0.15, y)), 0.33, sstep(0.18, 0.7, y));
  const bL = lerp(lerp(0.35, 0.45, sstep(0.0, 0.35, y)), 0.39, sstep(0.4, 0.78, y));
  return [a, bB, bL];
};
const superEll = (x: number, z: number, a: number, b: number, p = 2.5) =>
  (Math.pow(Math.pow(Math.abs(x) / a, p) + Math.pow(Math.abs(z) / b, p), 1 / p) - 1) * Math.min(a, b);
const crownBody = (x: number, y: number, z: number, slits: boolean) => {
  const [a, bB, bL] = outline(y);
  const side = superEll(x - 0.01 * Math.sign(x), z, a, z > 0 ? bB : bL);
  const h = occH(x, z);
  let c = smax(side, (y - h) * 0.72, 0.04);
  if (slits) {
    // narrow, deep V-fissures following the grooves, plus the buccal groove and pit on the buccal face
    const f = fissure2D(x, z);
    const floor = h - FISS_DEPTH;
    // fissures stay inside the occlusal table (no slit down the axial walls)
    const slit = Math.max(f - 0.008 - 0.35 * Math.max(0, y - h + 0.025), floor - y, superEll(x, z - 0.01, 0.4, 0.31));
    c = smax(c, -slit, 0.006);
    const bg = Math.min(capsule(x, y, z, [-0.1, 0.6, 0.38], [-0.1, 0.4, 0.475], 0.02), len3(x + 0.1, y - 0.38, z - 0.48) - 0.026);
    c = smax(c, -bg, 0.01);
  }
  return c;
};
export const crown6 = (x: number, y: number, z: number) => smax(crownBody(x, y, z, true), -y - 0.02, 0.02);
/** roots: trunk, then mesial (figure-8 section) and distal roots; apex curves distally */
const rootPart = (x: number, y: number, z: number, cx0: number, cx1: number, hx: number, hz: number, top: number, L: number, groove: number) => {
  const t = Math.min(1, Math.max(0, (top - y) / (L - (-top))));
  const tt = Math.min(1, Math.max(0, (top - y) / (L + top)));
  const cx = lerp(cx0, cx1, tt * tt);
  const k = 1 - 0.6 * Math.pow(tt, 1.6);
  const hxe = hx * k * (1 - groove * Math.exp(-((z / (hz * k * 0.55)) ** 2)));
  const hze = hz * (1 - 0.72 * Math.pow(tt, 1.6));
  void t;
  return (Math.hypot((x - cx) / hxe, z / hze) - 1) * Math.min(hxe, hze);
};
const ROOT_LEN = 1.3;
const roots6 = (x: number, y: number, z: number) => {
  const trunk = (Math.hypot(x / lerp(0.41, 0.4, sstep(0, -0.3, y)), z / 0.35) - 1) * 0.35;
  const tr = smax(smax(trunk, -y - 0.36, 0.08), y - 0.04, 0.02);
  const m = rootPart(x, y, z, -0.23, -0.15, 0.175, 0.33, -0.2, ROOT_LEN, 0.25);
  const d = rootPart(x, y, z, 0.24, 0.27, 0.17, 0.3, -0.2, ROOT_LEN - 0.06, 0.08);
  let r = Math.min(m, d);
  r = smax(r, y + 0.1, 0.05);
  return smin(tr, r, 0.12);
};
/** whole 6 with the root formed down to -rootLen (open apex while developing) */
export const tooth6 = (rootLen: number): Sdf => (x, y, z) => {
  if (rootLen <= 0.035) return crown6(x, y, z); // crown only, open at the cervix
  const crown = smax(crownBody(x, y, z, true), -y - 0.12, 0.04); // overlaps the trunk: seamless CEJ
  const r = smax(roots6(x, y, z), -rootLen - y, 0.03);
  return smin(crown, smax(r, y - 0.02, 0.04), 0.06);
};
const enamel6 = (y: number) => 0.12 * sstep(-0.02, 0.3, y);
const pulp6 = (x: number, y: number, z: number, rootLen: number) => {
  // young molar: large chamber with horns under the cusps, wide canals
  let c = roundBox(x, y, z, [0.02, 0.12, 0], [0.3, 0.1, 0.2], 0.08);
  for (const k of CUSPS) if (k.c < 1.8) c = smin(c, ellipsoid(x, y, z, [k.x * 0.8, 0.3, k.z * 0.7], [0.07, 0.1, 0.07]), 0.06);
  const can = Math.min(
    taper(x, y, z, [[-0.22, 0.05, 0], [-0.22, -0.6, 0], [-0.16, -1.28, 0]], [0.075, 0.06, 0.045], 0.7),
    taper(x, y, z, [[0.24, 0.05, 0], [0.26, -0.6, 0], [0.27, -1.22, 0]], [0.08, 0.065, 0.05], 0.7),
  );
  return smin(c, smax(can, -rootLen - y + 0.02, 0.02), 0.06);
};

/* ------------------------------------------------------------------ primary teeth */
const scaled = (f: Sdf, sx: number, sy: number, sz: number): Sdf => (x, y, z) => f(x / sx, y / sy, z / sz) * Math.min(sx, sy, sz);
/** primary molar crown: molar form, lower crown, shallower grooves, strong cervical bulge, narrow occlusal table */
const crownPrimary = (sx: number, sy: number, sz: number): Sdf => {
  const f = scaled((x, y, z) => {
    let c = crownBody(x, y, z, false);
    c = smin(c, ellipsoid(x, y, z, [0, 0.12, 0.05], [0.49, 0.16, 0.45]), 0.12); // cervical ridge (bulge)
    return c;
  }, sx, sy, sz);
  return (x, y, z) => smax(f(x, y, z), -y - 0.04, 0.03);
};
const primaryMolar = (sx: number, sy: number, sz: number, rootLen: number): Sdf => {
  const cr = crownPrimary(sx, sy, sz);
  const mx = 0.33 * sx;
  return (x, y, z) => {
    // thin, widely flared roots (room for the premolar germ between them), short root trunk
    const r = smin(
      taper(x, y, z, [[-mx, 0.02, 0], [-mx - 0.04, -0.22, 0], [-mx - 0.13, -rootLen, 0]], [0.14 * sx + 0.02, 0.09, 0.035], 0.6),
      taper(x, y, z, [[mx, 0.02, 0], [mx + 0.04, -0.22, 0], [mx + 0.12, -rootLen * 0.95, 0]], [0.14 * sx + 0.02, 0.09, 0.035], 0.6),
      0.06,
    );
    const trunk = roundBox(x, y, z, [0, -0.02, 0], [0.38 * sx, 0.07, 0.3 * sz], 0.06);
    return smin(cr(x, y, z), smin(trunk, r, 0.08), 0.06);
  };
};
const canineCrown = (x: number, y: number, z: number) => {
  let c = ellipsoid(x, y, z, [0, 0.22, 0], [0.235, 0.4, 0.2]);
  c = smax(c, (y - (0.6 - 0.85 * Math.abs(x + 0.02))) * 0.75, 0.05); // mesial + distal cusp ridges
  c = smax(c, -y - 0.03, 0.03);
  return c;
};
const primaryCanine: Sdf = (x, y, z) => smin(canineCrown(x, y, z), taper(x, y, z, [[0, 0.02, 0], [0, -0.5, 0], [0.04, -1.0, 0]], [0.16, 0.12, 0.04], 0.75), 0.08);
const incisorCrown = (w: number, h: number): Sdf => (x, y, z) => {
  // spade-shaped crown: convex labial face, cingulum bulge lingually, thin straight incisal edge
  let c = ellipsoid(x, y, z, [0, h * 0.42, 0.0], [w * 1.02, h * 0.78, 0.15]);
  c = smin(c, ellipsoid(x, y, z, [0, h * 0.18, -0.03], [w * 0.8, h * 0.3, 0.13]), 0.05); // cingulum
  c = smax(c, Math.abs(z + 0.01) - (0.14 - 0.11 * sstep(0.0, h, y)), 0.05); // labio-lingual taper
  c = smax(c, y - h, 0.035); // incisal edge
  c = smax(c, Math.abs(x) - (w - 0.05 * (1 - sstep(0, 0.22, y))), 0.04); // cervical constriction
  return smax(c, -y - 0.03, 0.03);
};
const primaryIncisor = (w: number, h: number, root: number): Sdf => {
  const cr = incisorCrown(w, h);
  return (x, y, z) => smin(cr(x, y, z), taper(x, y, z, [[0, 0.02, 0], [0, -root, 0.02]], [0.12, 0.035], 0.72), 0.08);
};
/** premolar germ: crown only (developing in its crypt between the primary roots) */
const premolarGerm = (s: number): Sdf => {
  const f: Sdf = (x, y, z) => {
    let c = ellipsoid(x, y, z, [0, 0.3, 0], [0.33, 0.36, 0.33]);
    c = smin(c, ellipsoid(x, y, z, [0, 0.55, 0.12], [0.16, 0.16, 0.14]), 0.1); // buccal cusp
    c = smin(c, ellipsoid(x, y, z, [0, 0.5, -0.15], [0.14, 0.12, 0.12]), 0.1); // lingual cusp
    return smax(c, 0.02 - y, 0.04);
  };
  return scaled(f, s, s, s);
};

/* ------------------------------------------------------------------ colours */
export const COL5 = {
  enamelPrimary: new THREE.Color("#f6f4ef"),
  enamelPerm: new THREE.Color("#f1e9d8"),
  cervical: new THREE.Color("#e7d6b5"),
  root: new THREE.Color("#dcc39a"),
  dentin: new THREE.Color("#ddba86"),
  pulp: new THREE.Color("#c04b58"),
  gum: new THREE.Color("#e3928f"),
  gumDeep: new THREE.Color("#c4707a"),
  gumCut: new THREE.Color("#c8707a"),
  boneCortex: new THREE.Color("#e8dcc6"),
  boneTrab: new THREE.Color("#c9a97f"),
  boneMarrow: new THREE.Color("#a8695a"),
  follicle: new THREE.Color("#c98e8f"),
  plaque: new THREE.Color("#e2cf8e"),
  stain: new THREE.Color("#6b3b16"),
  chalk: new THREE.Color("#fffaf0"),
  sealant: new THREE.Color("#f4f6ee"),
};
const tmp = new THREE.Color();
const cover = (d: number, w = 0.011) => Math.min(1, Math.max(0, 0.5 - d / (2 * w)));

/* ------------------------------------------------------------------ mesher */
const cache = new Map<string, THREE.BufferGeometry>();
export type Bounds = { c: V; s: V };
export const meshField = (key: string, sdf: Sdf, paint: PaintFn, b: Bounds, res = 120, maxPoly = 1200000): THREE.BufferGeometry => {
  const hit = cache.get(key);
  if (hit) return hit;
  const mc = new MarchingCubes(res, new THREE.MeshBasicMaterial(), false, false, maxPoly);
  mc.isolation = 0;
  const half = res / 2;
  const f = mc.field as Float32Array;
  const [cx, cy, cz] = b.c;
  const [sx, sy, sz] = b.s;
  for (let k = 0; k < res; k++) {
    const z = ((k - half) / half) * sz + cz;
    for (let j = 0; j < res; j++) {
      const y = ((j - half) / half) * sy + cy;
      for (let i = 0; i < res; i++) {
        const x = ((i - half) / half) * sx + cx;
        // keep the grid border empty so every surface closes
        f[i + j * res + k * res * res] = i < 1 || j < 1 || k < 1 || i > res - 3 || j > res - 3 || k > res - 3 ? -0.2 : -sdf(x, y, z);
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
  const e = Math.min(sx, sy, sz) / half * 0.5;
  for (let v = 0; v < n; v++) {
    const x = P[v * 3] * sx + cx;
    const y = P[v * 3 + 1] * sy + cy;
    const z = P[v * 3 + 2] * sz + cz;
    // smooth shading: normals from the field gradient (marching-cubes normals facet on anisotropic grids)
    let nx = sdf(x + e, y, z) - sdf(x - e, y, z);
    let ny = sdf(x, y + e, z) - sdf(x, y - e, z);
    let nz = sdf(x, y, z + e) - sdf(x, y, z - e);
    if (!(Math.abs(nx) + Math.abs(ny) + Math.abs(nz) > 1e-9)) {
      nx = N[v * 3] / sx;
      ny = N[v * 3 + 1] / sy;
      nz = N[v * 3 + 2] / sz;
    }
    const l = Math.hypot(nx, ny, nz) || 1;
    nx /= l;
    ny /= l;
    nz /= l;
    pos.set([x, y, z], v * 3);
    nor.set([nx, ny, nz], v * 3);
    paint(x, y, z, nx, ny, nz, c);
    col.set([c.r, c.g, c.b], v * 3);
  }
  mc.geometry.dispose();
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  cache.set(key, g);
  return g;
};

/* ------------------------------------------------------------------ tooth catalogue */
export type ToothId = "A" | "B" | "C" | "D" | "E" | "6";
type ToothDef = { w: number; sdf: (rootLen?: number) => Sdf; perm: boolean; bounds: Bounds; enamel: (y: number) => number; pulp: Sdf };
const enamelP = (y: number) => 0.06 * sstep(-0.02, 0.22, y);
const pulpScaled = (sx: number, sy: number): Sdf => (x, y, z) => {
  const c = roundBox(x, y, z, [0, 0.12 * sy, 0], [0.3 * sx, 0.1 * sy, 0.18], 0.07);
  const can = Math.min(
    taper(x, y, z, [[-0.33 * sx, 0.04, 0], [-0.33 * sx - 0.12, -0.6, 0]], [0.05, 0.02], 0.6),
    taper(x, y, z, [[0.33 * sx, 0.04, 0], [0.33 * sx + 0.11, -0.57, 0]], [0.05, 0.02], 0.6),
  );
  return smin(c, can, 0.04);
};
export const TEETH: Record<ToothId, ToothDef> = {
  A: { w: 0.38, perm: false, sdf: () => primaryIncisor(0.19, 0.45, 0.8), bounds: { c: [0, -0.15, 0], s: [0.24, 0.72, 0.2] }, enamel: enamelP, pulp: (x, y, z) => taper(x, y, z, [[0, 0.25, 0], [0, -0.75, 0]], [0.05, 0.02], 0.7) },
  B: { w: 0.37, perm: false, sdf: () => primaryIncisor(0.185, 0.47, 0.88), bounds: { c: [0, -0.18, 0], s: [0.24, 0.76, 0.2] }, enamel: enamelP, pulp: (x, y, z) => taper(x, y, z, [[0, 0.26, 0], [0, -0.82, 0]], [0.05, 0.02], 0.7) },
  C: { w: 0.46, perm: false, sdf: () => primaryCanine, bounds: { c: [0, -0.2, 0], s: [0.28, 0.86, 0.24] }, enamel: enamelP, pulp: (x, y, z) => taper(x, y, z, [[0, 0.3, 0], [0, -0.92, 0.02]], [0.06, 0.02], 0.75) },
  D: { w: 0.7, perm: false, sdf: () => primaryMolar(0.7, 0.76, 0.78, 0.68), bounds: { c: [0, -0.1, 0], s: [0.48, 0.75, 0.38] }, enamel: enamelP, pulp: pulpScaled(0.7, 0.76) },
  E: { w: 0.9, perm: false, sdf: () => primaryMolar(0.88, 0.72, 0.86, 0.78), bounds: { c: [0, -0.15, 0], s: [0.6, 0.8, 0.42] }, enamel: enamelP, pulp: pulpScaled(0.88, 0.72) },
  "6": { w: 1.02, perm: true, sdf: (L = 0.55) => tooth6(L), bounds: { c: [0, -0.3, 0], s: [0.58, 1.13, 0.52] }, enamel: enamel6, pulp: (x, y, z) => pulp6(x, y, z, 1.3) },
};

/** paint a tooth: enamel colour by type over dentin/root; section shows dentin + pulp */
const toothPaint = (id: ToothId, sdf: Sdf, opts: { section?: boolean; rootLen?: number; plaque?: number; caries?: number } = {}): PaintFn => {
  const T = TEETH[id];
  const en = T.perm ? COL5.enamelPerm : COL5.enamelPrimary;
  return (x, y, z, nx, ny, nz, out) => {
    const px = x - nx * 0.01;
    const py = y - ny * 0.01;
    const pz = z - nz * 0.01;
    out.copy(en).lerp(COL5.cervical, 1 - sstep(0.0, 0.22, y));
    out.lerp(tmp.set("#dfe3e6"), 0.35 * sstep(T.perm ? 0.55 : 0.38, T.perm ? 0.74 : 0.5, y));
    out.multiplyScalar(0.975 + 0.05 * noise3(x * 9, y * 9, z * 9));
    tmp.copy(COL5.root).lerp(COL5.dentin, sstep(-0.1, 0.04, y));
    out.lerp(tmp, cover(sdf(px, py, pz) + T.enamel(py)));
    if (opts.section) {
      const pd = id === "6" ? pulp6(px, py, pz, opts.rootLen ?? 1.3) : T.pulp(px, py, pz);
      out.lerp(COL5.pulp, cover(pd));
    }
    if (id === "6" && (opts.plaque || opts.caries)) occlusalDisease(px, py, pz, opts.plaque ?? 0, opts.caries ?? 0, out);
  };
};

/** plaque in the fissures and occlusal (pit-and-fissure) caries: enamel lesion along the fissure
 * walls (wider toward the DEJ), then spreading along the DEJ and into dentin as a cone toward the pulp */
const occlusalDisease = (x: number, y: number, z: number, plaque: number, caries: number, out: THREE.Color) => {
  const f = fissureDist(x, y, z);
  if (plaque > 0 && y > 0.45) {
    const k = cover(f - 0.03 - 0.05 * plaque, 0.02) * plaque * (0.75 + 0.25 * noise3(x * 60, y * 60, z * 60));
    out.lerp(COL5.plaque, Math.min(1, k));
  }
  if (caries > 0) {
    const dCen = Math.hypot(x - PIT[0], z - PIT[2]);
    const c1 = Math.min(1, caries / 0.45);
    const c2 = Math.max(0, (caries - 0.45) / 0.55);
    // enamel lesion: a cone along the fissure walls, widening toward the DEJ (enamel ≈ 0.11 deep)
    const depth = PIT[1] + 0.01 - y;
    if (depth > -0.03 && depth < 0.115 * c1) {
      const hw = 0.014 + 0.28 * Math.max(0, depth);
      out.lerp(COL5.chalk, cover(dCen - hw - 0.03, 0.012) * 0.7);
      out.lerp(tmp.set("#8a5a2b"), cover(dCen - hw, 0.012) * 0.85);
    }
    // dentin lesion: spreads along the DEJ, then as a cone toward the pulp
    if (c2 > 0) {
      const top = PIT[1] - 0.105;
      const bot = top - 0.2 * c2;
      if (y < top + 0.015 && y > bot) {
        const k = (y - bot) / (top - bot);
        const hw = (0.04 + 0.12 * c2) * Math.pow(Math.max(0, k), 0.7);
        out.lerp(tmp.set("#b98a4c"), cover(dCen - hw - 0.035, 0.014) * 0.75);
        out.lerp(COL5.stain, cover(dCen - hw, 0.014) * 0.9);
      }
    }
  }
};

export const toothGeo = (id: ToothId, o: { rootLen?: number; section?: boolean; plaque?: number; caries?: number; res?: number } = {}) => {
  const T = TEETH[id];
  const base = T.sdf(o.rootLen);
  const sdf: Sdf = o.section ? (x, y, z) => Math.max(base(x, y, z), z) : base;
  const key = `t${id}-${o.rootLen ?? "d"}-${o.section ? 1 : 0}-${o.plaque ?? 0}-${o.caries ?? 0}-${o.res ?? 0}`;
  return meshField(key, sdf, toothPaint(id, base, o), T.bounds, o.res ?? (id === "6" ? 132 : 96));
};
/** section of the 6 bucco-lingually through the central pit (for fissure caries); keeps x ≥ cut */
export const molarCut = (caries: number) =>
  meshField(
    `m6cut-${caries}`,
    (x, y, z) => Math.max(tooth6(1.3)(x, y, z), PIT[0] - x),
    (x, y, z, nx, ny, nz, out) => {
      toothPaint("6", tooth6(1.3), { section: true, caries })(x, y, z, nx, ny, nz, out);
    },
    { c: [0, -0.3, 0], s: [0.58, 1.1, 0.5] },
    150,
  );
export const germGeo = (s: number) =>
  meshField(`germ-${s}`, premolarGerm(s), (x, y, z, nx, ny, nz, out) => out.copy(COL5.enamelPerm).lerp(COL5.cervical, 1 - sstep(0.02, 0.25, y / s)), { c: [0, 0.3 * s, 0], s: [0.4 * s, 0.4 * s, 0.4 * s] }, 64);
export const germCutGeo = (s: number) =>
  meshField(
    `germcut-${s}`,
    (x, y, z) => Math.max(premolarGerm(s)(x, y, z), z),
    (x, y, z, nx, ny, nz, out) => {
      out.copy(COL5.enamelPerm);
      // a developing crown: enamel cap over dentin, wide open pulp (papilla) below
      const d = premolarGerm(s)(x, y, z);
      out.lerp(COL5.dentin, cover(d + 0.05 * s));
      out.lerp(COL5.follicle, cover(ellipsoid(x, y, z, [0, 0.12 * s, 0], [0.22 * s, 0.26 * s, 0.22 * s])));
    },
    { c: [0, 0.3 * s, 0], s: [0.4 * s, 0.4 * s, 0.4 * s] },
    80,
  );

/* ------------------------------------------------------------------ sealant + plaque films (on the 6) */
/** sealant grown along the fissures from the central pit; flow 0..1 */
export const sealantGeo = (flow: number) => {
  const reach = 0.05 + flow * 0.62;
  const t6 = (x: number, y: number, z: number) => crown6(x, y, z);
  return meshField(
    `seal-${flow.toFixed(3)}`,
    (x, y, z) => {
      if (y < 0.4) return 1;
      const f = fissureDist(x, y, z, reach);
      const R = 0.085;
      const thick = 0.012 + 0.02 * Math.max(0, 1 - f / R);
      const t = t6(x, y, z);
      return Math.max(-t, t - thick, f - R);
    },
    (x, y, z, nx, ny, nz, out) => out.copy(COL5.sealant),
    { c: [0, 0.6, 0], s: [0.55, 0.22, 0.5] },
    150,
  );
};
/** plaque biofilm: an irregular film collecting in the fissures; amount 0..1 */
export const plaqueGeo = (amount: number) =>
  meshField(
    `plaque-${amount.toFixed(2)}`,
    (x, y, z) => {
      if (y < 0.4) return 1;
      const f = fissureDist(x, y, z);
      const n = noise3(x * 38, y * 38, z * 38);
      const R = (0.022 + 0.04 * amount) * (0.7 + 0.6 * n);
      const t = crown6(x, y, z);
      return Math.max(-t, t - (0.006 + 0.014 * amount * n), f - R);
    },
    (x, y, z, nx, ny, nz, out) => out.copy(COL5.plaque).lerp(COL5.stain, 0.15 * noise3(x * 70, y * 70, z * 70)),
    { c: [0, 0.6, 0], s: [0.55, 0.22, 0.5] },
    140,
  );

/* ------------------------------------------------------------------ the arch */
// lower arch midline at +z, a parabola z = Z0 - K x²; teeth placed by arc length.
const Z0 = 1.2;
const K = 0.72;
const fz = (x: number) => Z0 - K * x * x;
const dfz = (x: number) => -2 * K * x;
const ARC: number[] = [];
const ARC_DX = 0.002;
for (let i = 0, s = 0; i <= 1600; i++) {
  ARC.push(s);
  const x = i * ARC_DX;
  s += Math.sqrt(1 + dfz(x + ARC_DX / 2) ** 2) * ARC_DX;
}
const xAtArc = (s: number) => {
  let lo = 0;
  let hi = ARC.length - 1;
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (ARC[m] < s) lo = m;
    else hi = m;
  }
  return (lo + (s - ARC[lo]) / (ARC[hi] - ARC[lo] || 1)) * ARC_DX;
};
const arcAtX = (x: number) => {
  const i = Math.min(ARC.length - 2, Math.max(0, Math.floor(Math.abs(x) / ARC_DX)));
  const t = Math.abs(x) / ARC_DX - i;
  return ARC[i] + (ARC[i + 1] - ARC[i]) * t;
};
export const ORDER: ToothId[] = ["A", "B", "C", "D", "E", "6"];
const GAPS: Record<ToothId, number> = { A: 0.02, B: 0.035, C: 0.03, D: 0.09, E: 0.015, "6": 0.015 }; // gap mesial of each (primate space mesial to D)
export type Place = { id: ToothId; pos: V; rotY: number; s: number; x: number };
/** right-side placement (x > 0); the left side mirrors it */
export const PLACES: Place[] = (() => {
  const out: Place[] = [];
  let s = 0.01;
  for (const id of ORDER) {
    s += GAPS[id];
    const c = s + TEETH[id].w / 2;
    s += TEETH[id].w;
    const x = xAtArc(c);
    const tx = 1 / Math.sqrt(1 + dfz(x) ** 2);
    const tz = dfz(x) * tx;
    out.push({ id, pos: [x, 0, fz(x)], rotY: Math.atan2(-tz, tx), s: c, x });
  }
  return out;
})();
export const placeOf = (id: ToothId) => PLACES.find((p) => p.id === id)!;
/** model point in a tooth's frame → world (right side; mirror = -x for the left) */
export const toWorld = (id: ToothId, p: V, yOff = 0, mirror = false): V => {
  const P = placeOf(id);
  const c = Math.cos(P.rotY);
  const s = Math.sin(P.rotY);
  const x = P.pos[0] + p[0] * c + p[2] * s;
  const z = P.pos[2] - p[0] * s + p[2] * c;
  return [mirror ? -x : x, p[1] + yOff, z];
};
const toLocal = (id: ToothId, x: number, y: number, z: number, yOff = 0): V => {
  const P = placeOf(id);
  const c = Math.cos(P.rotY);
  const s = Math.sin(P.rotY);
  const dx = x - P.pos[0];
  const dz = z - P.pos[2];
  return [dx * c - dz * s, y - yOff, dx * s + dz * c];
};
/** curve coordinates of a world point: arc length s, signed distance from the curve (+ buccal) */
const curveCoords = (x: number, z: number) => {
  const ax = Math.abs(x);
  const d = (z - fz(ax)) / Math.sqrt(1 + dfz(ax) ** 2);
  return [arcAtX(ax), d];
};

/** gingiva of the whole arch: a rounded ridge along the curve with papillae between the teeth */
const PAP = (() => {
  const p: number[] = [];
  let s = 0.01;
  for (const id of ORDER) {
    s += GAPS[id];
    p.push(s);
    s += TEETH[id].w;
  }
  p.push(s);
  return p;
})();
const SDF_CACHE = new Map<ToothId, Sdf>();
const sdfOf = (id: ToothId) => {
  let f = SDF_CACHE.get(id);
  if (!f) SDF_CACHE.set(id, (f = TEETH[id].sdf()));
  return f;
};
/** gingiva: alveolar ridge + a collar hugging each erupted tooth (scalloped margin, papillae between
 * teeth), and a mound (operculum) over the erupting 6 that its cusps break through */
const gumSdf = (half: "all" | "section"): Sdf => (x, y, z) => {
  const [s, d] = curveCoords(x, z);
  const P6 = placeOf("6");
  const sEnd = P6.s + 0.5 + 0.45;
  const mound = 0.27 * (1 - sstep(0.42, 0.8, Math.abs(s - P6.s - 0.05))) * (1 - sstep(0.25, 0.5, Math.abs(d)));
  const top = -0.1 + mound;
  const hw = 0.38 + 0.22 * sstep(-0.05, -0.9, y);
  const qx = Math.abs(d) - hw + 0.16;
  const qy = y - top + 0.16;
  let g = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - 0.16;
  const base = Math.hypot(Math.max(Math.abs(d) - 0.25, 0), Math.max(-1.0 - y, 0)) - 0.3;
  g = smax(g, base, 0.08);
  // collars around the erupted primary teeth
  if (y > -0.45 && y < 0.3) {
    for (const id of ["A", "B", "C", "D", "E"] as ToothId[]) {
      const P = placeOf(id);
      const w = TEETH[id].w;
      if (Math.abs(s - P.s) > w * 0.5 + 0.2) continue;
      const l = toLocal(id, Math.abs(x), y, z);
      const k = sstep(0.18 * w, 0.52 * w, Math.abs(l[0])); // interproximal → papilla
      const margin = 0.05 + 0.15 * k - 0.03 * Math.min(1, Math.abs(l[2]) / 0.4);
      const c = smax(sdfOf(id)(l[0], l[1], l[2]) - 0.07, y - margin, 0.05);
      g = smin(g, c, 0.09);
    }
  }
  g = smax(g, s - sEnd, 0.25);
  if (half === "section") g = Math.max(g, d, 0.75 - s, -0.19 - y);
  return g;
};
const gumPaint: PaintFn = (x, y, z, nx, ny, nz, out) => {
  const [, d] = curveCoords(x, z);
  out.copy(COL5.gum).lerp(COL5.gumDeep, sstep(-0.05, -0.45, y) * 0.8);
  out.lerp(tmp.set("#e7a1a0"), sstep(-0.02, 0.06, y) * 0.35); // marginal gingiva a touch lighter
  out.multiplyScalar(0.94 + 0.08 * noise3(x * 30, y * 30, z * 30));
  if (Math.abs(d) < 0.01 && nz < 2) out.lerp(COL5.gumCut, 0.4);
};
export const gumGeo = () =>
  meshField("gum", gumSdf("all"), gumPaint, { c: [0, -0.48, -0.5], s: [2.75, 0.86, 2.45] }, 240, 4000000);

/* ------------------------------------------------------------------ jaw section (right posterior) */
export type Stage6 = { rise: number; rootLen: number };
/** development of the 6 (vertical offset of its CEJ, root length) by age (years) */
export const STAGE6 = (age: number): Stage6 => {
  const k = (a: number, b: number) => sstep(a, b, age);
  const rise = -1.38 + 0.55 * k(3, 5) + 0.48 * k(5, 6) + 0.35 * k(6, 7); // CEJ: -1.38 (crypt) → 0 (in occlusion)
  const rootLen = 1.3 * (0.02 + 0.98 * k(3.2, 9.5));
  return { rise, rootLen };
};
const GERM4: { id: ToothId; s: number; off: V } = { id: "D", s: 0.95, off: [0.02, -1.15, -0.02] };
const GERM5: { id: ToothId; s: number; off: V } = { id: "E", s: 1.0, off: [0.0, -1.2, -0.02] };
export const GERMS = [GERM4, GERM5];
const boneSdf = (open: number): Sdf => {
  const t6 = tooth6(0.3);
  return (x, y, z) => {
    const [s, d] = curveCoords(x, z);
    const s0 = placeOf("C").s - 0.15;
    const s1 = PAP[PAP.length - 1] + 0.75;
    // alveolar process + body: narrow crest, rounded base
    const hw = 0.47 + 0.08 * sstep(-0.3, -1.2, y);
    const qx = Math.abs(d) - hw + 0.2;
    const qy = Math.abs(y + 1.12) - 0.98 + 0.2;
    let b = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - 0.2;
    b = smax(b, Math.max(s0 - s, s - s1), 0.12);
    b = Math.max(b, d); // the cut: keep the lingual half
    // inferior alveolar (mandibular) canal
    b = smax(b, -(Math.hypot(d + 0.02, y + 1.72) - 0.1), 0.02);
    // sockets of the erupted primary teeth (with a PDL gap)
    for (const id of ["C", "D", "E"] as ToothId[]) {
      const P = placeOf(id);
      if (Math.abs(s - P.s) > TEETH[id].w * 0.5 + 0.35) continue;
      const l = toLocal(id, x, y, z);
      b = smax(b, -(TEETH[id].sdf()(l[0], l[1], l[2]) - 0.018), 0.01);
    }
    // crypts of the germs (dental follicle space)
    for (const g of GERMS) {
      const l = toLocal(g.id, x, y, z);
      b = smax(b, -ellipsoid(l[0], l[1], l[2], [g.off[0], g.off[1] + 0.32 * g.s, g.off[2]], [0.4 * g.s, 0.42 * g.s, 0.36 * g.s]), 0.03);
    }
    // crypt of the 6, then its eruption pathway as the bone over it resorbs
    const l6 = toLocal("6", x, y, z);
    const yc = -1.38 + 0.45 * open;
    b = smax(b, -ellipsoid(l6[0], l6[1], l6[2], [0, yc + 0.38, 0], [0.62, 0.5 + 0.2 * open, 0.5]), 0.04);
    if (open > 0) b = smax(b, -(t6(l6[0], l6[1] - 0.25 + 0.6 * (1 - open), l6[2]) - 0.06), 0.03);
    return b;
  };
};
const bonePaint: PaintFn = (x, y, z, nx, ny, nz, out) => {
  const [, d] = curveCoords(x, z);
  const onCut = Math.abs(d) < 0.012;
  if (!onCut) {
    out.copy(COL5.boneCortex).multiplyScalar(0.92 + 0.08 * noise3(x * 20, y * 20, z * 20));
    return;
  }
  // cut face: cortical rim + trabecular (spongy) bone with marrow spaces
  const inside = Math.min(-0.13 - y + 0.0, y + 2.1);
  const n = noise3(x * 13, y * 13, z * 13) * 0.65 + noise3(x * 31, y * 31, z * 31) * 0.35;
  out.copy(COL5.boneTrab).lerp(COL5.boneMarrow, sstep(0.52, 0.64, n) * 0.6);
  out.lerp(COL5.boneCortex, 1 - sstep(0.03, 0.09, inside));
};
export const boneGeo = (open: 0 | 1) => {
  const P = placeOf("6");
  const C = placeOf("C");
  const cx = (P.pos[0] + C.pos[0]) / 2 + 0.25;
  const cz = (P.pos[2] + C.pos[2]) / 2 - 0.1;
  return meshField(`bone-${open}`, boneSdf(open), bonePaint, { c: [cx, -1.0, cz], s: [1.35, 1.25, 1.45] }, 176, 2500000);
};
export const gumSectionGeo = () => {
  const P = placeOf("6");
  const C = placeOf("C");
  const cx = (P.pos[0] + C.pos[0]) / 2 + 0.25;
  const cz = (P.pos[2] + C.pos[2]) / 2 - 0.1;
  return meshField("gumSection", gumSdf("section"), (x, y, z, nx, ny, nz, out) => {
    gumPaint(x, y, z, nx, ny, nz, out);
    const [, d] = curveCoords(x, z);
    if (Math.abs(d) < 0.012) out.copy(COL5.gumCut).multiplyScalar(0.92 + 0.1 * noise3(x * 40, y * 40, z * 40));
  }, { c: [cx, -0.15, cz], s: [1.35, 0.45, 1.45] }, 170, 2000000);
};
