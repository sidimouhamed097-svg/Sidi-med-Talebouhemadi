// Ep02 helpers: vector camera (SVG viewBox, so zooms stay razor sharp), colour mixing,
// polyline sampling and seeded randomness.
import type { Pt } from "../../studio";

export const W = 1080;
export const H = 1920;

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Camera on a world drawn in its own units: focus point + zoom (1 = 1 world unit per px). */
export type Cam = { x: number; y: number; z: number; r?: number };
export const viewBox = (c: Cam) => `${c.x - W / 2 / c.z} ${c.y - H / 2 / c.z} ${W / c.z} ${H / c.z}`;
/** World point → screen point for a camera. */
export const toScreen = ([x, y]: Pt, c: Cam): Pt => [(x - c.x) * c.z + W / 2, (y - c.y) * c.z + H / 2];

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
/** Mix two #rrggbb colours. */
export const mix = (a: string, b: string, t: number) => {
  const A = hex(a);
  const Bc = hex(b);
  const k = clamp01(t);
  return `#${A.map((v, i) => Math.round(v + (Bc[i] - v) * k).toString(16).padStart(2, "0")).join("")}`;
};

/** Seeded PRNG (mulberry32): deterministic per seed, so every render frame agrees. */
export const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/** Arc-length sampler for a polyline: s in [0,1] → point and tangent angle. */
export const sampler = (pts: Pt[]) => {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  return (s: number): { p: Pt; a: number } => {
    let d = clamp01(s) * total;
    for (let i = 0; i < seg.length; i++) {
      if (d <= seg[i] || i === seg.length - 1) {
        const k = seg[i] ? d / seg[i] : 0;
        const a = pts[i];
        const b = pts[i + 1];
        return { p: [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], a: Math.atan2(b[1] - a[1], b[0] - a[0]) };
      }
      d -= seg[i];
    }
    return { p: pts[pts.length - 1], a: 0 };
  };
};

/** Polyline path string. */
export const poly = (pts: Pt[]) => pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
