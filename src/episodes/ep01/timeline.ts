import { Easing } from "remotion";
import {
  CAV_ACCESS,
  CAV_COMPLETE,
  CAV_NONE,
  CAV_PERIPH,
  CAV_SELECTIVE,
  lerpPts,
  Pt,
} from "./geometry";

/** Narration length (s) of Dt_Sidi_Voice_Clean_Fast.m4a: it sets the video length. */
export const AUDIO_SECONDS = 39.9;
export const FPS = 30;
export const DURATION = Math.round(AUDIO_SECONDS * FPS); // 1197 frames

/**
 * Beat sheet: each time is a word onset in the narration (see transcript.ts).
 */
export const T = {
  hookTitle: 0.1,
  why: 4.4, // بس ليش؟
  look: 5.84, // شوف هون
  nearPulp: 6.59, // لما التسوس يوصل قريب من العصب
  pulpWord: 7.76,
  tryRemove: 8.39, // محاولة إزالته بالكامل
  exposeWord: 10.54, // للانكشاف
  therefore: 11.56, // لهيك
  someCases: 12.45, // ببعض الحالات الطبيب ينظف أطراف السن
  periphery: 13.58, // أطراف
  leaves: 14.18, // ويترك طبقة رقيقة
  layer: 14.48,
  overPulp: 15.98, // فوق العصب
  close: 17.11, // وبعد ما يسكر الحفرة
  filling: 18.87, // وبحشوة محكمة
  sealed: 19.14,
  cutFood: 20.11, // بيقطع مصدر الغذاء عن البكتيريا
  bacteria: 21.04,
  lessActive: 21.56, // وبقل نشاطها
  preserve: 23.36, // هيك ممكن نحافظ على حيوية العصب
  vitality: 24.38,
  avoidRCT: 25.16, // ونتجنب علاج عصب غير ضروري
  caution: 27.8, // بس انتبه
  notAll: 28.77, // هالطريقة مو مناسبة لكل الحالات
  success: 30.78, // لأنه نجاح العلاج
  notAmount: 32.05, // مو بكمية التسوس اللي شلناها
  butPreserve: 34.75, // وإنما بقدرتنا على الحفاظ على السن
  best: 36.8, // بأفضل حالة ممكنة
  end: 37.9, // end card (last subtitled word ends 37.84)
} as const;

type Key = [number, number];
const ease = Easing.bezier(0.45, 0, 0.2, 1);

/** Piecewise keyframe interpolation (seconds → value) with cinematic easing. */
export const kf = (t: number, keys: Key[], e: (x: number) => number = ease): number => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i];
    const [t1, v1] = keys[i + 1];
    if (t <= t1) return v0 + (v1 - v0) * e((t - t0) / Math.max(1e-6, t1 - t0));
  }
  return keys[keys.length - 1][1];
};

/** 0→1 ramp between two times. */
export const ramp = (t: number, a: number, b: number, e: (x: number) => number = ease) =>
  e(Math.min(1, Math.max(0, (t - a) / (b - a))));

/** Fade in at a, hold, fade out at b. */
export const window01 = (t: number, a: number, b: number, fin = 0.35, fout = 0.35) =>
  Math.min(ramp(t, a, a + fin), 1 - ramp(t, b - fout, b));

/* ----------------------------- camera ----------------------------- */

export type Cam = { fx: number; fy: number; z: number; rot: number; tiltX: number; tiltY: number };

