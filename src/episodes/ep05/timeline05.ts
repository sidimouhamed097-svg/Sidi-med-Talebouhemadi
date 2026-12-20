/**
 * Ep05 master 3D timeline: the state of the Blender scene at every instant of the narration.
 * One source of truth for (a) scripts/ep05/make-shots.ts → shots.json → Blender/Cycles plates and
 * (b) the Remotion composition, which projects the same cameras to pin its typography onto anatomy.
 * Coordinates: three.js frame (y up); the Blender script converts.
 */
import { B, OUTRO_START } from "./transcript";

export type Cam = { pos: [number, number, number]; look: [number, number, number]; fov: number; fstop: number; focus?: number };
export type State =
  | { scene: "arch"; age: number; glow6: number; cam: Cam }
  | { scene: "section"; age: number; open: number; glow6: number; glowGerms: number; cam: Cam }
  | { scene: "molar"; rotY: number; plaque: number; flow: number; cure: number; blue: number; glow: number; cam: Cam; blueAt?: [number, number, number] }
  | { scene: "caries"; caries: number; rotY: number; cam: Cam };

const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const ss = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: number[], b: number[], t: number) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)] as [number, number, number];
const dist = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** orbit camera around a target: azimuth (deg, in the xz plane), elevation (deg), distance */
const orbit = (tg: [number, number, number], az: number, el: number, d: number, fov: number, fstop: number, focusAt?: number[]): Cam => {
  const a = (az * Math.PI) / 180;
  const e = (el * Math.PI) / 180;
  const pos: [number, number, number] = [tg[0] + d * Math.cos(e) * Math.cos(a), tg[1] + d * Math.sin(e), tg[2] + d * Math.cos(e) * Math.sin(a)];
  return { pos, look: tg, fov, fstop, focus: dist(pos, focusAt ?? tg) };
};

// anatomy anchors (three.js frame; see arch3d.ts PLACES)
export const P6: [number, number, number] = [1.96, 0.15, -1.56];
const PE: [number, number, number] = [1.6, 0.1, -0.65];
const SEC_C: [number, number, number] = [1.42, -0.62, -0.46];

/** scene boundaries (s) */
export const SC = {
  hookEnd: 5.3,
  sectionIn: 6.3,
  heroIn: 12.25,
  macroIn: 17.0,
  cariesIn: 21.45,
  sealIn: 24.2,
  archIn: 31.3,
  finalIn: 36.9,
  end: OUTRO_START + 0.5,
};

