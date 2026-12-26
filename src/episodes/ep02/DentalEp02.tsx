import React from "react";
import { AbsoluteFill, Audio, Easing, Sequence, staticFile, useCurrentFrame } from "remotion";
import { ACCENT, arabic, arabicDisplay, Brand, DtSidiOutro, kf, OUTRO_SECONDS, ramp, sans, serif, Subtitles, window01 } from "../../studio";
import type { Pt } from "../../studio";
import { APEX_M } from "./anatomy";
import { MorningRoom, MorningState, NightBed, NightState, PhoneCard } from "./Bedroom";
import { CastCtx } from "./cast";
import type { CastKind } from "./cast";
import { blinkAt } from "../../characters/dtsidi";
import { Cam, H, toScreen, W } from "./kit";
import { BedScene, BedShot, PhoneScene, PresenterPlate, ReliefInset, platePt } from "./ImageCast";
import { Monitor, SignalFn } from "./Monitor";
import { MolarBlock, ToothState } from "./MolarBlock";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";

const FPS = 30;
export const EP02_FRAMES = Math.round((OUTRO_START + OUTRO_SECONDS) * FPS);

/* ------------------------------ timing helpers ------------------------------ */
const io = Easing.bezier(0.45, 0, 0.2, 1);
type CK = [number, number, number, number]; // t, x, y, z
const camAt = (t: number, keys: CK[]): Cam => ({
  x: kf(t, keys.map((k) => [k[0], k[1]] as [number, number]), io),
  y: kf(t, keys.map((k) => [k[0], k[2]] as [number, number]), io),
  z: Math.exp(kf(t, keys.map((k) => [k[0], Math.log(k[3])] as [number, number]), io)),
});
const BEAT = 0.75;
/** A single natural blink starting at `at` (0.16 s). */
const blinkOnce = (t: number, at: number) => (t >= at && t < at + 0.16 ? Math.sin(((t - at) / 0.16) * Math.PI) ** 0.7 : 0);
const pulseAt = (t: number, period: number) => {
  const ph = ((t % period) + period) % period / period;
  return Math.exp(-(((ph - 0.22) / 0.09) ** 2));
};

/* ------------------------------ the signal (monitor through-line) ------------------------------ */
const signal: SignalFn = (t) => {
  if (t < 9) {
    const fade = 1 - ramp(t, B.suddenly, B.vanished);
    const stutter = t > B.suddenly ? 0.55 + 0.45 * Math.abs(Math.sin(t * 9)) : 1;
    return { pain: Math.max(0, fade * stutter), rate: BEAT, infection: 0 };
  }
  if (t < 14.5) return { pain: 0, rate: BEAT, infection: 0.72 * ramp(t, B.sign, 13.3) };
  const on = ramp(t, B.pulp, B.inflam);
  const off = 1 - ramp(t, B.die, B.vanish2, Easing.inOut(Easing.quad));
  const rate = t < B.die ? 0.75 - 0.27 * ramp(t, B.pulp, B.inflam) : 0.48 + 0.5 * ramp(t, B.die, B.vanish2);
  return { pain: 1.15 * on * off, rate, infection: 0.95 * ramp(t, B.bacteria, 32.9) };
};

/* ------------------------------ clinical state of the tooth ------------------------------ */
const PRESENT: Omit<ToothState, "t" | "flow" | "signalPhase"> = {
  caries: 3, inflam: 1, necFront: 1, pulse: 0, bacteria: 0, spread: 0, exit: 0, lesion: 1, abscess: 0, uv: 0, xray: 1,
};
const toothAt = (t: number): ToothState => {
  const base = { t, flow: t, signalPhase: t };
  if (t < 14.5) return { ...PRESENT, ...base };
  const caries = t < B.reaches ? 0.25 + 1.05 * ramp(t, B.deepens, B.reaches) : 1.3 + 1.7 * ramp(t, B.reaches, 16.48);
  const nec = ramp(t, B.die, 23.1, Easing.inOut(Easing.cubic));
  return {
    ...base,
    caries,
    inflam: ramp(t, 16.48, 18.1),
    necFront: nec,
    pulse: ramp(t, B.pulp, B.inflam) * (1 - ramp(t, B.die, B.vanish2)),
    signalPhase: t * (1 + ramp(t, B.pulp, B.inflam)),
    bacteria: ramp(t, B.bacteria, 26.6),
    spread: ramp(t, B.spread, B.reach, Easing.inOut(Easing.quad)),
    exit: ramp(t, B.reach, 30.7),
    lesion: ramp(t, B.inflam2, 32.34),
    abscess: ramp(t, B.abscess, 32.94, Easing.out(Easing.back(1.3))),
    uv: ramp(t, 25.65, 26.1) * (1 - 0.65 * ramp(t, 30.8, 31.6)),
    xray: 0,
  };
};