const CAM_KEYS: [number, Cam][] = [
  [0.0, { fx: 540, fy: 360, z: 2.25, rot: -7, tiltX: 6, tiltY: -10 }],
  [3.6, { fx: 505, fy: 430, z: 3.05, rot: -2, tiltX: 3, tiltY: -4 }],
  [4.4, { fx: 500, fy: 445, z: 3.25, rot: -1, tiltX: 2, tiltY: -2 }],
  [5.7, { fx: 500, fy: 620, z: 1.08, rot: 0, tiltX: 0, tiltY: 6 }],
  [7.2, { fx: 500, fy: 520, z: 1.45, rot: 0, tiltX: 0, tiltY: 3 }],
  [8.3, { fx: 500, fy: 470, z: 1.85, rot: 1, tiltX: 2, tiltY: 0 }],
  [10.5, { fx: 500, fy: 470, z: 2.45, rot: 2.5, tiltX: 3, tiltY: -3 }],
  [11.1, { fx: 500, fy: 480, z: 2.6, rot: 3, tiltX: 3, tiltY: -3 }],
  [11.9, { fx: 500, fy: 400, z: 1.85, rot: 0, tiltX: 0, tiltY: 2 }],
  [14.0, { fx: 500, fy: 370, z: 2.1, rot: -1, tiltX: 0, tiltY: 4 }],
  [16.4, { fx: 500, fy: 455, z: 2.75, rot: 0, tiltX: 2, tiltY: 0 }],
  [17.2, { fx: 500, fy: 380, z: 2.1, rot: 0, tiltX: 0, tiltY: -2 }],
  [19.7, { fx: 500, fy: 365, z: 2.2, rot: 1, tiltX: 0, tiltY: -4 }],
  [20.7, { fx: 500, fy: 330, z: 2.75, rot: 0, tiltX: 2, tiltY: 0 }],
  [21.6, { fx: 500, fy: 380, z: 2.9, rot: 0, tiltX: 2, tiltY: 0 }],
  [22.9, { fx: 500, fy: 462, z: 4.0, rot: -1, tiltX: 2, tiltY: 2 }],
  [24.3, { fx: 500, fy: 700, z: 1.12, rot: 0, tiltX: 0, tiltY: 8 }],
  [26.8, { fx: 500, fy: 700, z: 1.2, rot: 0, tiltX: 0, tiltY: -6 }],
  [28.6, { fx: 500, fy: 640, z: 0.92, rot: 0, tiltX: 4, tiltY: 0 }],
  [30.6, { fx: 500, fy: 640, z: 0.92, rot: 0, tiltX: 4, tiltY: 0 }],
  [32.0, { fx: 520, fy: 700, z: 0.96, rot: -1.5, tiltX: 0, tiltY: 10 }],
  [34.7, { fx: 480, fy: 720, z: 1.0, rot: 1.5, tiltX: 0, tiltY: -6 }],
  [37.9, { fx: 500, fy: 640, z: 1.14, rot: 0, tiltX: 0, tiltY: -8 }],
  [39.9, { fx: 500, fy: 700, z: 0.9, rot: 0, tiltX: 0, tiltY: -10 }],
];

export const camera = (t: number): Cam => {
  const pick = (k: keyof Cam) => kf(t, CAM_KEYS.map(([tt, c]) => [tt, c[k]] as Key));
  const c: Cam = {
    fx: pick("fx"),
    fy: pick("fy"),
    z: pick("z"),
    rot: pick("rot"),
    tiltX: pick("tiltX"),
    tiltY: pick("tiltY"),
  };
  // Organic hand-held drift, plus a short tremor at the pulp exposure.
  const shake = Math.max(0, 1 - Math.abs(t - 10.75) / 0.45);
  c.fx += Math.sin(t * 0.9) * 4 + Math.sin(t * 23) * 5 * shake;
  c.fy += Math.cos(t * 0.7) * 3 + Math.cos(t * 19) * 4 * shake;
  c.rot += Math.sin(t * 0.5) * 0.25;
  return c;
};

/* ----------------------- tooth / clinical state ----------------------- */