export const stateAt = (t: number): State | null => {
  if (t >= SC.end) return null;
  // 1 · hook: orbit over the posterior teeth while the 6 breaks through the gum
  if (t < SC.sectionIn) {
    const k = ss(0, SC.hookEnd, t);
    const push = ss(SC.hookEnd - 0.1, SC.sectionIn, t); // «هون المشكلة»: push in on the 6
    const tg = lerp3(lerp3(PE, P6, 0.55 + 0.45 * k), [P6[0], P6[1] + 0.1, P6[2]], push);
    tg[1] -= 0.25 * (1 - push);
    const cam = orbit(tg, 122 + 38 * k + 8 * push, 24 + 14 * k + 10 * push, 7.6 - 1.8 * k - 1.6 * push, 34, 0.22, P6);
    return { scene: "arch", age: 5.0 + 1.2 * ss(0.2, 3.4, t), glow6: ss(B.dayem - 0.2, B.dayem + 0.4, t) * (1 - 0.5 * push), cam };
  }
  // 2 · development in section: crypt (≈3 y) → eruption behind the primary molars (≈6 y)
  if (t < SC.heroIn) {
    const k = ss(SC.sectionIn, SC.heroIn, t);
    const age = 3 + 1.5 * ss(6.45, 7.4, t) + 1.7 * ss(7.5, 9.0, t) + 0.4 * ss(9.0, 10.1, t);
    const cam = orbit(SEC_C, 46 - 12 * k, 16 - 4 * k, 13.2 - 1.2 * k, 24, 1.6);
    return { scene: "section", age, open: age > 5.1 ? 1 : 0, glow6: ss(B.without + 0.5, B.without + 1.1, t), glowGerms: ss(B.without + 0.1, B.without + 0.6, t), cam };
  }
  // 3 · hero: the mature first molar, turntable (chewing, a lifetime)
  if (t < SC.macroIn) {
    const k = ss(SC.heroIn, SC.macroIn, t);
    const cam = orbit([0, -0.15, 0], 70 - 25 * k, 14 + 6 * k, 7.0 - 0.8 * k, 26, 1.4, [0, 0.4, 0.3]);
    return { scene: "molar", rotY: -0.5 + 0.9 * k, plaque: 0, flow: -1, cure: 0, blue: 0, glow: ss(B.years, B.years + 0.6, t) * 0.6, cam };
  }
  // 4 · occlusal macro: pits and fissures, then plaque settles in them
  if (t < SC.cariesIn) {
    const k = ss(SC.macroIn, SC.cariesIn, t);
    const tg: [number, number, number] = [lerp(-0.22, 0.2, k), 0.55, 0.02];
    const cam = orbit(tg, 95 - 30 * k, 58 - 6 * k, 3.4 - 0.4 * k, 30, 0.55, [tg[0], 0.6, 0]);
    return { scene: "molar", rotY: 0, plaque: ss(B.exposed - 0.3, B.caries + 0.4, t), flow: -1, cure: 0, blue: 0, glow: 0, cam };
  }
  // 5 · section through the central fossa: pit-and-fissure caries spreading into dentin
  if (t < SC.sealIn) {
    const k = ss(SC.cariesIn, SC.sealIn, t);
    const cam = orbit([0.1, 0.25, 0], 178 + 10 * k, 10 + 4 * k, 6.2 - 0.6 * k, 24, 1.2, [0.0, 0.45, 0.0]);
    return { scene: "caries", caries: ss(21.8, 23.9, t), rotY: 0, cam };
  }
  // 6 · prevention: fissure sealant flows into the grooves, light-curing, protective surface
  if (t < SC.archIn) {
    const k = ss(SC.sealIn, SC.archIn, t);
    const tg: [number, number, number] = [0.02, 0.55, 0.02];
    const cam = orbit(tg, 100 - 26 * k, 54 - 4 * k, 3.6 - 0.3 * k, 30, 0.6, [0, 0.6, 0]);
    const flow = t < 26.35 ? -1 : ss(26.4, 27.9, t);
    return {
      scene: "molar",
      rotY: 0,
      plaque: 0,
      flow,
      cure: ss(27.95, 29.0, t),
      blue: ss(27.8, 28.0, t) * (1 - ss(28.9, 29.15, t)),
      glow: ss(B.protect, B.protect + 0.4, t) * (1 - ss(30.0, 30.9, t)) * 0.7,
      cam,
      blueAt: [0.05, 1.6, 0.1],
    };
  }
  // 7 · the whole arch from above: count from the midline — the 6th tooth is permanent
  if (t < SC.finalIn) {
    const k = ss(SC.archIn, SC.finalIn, t);
    const cam = orbit([0, -0.15, -0.35], 92, 62 - 6 * k, 10.6 - 1.0 * k, 34, 2.2);
    return { scene: "arch", age: 6.6, glow6: ss(B.age6b - 0.1, B.age6b + 0.4, t), cam };
  }
  // 8 · closing: the sealed permanent molar, a lifetime ahead
  const k = ss(SC.finalIn, SC.end, t);
  const cam = orbit([0, -0.1, 0], 250 + 30 * k, 18 + 4 * k, 6.8 - 0.6 * k, 26, 1.4, [0, 0.4, -0.3]);
  return { scene: "molar", rotY: 0.3 + 0.4 * k, plaque: 0, flow: 1, cure: 1, blue: 0, glow: 0.35 + 0.3 * ss(B.permanent, B.life, t), cam };
};