/* ------------------------------ camera rigs ------------------------------ */
const NIGHT_CAM: CK[] = [
  [0, 606, 760, 2.05], [2.2, 592, 770, 2.18], [3.3, 470, 860, 1.05], [B.suddenly, 500, 820, 1.15], [B.vanished, 560, 760, 1.45], [6.6, 560, 760, 1.62],
];
const MORNING_CAM: CK[] = [
  [6.2, 540, 1000, 1.22], [B.thanks, 540, 960, 1.34], [B.but, 540, 940, 1.42], [9.32, 600, 955, 1.68], [11.7, 640, 975, 2.0], [13, 650, 980, 2.1],
];
const XRAY_CAM: CK[] = [
  [9.3, 520, 880, 0.52], [11.7, 520, 900, 0.62], [12.4, 520, 930, 0.7], [13.4, 470, 1080, 1.2], [14.5, 470, 1090, 1.28],
];
const BLOCK_CAM: CK[] = [
  [14.5, 560, 900, 0.9], [15.36, 548, 720, 1.2], [16.2, 525, 610, 1.75], [17.64, 545, 650, 1.6], [18.75, 545, 760, 1.25],
  [21.4, 545, 850, 1.08], [23.7, 545, 870, 1.02], [25.8, 545, 660, 1.6], [27.78, 545, 760, 1.42], [28.86, 545, 980, 1.35],
  [29.7, 480, 1120, 1.6], [31.0, 490, 1150, 1.72], [31.74, 500, 1160, 1.55], [33.0, 505, 1150, 1.62], [33.68, 540, 900, 0.82], [37.9, 540, 900, 0.78],
];
/* image cast (approved 3D renders): one camera over the bed plates, frame units, z = rest framing */
const IMG_CAM: CK[] = [
  [0, 492, 900, 1.6], [2.2, 494, 905, 1.72], [3.3, 520, 1000, 1.0], [B.suddenly, 515, 960, 1.1], [B.vanished, 530, 905, 1.3],
  [6.4, 535, 960, 1.08], [7.29, 535, 900, 1.28], [7.3, 542, 940, 1.0], [9.03, 542, 900, 1.1],
  [9.04, 545, 920, 1.15], [9.32, 545, 920, 1.08], [11.7, 600, 1060, 1.22], [12.5, 610, 1080, 1.26],
];
const IMG_PHONE_CAM: CK[] = [
  [37.6, 560, 985, 1.04], [39.6, 600, 1005, 1.16],
];
const PHONE_CAM: CK[] = [
  [37.6, 540, 1010, 1.38], [39.6, 540, 990, 1.5],
];

/* ------------------------------ small UI pieces ------------------------------ */
const Callout: React.FC<{ at: Pt; d: Pt; ar: string; en: string; color: string; v: number }> = ({ at, d, ar, en, color, v }) => {
  if (v <= 0.001) return null;
  const end: Pt = [at[0] + d[0], at[1] + d[1]];
  const right = d[0] > 0;
  return (
    <>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: v }}>
        <circle cx={at[0]} cy={at[1]} r={9} fill="none" stroke={color} strokeWidth={3} />
        <circle cx={at[0]} cy={at[1]} r={3.5} fill={color} />
        <path d={`M${at[0]} ${at[1]} L${at[0] + (end[0] - at[0]) * v} ${at[1] + (end[1] - at[1]) * v}`} stroke={color} strokeWidth={2.5} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: right ? end[0] : undefined,
          right: right ? undefined : W - end[0],
          top: end[1] - 46,
          padding: "10px 20px 12px",
          borderRadius: 18,
          background: "rgba(6,10,18,0.72)",
          border: `1.5px solid ${color}88`,
          opacity: v,
          transform: `translateY(${(1 - v) * 10}px)`,
          textAlign: right ? "left" : "right",
          whiteSpace: "nowrap",
        }}
      >
        <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 36, color: "#fff", direction: "rtl", lineHeight: 1.3 }}>{ar}</div>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 20, color, letterSpacing: 0.5 }}>{en}</div>
      </div>
    </>
  );
};

