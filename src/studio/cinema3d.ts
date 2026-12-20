/**
 * Dt Sidi Studio · cinematic 3D cameras (permanent standard since Ep05).
 *
 * A shot is a camera state in three.js space (y up). The same state drives both halves of the hybrid
 * pipeline: make-shots writes it to shots.json for Blender/Cycles (studio3d/blender/look.py
 * `aim_camera`), and the Remotion composition projects anatomy points through it (`project`) so
 * typography stays pinned to the rendered plate.
 *
 * Approved moves (Ep05): slow orbit around the hero structure (6–12°/s), push-in with a closing
 * fov, low macro elevation for occlusal views (fstop 0.4–1.4 at fov 20–30 for real depth of field).
 */
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; fstop: number; focus?: number };

const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const ss = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: number[], b: number[], t: number) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)] as V3;
export const dist3 = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

/** orbit camera around a target: azimuth (deg, in the xz plane), elevation (deg), distance; focus on focusAt (default: target) */
export const orbit = (tg: V3, az: number, el: number, d: number, fov: number, fstop: number, focusAt?: number[]): Cam => {
  const a = (az * Math.PI) / 180;
  const e = (el * Math.PI) / 180;
  const pos: V3 = [tg[0] + d * Math.cos(e) * Math.cos(a), tg[1] + d * Math.sin(e), tg[2] + d * Math.cos(e) * Math.sin(a)];
  return { pos, look: tg, fov, fstop, focus: dist3(pos, focusAt ?? tg) };
};

/** blend two camera states (positions, targets, fov, aperture) with eased k */
export const blendCam = (a: Cam, b: Cam, k: number): Cam => ({
  pos: lerp3(a.pos, b.pos, k),
  look: lerp3(a.look, b.look, k),
  fov: lerp(a.fov, b.fov, k),
  fstop: lerp(a.fstop, b.fstop, k),
  focus: lerp(a.focus ?? dist3(a.pos, a.look), b.focus ?? dist3(b.pos, b.look), k),
});

/** project a 3D point (optionally rotated about y) to 1080×1920 screen pixels through a Cam */
export { project3 as project } from "../episodes/ep03/Stage3D";
