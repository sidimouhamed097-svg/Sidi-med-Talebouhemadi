import * as THREE from "three";
import { G, pulpSdf, toothSdf } from "../ep03/tooth3d";

/**
 * Ep04 additions on top of the Ep03 procedural molar (read-only reuse of ep03/tooth3d.ts):
 * an inflamed-pulp colouring of the section, and helpers to pin overlays to the tooth surface.
 */
type V3 = [number, number, number];

const INFL_A = new THREE.Color("#d0283c"); // hyperaemic pulp (chamber, horns)
const INFL_B = new THREE.Color("#8e1f3c"); // deeper, congested (canals)

let inflamed: THREE.BufferGeometry | null = null;
/** Section with an inflamed pulp: same mesh as G.section(), pulp recoloured (no re-meshing). */
export const inflamedSection = (): THREE.BufferGeometry => {
  if (inflamed) return inflamed;
  const base = G.section();
  const g = base.clone();
  const pos = g.getAttribute("position") as THREE.BufferAttribute;
  const nor = g.getAttribute("normal") as THREE.BufferAttribute;
  const col = (base.getAttribute("color") as THREE.BufferAttribute).array.slice() as Float32Array;
  const c = new THREE.Color();
  const o = new THREE.Color();
  for (let v = 0; v < pos.count; v++) {
    const x = pos.getX(v) - nor.getX(v) * 0.012;
    const y = pos.getY(v) - nor.getY(v) * 0.012;
    const z = pos.getZ(v) - nor.getZ(v) * 0.012;
    const d = pulpSdf(x, y, z);
    // soft coverage of the pulp + a thin inflamed halo in the adjacent dentin (odontoblast layer)
    const k = Math.min(1, Math.max(0, 0.5 - d / 0.024));
    const halo = Math.min(1, Math.max(0, 1 - Math.max(0, d) / 0.05)) * 0.35;
    const w = Math.max(k, halo);
    if (w <= 0) continue;
    c.copy(INFL_B).lerp(INFL_A, Math.min(1, Math.max(0, (y + 0.6) / 0.8)));
    o.setRGB(col[v * 3], col[v * 3 + 1], col[v * 3 + 2]).lerp(c, w);
    col[v * 3] = o.r;
    col[v * 3 + 1] = o.g;
    col[v * 3 + 2] = o.b;
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  inflamed = g;
  return g;
};

/** March from `from` along `dir` until the tooth surface is hit; returns the surface point. */
export const hitSurface = (from: V3, dir: V3, offset = 0.004): V3 => {
  const l = Math.hypot(...dir);
  const d: V3 = [dir[0] / l, dir[1] / l, dir[2] / l];
  let p: V3 = [...from];
  for (let i = 0; i < 400; i++) {
    const s = toothSdf(...p);
    if (s < 0.0005) break;
    const step = Math.max(0.002, s * 0.9);
    p = [p[0] + d[0] * step, p[1] + d[1] * step, p[2] + d[2] * step];
  }
  return [p[0] - d[0] * offset, p[1] - d[1] * offset, p[2] - d[2] * offset];
};

/** Push a point onto the surface along the SDF gradient (for paths drawn on the enamel). */
export const snap = (p: V3, offset = 0.004): V3 => {
  let q: V3 = [...p];
  const e = 0.002;
  for (let i = 0; i < 12; i++) {
    const s = toothSdf(...q);
    const gx = (toothSdf(q[0] + e, q[1], q[2]) - toothSdf(q[0] - e, q[1], q[2])) / (2 * e);
    const gy = (toothSdf(q[0], q[1] + e, q[2]) - toothSdf(q[0], q[1] - e, q[2])) / (2 * e);
    const gz = (toothSdf(q[0], q[1], q[2] + e) - toothSdf(q[0], q[1], q[2] - e)) / (2 * e);
    const gl = Math.hypot(gx, gy, gz) || 1;
    q = [q[0] - (gx / gl) * (s - offset), q[1] - (gy / gl) * (s - offset), q[2] - (gz / gl) * (s - offset)];
  }
  return q;
};

/**
 * Cracked tooth (AAE): an incomplete fracture starting in the crown, usually mesio-distal,
 * crossing the marginal ridge and running down the proximal surface. Drawn as a fine line on
 * the enamel, from the central groove over the mesial marginal ridge towards the CEJ.
 */
const CRACK_SEED: V3[] = [
  [0.02, 0.8, 0.0],
  [-0.14, 0.79, 0.01],
  [-0.3, 0.77, -0.01],
  [-0.44, 0.74, 0.01],
  [-0.56, 0.68, 0.0],
  [-0.64, 0.58, 0.015],
  [-0.69, 0.46, 0.0],
  [-0.7, 0.34, 0.012],
  [-0.69, 0.22, 0.0],
  [-0.66, 0.12, 0.01],
];
let crack: V3[] | null = null;
export const crackPath = (): V3[] => {
  if (crack) return crack;
  // densify with a slight zig-zag so it reads as a fracture line, then snap to the enamel
  const pts: V3[] = [];
  for (let i = 0; i < CRACK_SEED.length - 1; i++) {
    const a = CRACK_SEED[i];
    const b = CRACK_SEED[i + 1];
    for (let k = 0; k < 6; k++) {
      const t = k / 6;
      const j = Math.sin((i * 6 + k) * 2.7) * 0.006;
      pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + j]);
    }
  }
  pts.push(CRACK_SEED[CRACK_SEED.length - 1]);
  crack = pts.map((p) => snap(p, 0.003));
  return crack;
};