const Chip: React.FC<{ v: number; top: number; children: React.ReactNode; color?: string; size?: number }> = ({ v, top, children, color = "#fff", size = 32 }) =>
  v > 0.001 ? (
    <div style={{ position: "absolute", top, left: 0, width: W, display: "flex", justifyContent: "center", opacity: v, transform: `translateY(${(1 - v) * 16}px)` }}>
      <div
        style={{
          direction: "rtl",
          maxWidth: 900,
          padding: "12px 28px 14px",
          borderRadius: 24,
          background: "rgba(8,12,22,0.7)",
          border: "1.5px solid rgba(255,255,255,0.16)",
          fontFamily: arabic,
          fontWeight: 700,
          fontSize: size,
          color,
          textAlign: "center",
          lineHeight: 1.45,
        }}
      >
        {children}
      </div>
    </div>
  ) : null;

/* ------------------------------ sound design ------------------------------ */
// [time, file, volume, optional max duration (s)]. All well under the voice.
const SFX: [number, string, number, number?][] = [
  // night: the heartbeat of the pain
  ...Array.from({ length: 6 }, (_, i) => [i * BEAT, "ep02/heartbeat", 0.2] as [number, string, number]),
  ...Array.from({ length: 6 }, (_, i) => [i * BEAT + 0.12, "ep02/throb", 0.16] as [number, string, number]),
  [4.5, "ep02/heartbeat", 0.12],
  [5.0, "ep02/heartbeat", 0.07],
  [3.6, "tick", 0.12],
  [B.vanished, "ep02/release", 0.22],
  [5.75, "ep02/timelapse", 0.18],
  [6.35, "ep02/birds", 0.1, B.but - 6.35],
  [B.thanks, "chime", 0.12],
  // the twist
  [B.but, "impact", 0.22],
  [B.but, "ep02/heartbeat", 0.18],
  [9.3, "ep02/scan", 0.22],
  [B.sign, "ep02/beep", 0.1],
  [12.3, "ep02/heartbeat", 0.14],
  [B.notHealing, "whoosh", 0.16],
  // inside the tooth
  [14.5, "whoosh", 0.2],
  [B.pulp, "ep02/zap", 0.14],
  [16.9, "ep02/zap", 0.1],
  ...Array.from({ length: 6 }, (_, i) => [17.6 + i * 0.5, "ep02/heartbeat", 0.15] as [number, string, number]),
  [B.inflam, "ep02/zap", 0.12],
  ...Array.from({ length: 4 }, (_, i) => [20.7 + i * 0.95, "ep02/heartbeat", 0.11 - i * 0.022] as [number, string, number]),
  [B.vanish2, "ep02/flatline", 0.11],
  [B.bacteria - 0.1, "ep02/uv", 0.22],
  [B.spread, "ep02/ooze", 0.15],
  [B.reach, "ep02/ooze", 0.13],
  [B.inflam2, "ep02/rumble", 0.15],
  [B.abscess, "impact", 0.14],
  // the lesson + action
  [B.therefore, "whoosh", 0.18],
  [B.notProof, "ep02/message", 0.18],
  [37.75, "whoosh", 0.12],
  [38.45, "ep02/tap", 0.18],
  [39.2, "ep02/confirm", 0.14],
];

/* ------------------------------ composition ------------------------------ */
/**
 * `cast`: "dtsidi" = Dr. Sidi's personalised animated character (current);
 * "generic" = the first version's generic man (backup composition DentalEp02V1).
 */