export type ToothState = {
  cavity: Pt[];
  exposure: number; // bleeding into the cavity floor after complete removal
  danger: number; // red warning grade
  rewind: number; // rewind effect strength
  bandGlow: number; // highlight of the thin affected layer left on purpose
  periphGlow: number; // highlight of the cleaned periphery (enamel-dentin junction)
  liner: number; // protective base on the floor
  fill: number; // composite level 0..1
  cure: number; // curing light intensity
  seal: number; // margin seal highlight
  activity: number; // bacterial activity 1 → 0.15
  nutrients: number; // incoming sugars, blocked after sealing
  vital: number; // healthy pulp glow
  tertiary: number; // reactionary dentin growth
  rctGhost: number; // ghost root-canal files (the treatment avoided)
  lesionVis: number; // deep caries contrast boost (opening)
  bacteriaFocus: number; // bacteria emphasis when the story is about them
  gold: number; // golden rim light: the preserved tooth
};

export const toothState = (t: number): ToothState => {
  // Cavity morph schedule
  let cavity: Pt[];
  if (t < 2.4) cavity = CAV_NONE;
  else if (t < 4.2) cavity = lerpPts(CAV_NONE, CAV_ACCESS, ramp(t, 2.4, 4.2));
  else if (t < T.tryRemove + 0.15) cavity = CAV_ACCESS;
  else if (t < T.therefore - 0.3) cavity = lerpPts(CAV_ACCESS, CAV_COMPLETE, ramp(t, T.tryRemove + 0.15, 10.55, Easing.inOut(Easing.quad)));
  else if (t < T.therefore + 0.45) cavity = lerpPts(CAV_COMPLETE, CAV_ACCESS, ramp(t, T.therefore - 0.3, T.therefore + 0.45, Easing.inOut(Easing.cubic)));
  else if (t < T.someCases + 0.2) cavity = CAV_ACCESS;
  else if (t < T.leaves) cavity = lerpPts(CAV_ACCESS, CAV_PERIPH, ramp(t, T.someCases + 0.2, T.leaves - 0.1));
  else cavity = lerpPts(CAV_PERIPH, CAV_SELECTIVE, ramp(t, T.leaves, 15.9));

  const exposure = ramp(t, 10.35, 11.0) * (1 - ramp(t, T.therefore - 0.3, T.therefore + 0.2));
  const danger = Math.max(
    0.35 * window01(t, 0, 5.2, 0.01, 0.8),
    ramp(t, T.tryRemove, 10.2) * 0.55 + exposure * 0.45,
  ) * (1 - ramp(t, T.therefore - 0.2, T.therefore + 0.5));

  return {
    cavity,
    exposure,
    danger,
    rewind: window01(t, T.therefore - 0.35, T.therefore + 0.5, 0.15, 0.3),
    bandGlow: window01(t, T.layer, T.close + 0.4, 0.5, 0.6) + 0.6 * window01(t, T.cutFood, T.preserve, 0.5, 0.6),
    periphGlow: window01(t, T.periphery - 0.2, T.leaves + 0.6, 0.4, 0.5),
    liner: ramp(t, T.close, T.close + 0.8),
    fill: ramp(t, T.close + 0.6, T.filling + 0.2, Easing.inOut(Easing.sin)),
    cure: window01(t, T.filling - 0.05, T.cutFood - 0.2, 0.2, 0.5),
    seal: ramp(t, T.sealed, T.sealed + 0.6) * (1 - 0.7 * ramp(t, 23, 24)),
    activity: 1 - 0.85 * ramp(t, T.lessActive - 0.2, 22.9),
    nutrients: window01(t, T.cutFood - 0.2, T.lessActive + 0.9, 0.4, 0.6),
    vital: ramp(t, T.preserve, T.vitality + 0.4),
    tertiary: ramp(t, T.vitality, 26.6),
    rctGhost: window01(t, T.avoidRCT - 0.1, T.caution, 0.4, 0.5),
    lesionVis: window01(t, T.pulpWord - 0.4, T.tryRemove + 0.4, 0.3, 0.3),
    bacteriaFocus: window01(t, T.cutFood - 0.3, T.preserve, 0.5, 0.5),
    gold: (0.45 * ramp(t, T.butPreserve, T.butPreserve + 0.8) + 0.55 * ramp(t, T.best, T.best + 0.5)) * (1 - ramp(t, T.end, T.end + 0.3)),
  };
};