export const DentalEp02: React.FC<{ cast?: CastKind }> = ({ cast = "image" }) => {
  const img = cast === "image";
  const frame = useCurrentFrame();
  const t = frame / FPS;

  // scene visibility
  const nightV = 1 - ramp(t, 6.15, 6.55);
  const morningV = ramp(t, 6.15, 6.55) * (1 - ramp(t, 12.25, 12.45));
  const xrayFull = ramp(t, 11.9, 12.45, Easing.inOut(Easing.cubic)) * (1 - ramp(t, 14.25, 14.55));
  const blockV = ramp(t, 14.5, 14.9);
  const phoneV = ramp(t, 37.6, 37.95);
  const outroOn = t >= OUTRO_START;

  /* ---------- night ---------- */
  const painAmp = 1 - ramp(t, B.suddenly, B.vanished);
  const throb = pulseAt(t, BEAT) * painAmp * (t > B.suddenly ? 0.6 : 1);
  const minutes = 3 * 60 + 17 + (7 * 60 + 30 - (3 * 60 + 17)) * ramp(t, 5.8, 6.3, Easing.inOut(Easing.cubic));
  const clock = `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(Math.floor(minutes % 60)).padStart(2, "0")}`;
  const surprise = ramp(t, B.vanished, B.vanished + 0.25) * (1 - ramp(t, 5.95, 6.4));
  const night: NightState = {
    expr: {
      pain: (t < B.suddenly ? 1 : 0.8) * (1 - ramp(t, B.vanished, 5.85)),
      squeeze: t < 2.4 ? 0.82 + 0.18 * throb : t < B.suddenly ? 0.35 + 0.65 * throb : 0.3 * throb,
      open: t < 2.4 ? 0.3 : t < B.suddenly ? 0.6 : 0.75 + 0.25 * surprise,
      surprise: 0.75 * surprise,
      gazeY: t > 2.2 ? -0.5 : 0,
      mouthOpen: 0.25 * surprise,
      blink: t > 2.4 ? blinkAt(t, 2) * (1 - surprise) : 0,
    },
    // restless head: rolls toward the aching side on every throb, then lifts in surprise
    pose: {
      tilt: (4 * throb + 2.2 * Math.sin(t * 0.9)) * painAmp - 3 * surprise,
      yaw: (0.12 * Math.sin(t * 0.7) + 0.1 * throb) * painAmp - 0.1 * surprise,
      nod: 0.25 * throb * painAmp - 0.5 * surprise,
    },
    rub: t > 2.4 && t < B.suddenly ? 7 * Math.sin((t - 2.4) * 4.2) : 0,
    throb,
    hand: 1 - ramp(t, 5.7, 6.05),
    dawn: ramp(t, 5.75, 6.4),
    clock,
    sweat: 1 - ramp(t, 5.5, 6.3),
    breathe: t,
  };
  const nightCam = camAt(t, NIGHT_CAM);
  // a tiny camera kick on each throb
  nightCam.y += throb * 3 * painAmp;

  /* ---------- morning (frozen at the twist) ---------- */
  const tm = Math.min(t, B.but);
  const morning: MorningState = {
    expr: {
      smile: 0.7 * ramp(tm, 6.5, B.thanks) + 0.3 * ramp(tm, B.thanks, 7.7),
      open: tm < B.thanks ? 0.9 : tm < 8.3 ? 0.9 - 0.75 * ramp(tm, B.thanks, 7.6) : 0.15 + 0.7 * ramp(tm, 8.3, 8.6),
      mouthOpen: 0.15 * Math.sin(Math.PI * ramp(tm, 6.5, 7.2)),
      blink: tm > B.thanks && tm < 8.6 ? 0 : blinkAt(tm, 5),
    },
    // relief: a slow, contented head tilt and a stretch; frozen at «بس»
    pose: {
      tilt: -5 * ramp(tm, 6.6, B.thanks) + 1.2 * Math.sin(tm * 1.1),
      yaw: -0.18 * ramp(tm, 6.5, 7.4) + 0.12 * ramp(tm, 8.0, 8.8) + 0.04 * Math.sin(tm * 0.8),
      nod: -0.3 * ramp(tm, B.thanks, 7.8) + 0.3 * ramp(tm, 8.2, 8.9),
    },
    heart: 0,
    phone: 0,
    breathe: tm,
    cold: ramp(t, B.but, 9.45),
    lean: -3 * ramp(tm, B.thanks, 8.0),
  };
  const mCam = camAt(t, MORNING_CAM);
  if (t > B.but && t < 9.32) mCam.z *= 1 + 0.05 * Math.sin(Math.PI * ramp(t, B.but, 9.32));

  /* ---------- image cast: one continuous bed shot ---------- */
  const imgCam = camAt(t, IMG_CAM);
  imgCam.y += throb * 4 * painAmp;
  if (t > B.but && t < 9.32) imgCam.z *= 1 + 0.04 * Math.sin(Math.PI * ramp(t, B.but, 9.32));
  const bedShot: BedShot = {
    t,
    cam: imgCam,
    dawn: ramp(t, 5.75, 6.4),
    cold: ramp(t, B.but, 9.45),
    clock,
    clockV: 1,
    backBlur: t < B.thanks ? 7 : 14,
    dust: ramp(t, 6.0, 6.8),
    plates: [
      { id: "night_pain", v: 1 - ramp(t, 5.15, 5.6), kick: throb, sway: (0.9 * throb + 0.5 * Math.sin(t * 0.9)) * painAmp, breathe: 1.4 },
      { id: "bed_smile", v: t < B.thanks ? ramp(t, 5.15, 5.6) : 0, blink: t > 5.7 ? Math.max(blinkAt(t, 3), blinkOnce(t, 6.82)) : 0, sway: -0.6 * ramp(t, 6.4, 7.2) + 0.3 * Math.sin(t * 1.1) },
      { id: "close_relief", v: t >= B.thanks && t < B.but ? 1 : 0, sway: -0.5 + 0.35 * Math.sin(t * 0.8), breathe: 1.3 },
      { id: "close_neutral", v: t >= B.but ? 1 : 0, blink: t > 9.6 ? blinkAt(t, 7) : 0, sway: 0.25 * Math.sin(t * 0.7) },
    ],
  };

  /* ---------- x-ray lens ---------- */
  const jawWorld: Pt = [655, 958];
  const lensC = img ? toScreen(platePt("close_neutral", [790, 660]), imgCam) : toScreen(jawWorld, mCam);
  const lensR = 280 * ramp(t, 9.3, 9.9, Easing.out(Easing.back(1.2))) + 1500 * ramp(t, 11.9, 12.45, Easing.inOut(Easing.cubic));
  const xCam = camAt(t, XRAY_CAM);
  // inside the lens the x-ray is centred on the lens
  const lensCam: Cam = { x: xCam.x - (lensC[0] - W / 2) / xCam.z, y: xCam.y - (lensC[1] - H / 2) / xCam.z, z: xCam.z };
  const lensCamBlend = ramp(t, 11.9, 12.45);
  const xrCam: Cam = {
    x: lensCam.x + (xCam.x - lensCam.x) * lensCamBlend,
    y: lensCam.y + (xCam.y - lensCam.y) * lensCamBlend,
    z: xCam.z,
  };
  const scanY = ((t - 9.3) / 1.2) % 1;

  /* ---------- tooth block ---------- */
  const ts = toothAt(t);
  const bCam = camAt(t, BLOCK_CAM);
  if (t > B.inflam && t < B.die) {
    const p = pulseAt(t, 0.5) * ts.pulse;
    bCam.x += p * 2.5;
    bCam.y -= p * 2;
  }
  const P = (p: Pt) => toScreen(p, bCam);
  const messageDim = ramp(t, B.therefore, 34.3);

  /* ---------- message ---------- */
  const lineDraw = ramp(t, 33.85, 34.7, Easing.inOut(Easing.cubic));
  const msg1 = ramp(t, B.painGone - 0.05, B.painGone + 0.4, Easing.out(Easing.cubic));
  const neq = ramp(t, B.notProof, B.notProof + 0.35, Easing.out(Easing.back(1.6)));
  const msg2 = ramp(t, B.healing2 - 0.05, B.healing2 + 0.4, Easing.out(Easing.cubic));
  const messageV = window01(t, B.therefore, 37.95, 0.45, 0.35);

  /* ---------- phone ---------- */
  const phone: MorningState = {
    expr: { concern: 0.75 * (1 - 0.6 * ramp(t, 38.9, 39.4)), gazeY: 0.85, open: 0.75, smile: 0.25 * ramp(t, 39.0, 39.4), blink: blinkAt(t, 9) },
    pose: { nod: 0.55 - 0.3 * ramp(t, 39.0, 39.4), yaw: 0.08 * Math.sin(t * 0.9), tilt: 2 + 1.5 * Math.sin(t * 1.3) },
    heart: 0,
    phone: 1,
    breathe: t,
    cold: 0,
    lean: 0,
  };

  const monitorV = Math.max(window01(t, -1, 6.1, 0.3, 0.45), window01(t, 9.7, 14.45, 0.4, 0.3), window01(t, 16.9, 33.55, 0.4, 0.4));
  const showInf = t < 14.5 ? ramp(t, 11.6, 12.1) : ramp(t, 25.6, 26.2);
  const subsHide = Math.max(window01(t, 35.35, 37.5, 0.2, 0.2), ramp(t, OUTRO_START, OUTRO_START + 0.4));

  return (
    <CastCtx.Provider value={cast}>
    <AbsoluteFill style={{ backgroundColor: "#04070d", overflow: "hidden" }}>
      {/* ================= IMAGE CAST: night → morning → twist, one continuous shot ================= */}
      {img && t < 12.5 ? <BedScene s={bedShot} /> : null}
      {/* ================= NIGHT ================= */}
      {nightV > 0.001 ? (
        <AbsoluteFill style={{ opacity: nightV }}>
          {img ? null : <NightBed s={night} cam={nightCam} />}
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,8,0.75) 100%)" }} />
          <AbsoluteFill style={{ boxShadow: `inset 0 0 ${180 + 80 * throb}px rgba(255,30,40,${0.5 * throb})` }} />
        </AbsoluteFill>
      ) : null}
      {/* sunrise flare between night and morning */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 25% 30%, rgba(255,214,160,0.95), rgba(255,180,120,0) 65%)", opacity: window01(t, 5.95, 6.75, 0.35, 0.4) * 0.9 }} />

      {/* ================= MORNING + X-RAY LENS ================= */}
      {morningV > 0.001 && t < 12.5 ? (
        <AbsoluteFill style={{ opacity: morningV }}>
          {img ? null : <MorningRoom s={morning} cam={mCam} />}
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(20,8,0,0.45) 100%)" }} />
        </AbsoluteFill>
      ) : null}
      {lensR > 1 && t < 14.6 ? (
        <AbsoluteFill style={{ clipPath: `circle(${lensR}px at ${lensC[0] * (1 - lensCamBlend) + (W / 2) * lensCamBlend}px ${lensC[1] * (1 - lensCamBlend) + (H / 2) * lensCamBlend}px)`, opacity: 1 - ramp(t, 14.25, 14.55) }}>
          <MolarBlock s={ts} cam={xrCam} />
          {/* scan line */}
          <AbsoluteFill style={{ opacity: 1 - lensCamBlend }}>
            <div style={{ position: "absolute", left: 0, width: W, top: lensC[1] - lensR + scanY * lensR * 2, height: 6, background: "linear-gradient(90deg, transparent, rgba(140,240,255,0.8), transparent)" }} />
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      {lensR > 1 && t < 12.5 ? (
        <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: 1 - lensCamBlend }}>
          <circle cx={lensC[0]} cy={lensC[1]} r={lensR} fill="none" stroke="#8ff0ff" strokeWidth={4} opacity={0.9} />
          <circle cx={lensC[0]} cy={lensC[1]} r={lensR + 14} fill="none" stroke="#8ff0ff" strokeWidth={1.5} opacity={0.4} strokeDasharray="6 10" />
          <text x={lensC[0]} y={lensC[1] - lensR - 26} textAnchor="middle" fontFamily={sans} fontWeight={600} fontSize={26} fill="#8ff0ff" letterSpacing={6} opacity={ramp(t, 9.7, 10)}>
            X-RAY
          </text>
        </svg>
      ) : null}
      {/* the lesion seen on the radiograph */}
      <Callout at={toScreen([APEX_M[0] + 40, APEX_M[1] - 30], xrCam)} d={[190, -250]} ar="آفة حول الجذر" en="Periapical lesion" color="#8ff0ff" v={xrayFull * window01(t, 12.6, 14.3, 0.35, 0.25)} />
      {/* thesis */}
      {t > B.notHealing - 0.1 && t < 14.6 ? (
        <div
          style={{
            position: "absolute",
            top: 1240,
            width: W,
            textAlign: "center",
            direction: "rtl",
            fontFamily: arabicDisplay,
            fontWeight: 800,
            fontSize: 96,
            color: "#fff",
            opacity: window01(t, B.notHealing - 0.05, 14.5, 0.25, 0.25),
            transform: `scale(${1.15 - 0.15 * ramp(t, B.notHealing - 0.05, B.notHealing + 0.3, Easing.out(Easing.cubic))})`,
            textShadow: "0 10px 40px rgba(0,0,0,0.7)",
          }}
        >
          <span style={{ color: ACCENT.red }}>≠</span> الشفاء
        </div>
      ) : null}

      {/* ================= INSIDE THE TOOTH ================= */}
      {blockV > 0.001 && t < 38.2 ? (
        <AbsoluteFill style={{ opacity: blockV }}>
          <MolarBlock s={ts} cam={bCam} dim={0.72 * messageDim} />
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,0.6) 100%)" }} />
          <Chip v={window01(t, 14.6, 16.2, 0.3, 0.35)} top={190} color="#cfe0ff" size={34}>
            ⟲ قبل أسابيع… <span style={{ fontFamily: sans, fontWeight: 500, fontSize: 24, opacity: 0.7 }}>Weeks earlier</span>
          </Chip>
          <Callout at={P([410, 520])} d={[-120, -170]} ar="المينا" en="Enamel" color={ACCENT.ice} v={window01(t, 14.75, 16.1, 0.3, 0.3)} />
          <Callout at={P([660, 780])} d={[150, 150]} ar="العاج" en="Dentin" color={ACCENT.gold} v={window01(t, 14.95, 16.1, 0.3, 0.3)} />
          <Callout at={P([548, 520])} d={[180, -150]} ar="تسوّس عميق" en="Deep caries" color={ACCENT.amber} v={window01(t, B.deepens + 0.1, 17.4, 0.3, 0.3)} />
          <Callout at={P([540, 640])} d={[-200, 190]} ar="اللبّ: أعصاب وأوعية" en="Pulp: nerves & vessels" color="#ff8a8a" v={window01(t, B.pulp, 17.55, 0.3, 0.3)} />
          <Callout at={P([545, 660])} d={[190, 200]} ar="التهاب اللبّ" en="Pulpitis" color={ACCENT.red} v={window01(t, B.inflam, 20.5, 0.3, 0.3)} />
          <Callout at={P([540, 650])} d={[-190, -210]} ar="موت اللبّ" en="Pulp necrosis" color="#b9a99a" v={window01(t, B.die + 0.1, 23.6, 0.3, 0.3)} />
          <Callout at={P([442, 950])} d={[-150, 120]} ar="العصب يتوقف" en="Nerve stops signalling" color="#e8d38a" v={window01(t, B.nerves, 23.6, 0.3, 0.3)} />
          <Callout at={P([520, 660])} d={[190, -170]} ar="بكتيريا" en="Bacteria" color="#c9a7ff" v={window01(t, B.bacteria, 27.6, 0.3, 0.3)} />
          <Callout at={P([645, 980])} d={[150, -130]} ar="قنوات الجذر" en="Root canals" color="#c9a7ff" v={window01(t, B.canals, 30.0, 0.3, 0.3)} />
          <Callout at={P([560, 1230])} d={[150, 130]} ar="الأنسجة المحيطة" en="Periapical tissues" color="#e9c9a8" v={window01(t, B.surrounding, 31.6, 0.3, 0.3)} />
          <Callout at={P([410, 1160])} d={[90, -300]} ar="التهاب حول الذروة" en="Apical periodontitis" color={ACCENT.red} v={window01(t, B.inflam2, 33.6, 0.3, 0.3)} />
          <Callout at={P([470, 1225])} d={[170, 150]} ar="خُراج" en="Abscess" color="#f1d77a" v={window01(t, B.abscess, 33.6, 0.3, 0.3)} />
          {/* nuance: necrosis is one possible reason, not every case */}
          <Chip v={window01(t, 23.85, 27.45, 0.35, 0.35)} top={1330} size={30} color="#e9eef7">
            موت العصب أحد الأسباب المحتملة لاختفاء الألم — وليس كلّها
          </Chip>
        </AbsoluteFill>
      ) : null}

      {/* irony inset: meanwhile, he thinks he is cured */}
      {window01(t, 24.3, 25.95, 0.3, 0.3) > 0.001 ? (
        <div
          style={{
            position: "absolute",
            left: 640,
            top: 380,
            width: 360,
            height: 460,
            borderRadius: 32,
            overflow: "hidden",
            border: "2px solid rgba(255,255,255,0.4)",
            boxShadow: "0 24px 60px rgba(0,0,0,0.6)",
            opacity: window01(t, 24.3, 25.95, 0.3, 0.3),
            transform: `scale(${0.9 + 0.1 * ramp(t, 24.3, 24.7, Easing.out(Easing.back(1.5)))})`,
          }}
        >
          <div style={{ position: "absolute", left: -360, top: -630, width: W, height: H, transform: "scale(0.55)", transformOrigin: "540px 820px" }}>
            {img ? null : <MorningRoom s={{ ...morning, expr: { smile: 1, open: 0.2 }, cold: 0, breathe: t }} cam={{ x: 540, y: 900, z: 1.15 }} id="ins" />}
          </div>
          {img ? <ReliefInset t={t} /> : null}
          <div style={{ position: "absolute", bottom: 0, width: "100%", padding: "14px 0 18px", background: "linear-gradient(transparent, rgba(0,0,0,0.75))", textAlign: "center", fontFamily: arabic, fontWeight: 700, fontSize: 28, color: "#fff", direction: "rtl" }}>
            «الحمد لله… راحت»
          </div>
        </div>
      ) : null}

      {/* ================= THE LESSON ================= */}
      {messageV > 0.001 ? (
        <AbsoluteFill style={{ opacity: messageV }}>
          <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
            <defs>
              <linearGradient id="msgLine" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#9aa4b2" stopOpacity={0} />
                <stop offset="20%" stopColor="#d5dbe4" />
                <stop offset="80%" stopColor="#d5dbe4" />
                <stop offset="100%" stopColor="#9aa4b2" stopOpacity={0} />
              </linearGradient>
            </defs>
            {/* the flatline, split by the ≠ */}
            <path d={`M0 980 L${(W / 2 - 110 * neq) * Math.min(1, lineDraw * 2)} 980`} stroke="url(#msgLine)" strokeWidth={6} />
            <path d={`M${W / 2 + 110 * neq} 980 L${W / 2 + 110 * neq + (W / 2 - 110 * neq) * Math.max(0, lineDraw * 2 - 1)} 980`} stroke="url(#msgLine)" strokeWidth={6} />
            <g opacity={neq} transform={`translate(${W / 2} 980) scale(${neq})`}>
              <rect x={-70} y={-30} width={140} height={14} rx={7} fill={ACCENT.gold} />
              <rect x={-70} y={16} width={140} height={14} rx={7} fill={ACCENT.gold} />
              <rect x={-8} y={-74} width={16} height={148} rx={8} fill={ACCENT.red} transform="rotate(28)" />
            </g>
          </svg>
          <div style={{ position: "absolute", top: 760, width: W, textAlign: "center", direction: "rtl", fontFamily: arabicDisplay, fontWeight: 800, fontSize: 104, color: "#fff", opacity: msg1, transform: `translateY(${(1 - msg1) * 30}px)`, filter: `blur(${(1 - msg1) * 8}px)` }}>
            اختفاء الألم
          </div>
          <div style={{ position: "absolute", top: 1060, width: W, textAlign: "center", direction: "rtl", fontFamily: arabicDisplay, fontWeight: 800, fontSize: 112, color: ACCENT.gold, opacity: msg2, transform: `translateY(${(1 - msg2) * -30}px)`, filter: `blur(${(1 - msg2) * 8}px)`, textShadow: `0 0 40px ${ACCENT.gold}55` }}>
            الشفاء
          </div>
          {img ? <PresenterPlate t={t} v={ramp(t, B.therefore + 0.15, 34.5, Easing.out(Easing.cubic))} /> : null}
          <div style={{ position: "absolute", top: 1280, width: W, textAlign: "center", fontFamily: serif, fontSize: 34, color: "rgba(255,255,255,0.6)", opacity: msg2, letterSpacing: 2 }}>
            No pain ≠ healed
          </div>
        </AbsoluteFill>
      ) : null}

      {/* ================= ACTION: book a check-up ================= */}
      {phoneV > 0.001 && t < OUTRO_START + 0.6 ? (
        <AbsoluteFill style={{ opacity: phoneV }}>
          {img ? <PhoneScene t={t} cam={camAt(t, IMG_PHONE_CAM)} /> : <MorningRoom s={phone} cam={camAt(t, PHONE_CAM)} id="ph" />}
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, transparent 50%, rgba(10,6,0,0.5) 100%)" }} />
          <AbsoluteFill style={{ transform: img ? "translateY(-790px)" : undefined }}>
            <PhoneCard v={ramp(t, 38.0, 38.4, Easing.out(Easing.cubic))} tick={ramp(t, 38.5, 39.15)} />
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}

      {/* ================= HUD ================= */}
      <Monitor t={t} v={monitorV * (outroOn ? 0 : 1)} sig={signal} showInfection={showInf} />
      <Subtitles t={t} lines={LINES} hide={subsHide} />
      <Brand t={t} hide={ramp(t, OUTRO_START, OUTRO_START + 0.35)} />

      {/* ================= OUTRO ================= */}
      <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={OUTRO_SECONDS * FPS} layout="none">
        <DtSidiOutro />
      </Sequence>

      {/* ================= AUDIO: voice untouched, effects underneath ================= */}
      <Audio src={staticFile(VOICE)} volume={1} />
      {SFX.map(([when, name, vol, dur], i) => (
        <Sequence key={i} from={Math.round(when * FPS)} durationInFrames={dur ? Math.round(dur * FPS) : undefined} layout="none">
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
    </CastCtx.Provider>
  );
};
