import React from "react";
import { AbsoluteFill, Audio, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { arabic, arabicDisplay, lerpPts, sans, serif, smoothPath } from "../../studio";
import type { Pt } from "../../studio";
import { BONE, DENTIN, GUM_L, GUM_R, OUTER, PULP } from "../ep01/geometry";
import { BUGS, GAP_CLOSED, GAP_OPEN, LES_0, LES_1, LES_2, LES_CENTER, RESTO } from "./anatomy07";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";
import { Subtitles07 } from "./Subtitles07";
import { OutroLight07 } from "./OutroLight07";

/**
 * Ep07 «التسوّس تحت الحشوة» (secondary caries), the owner's light 2D medical-illustration direction:
 * one original mesio-distal section of a lower molar with an MO composite. The camera travels on that one
 * drawing; the outside view turns into the section with a scan cut; the marginal gap, the biofilm and the
 * lesion are morphing point arrays, each motion on the word that explains it.
 */

export const FPS = 30;
export const EP07_FRAMES = Math.round((OUTRO_START + 3) * FPS);

// ---------------------------------------------------------------- palette (light)
export const C = {
  bg0: "#fbfcfe",
  bg1: "#e8eff7",
  ink: "#0d1d36",
  inkSoft: "#4a5d78",
  teal: "#178f86",
  amber: "#cf7a1e",
  red: "#c8434f",
  gold: "#b8913f",
  violet: "#6d55c4",
  enamelLine: "#8ea3b8",
  dentinLine: "#c9a066",
};

// ---------------------------------------------------------------- time helpers
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const EASE = Easing.bezier(0.22, 1, 0.36, 1);
const IO = Easing.inOut(Easing.cubic);
const ss = (t: number, a: number, b: number, e: (x: number) => number = IO) => interpolate(t, [a, b], [0, 1], { ...clamp, easing: e });
const win = (t: number, a: number, b: number, fi = 0.35, fo = 0.35) => Math.min(ss(t, a, a + fi, EASE), 1 - ss(t, b - fo, b));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------------------------------------------------------------- camera on the drawing
type Cam = { x: number; y: number; z: number };
const KEYS: [number, Cam][] = [
  [0, { x: 500, y: 800, z: 0.86 }],
  [3.9, { x: 490, y: 780, z: 0.95 }],
  [4.7, { x: 470, y: 760, z: 0.98 }],
  [6.6, { x: 450, y: 750, z: 1.02 }],
  [7.4, { x: 500, y: 790, z: 0.9 }],
  [8.3, { x: 480, y: 760, z: 0.95 }],
  [9.8, { x: 236, y: 570, z: 2.75 }],
  [14.6, { x: 228, y: 572, z: 2.95 }],
  [16.6, { x: 330, y: 600, z: 1.55 }],
  [19.4, { x: 345, y: 610, z: 1.62 }],
  [20.4, { x: 490, y: 770, z: 0.92 }],
  [26.9, { x: 500, y: 780, z: 0.98 }],
  [27.8, { x: 270, y: 560, z: 1.9 }],
  [28.6, { x: 280, y: 566, z: 2.0 }],
  [31.8, { x: 500, y: 720, z: 0.88 }],
  [35.4, { x: 500, y: 705, z: 0.95 }],
  [40, { x: 500, y: 705, z: 0.96 }],
];
const camAt = (t: number): Cam => {
  let i = 0;
  while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const [ta, a] = KEYS[i];
  const [tb, b] = KEYS[i + 1];
  const k = ss(t, ta, tb);
  return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k) };
};
const BASE = 0.95;
const SCX = 540;
const SCY = 880;
const toScreen = (cam: Cam, p: Pt): Pt => [(p[0] - cam.x) * cam.z * BASE + SCX, (p[1] - cam.y) * cam.z * BASE + SCY];

// ---------------------------------------------------------------- story state
const lesionAt = (t: number): Pt[] => {
  // the hook shows the hidden lesion already there; «كيف» rewinds to a healthy margin; then it starts again
  if (t < B.how) return lerpPts(LES_1, LES_2, 0.55);
  if (t < B.time) return lerpPts(lerpPts(LES_1, LES_2, 0.55), LES_0, ss(t, B.how, B.how + 0.8));
  if (t < B.surprise + 1) return lerpPts(LES_0, LES_1, ss(t, B.newCaries - 0.1, B.newCaries + 1.0));
  return lerpPts(LES_1, LES_2, ss(t, B.spread - 0.9, B.spread + 1.1));
};
const gapAt = (t: number) => (t < B.how ? 1 : t < B.time ? 1 - ss(t, B.how, B.how + 0.8) : ss(t, B.gaps - 0.2, B.gaps + 0.9));
/** 0 = chalky white spot, 1 = brown cavitated dentin caries */
const lesionTone = (t: number) => (t < B.how ? 1 : t < B.time ? 1 : ss(t, B.newCaries + 0.3, B.newCaries + 1.4));

// ---------------------------------------------------------------- shared SVG defs
export const Defs: React.FC = () => (
  <defs>
    <linearGradient id="e7Enamel" x1="0" y1="180" x2="0" y2="700" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#ffffff" />
      <stop offset="1" stopColor="#e6edf3" />
    </linearGradient>
    <linearGradient id="e7Dentin" x1="0" y1="260" x2="0" y2="1420" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#f8e6bf" />
      <stop offset="1" stopColor="#e8c487" />
    </linearGradient>
    <radialGradient id="e7Pulp" cx="500" cy="620" r="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#f7a3a3" />
      <stop offset="1" stopColor="#d25b66" />
    </radialGradient>
    <linearGradient id="e7Resto" x1="150" y1="150" x2="500" y2="560" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#eef3f8" />
      <stop offset="1" stopColor="#cdd8e4" />
    </linearGradient>
    <linearGradient id="e7Gum" x1="0" y1="600" x2="0" y2="800" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#f7b9ba" />
      <stop offset="1" stopColor="#ea8c92" />
    </linearGradient>
    <linearGradient id="e7Bone" x1="0" y1="760" x2="0" y2="1500" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#f3e8d6" />
      <stop offset="1" stopColor="#e6d4b6" />
    </linearGradient>
    {/* the outside of the tooth: enamel crown fading into cementum at the CEJ */}
    <linearGradient id="e7Outside" x1="0" y1="180" x2="0" y2="1416" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#ffffff" />
      <stop offset="0.3" stopColor="#f0f4f7" />
      <stop offset="0.37" stopColor="#eef0ec" />
      <stop offset="0.43" stopColor="#eed9b1" />
      <stop offset="1" stopColor="#d6b07a" />
    </linearGradient>
    <linearGradient id="e7Side" x1="200" y1="0" x2="800" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#7d8ea3" stopOpacity="0.28" />
      <stop offset="0.25" stopColor="#7d8ea3" stopOpacity="0" />
      <stop offset="0.7" stopColor="#7d8ea3" stopOpacity="0" />
      <stop offset="1" stopColor="#7d8ea3" stopOpacity="0.34" />
    </linearGradient>
    <pattern id="e7Tubules" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(-12)">
      <path d="M0 13 Q6.5 7 13 13 T26 13" fill="none" stroke="#c99a5a" strokeWidth="0.9" strokeOpacity="0.45" />
    </pattern>
    <pattern id="e7Rods" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(70)">
      <line x1="0" y1="0" x2="0" y2="9" stroke="#b8c7d6" strokeWidth="0.8" strokeOpacity="0.55" />
    </pattern>
    <pattern id="e7Trab" width="46" height="46" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="14" r="7" fill="none" stroke="#d6bf98" strokeWidth="2" />
      <circle cx="34" cy="30" r="9" fill="none" stroke="#d6bf98" strokeWidth="2" />
      <circle cx="36" cy="8" r="4" fill="none" stroke="#d6bf98" strokeWidth="1.6" />
    </pattern>
    <clipPath id="e7Tooth">
      <path d={smoothPath(OUTER)} />
    </clipPath>
  </defs>
);

// ---------------------------------------------------------------- the section
export const Section: React.FC<{ t: number }> = ({ t }) => {
  const les = lesionAt(t);
  const gap = lerpPts(GAP_CLOSED, GAP_OPEN, gapAt(t));
  const tone = lesionTone(t);
  const breathe = 0.5 + 0.5 * Math.sin(t * 2.2);
  const brown = `rgb(${lerp(238, 166, tone)},${lerp(230, 112, tone)},${lerp(214, 62, tone)})`;
  const brownCore = `rgb(${lerp(226, 122, tone)},${lerp(214, 78, tone)},${lerp(194, 40, tone)})`;
  const lesVis = t < B.time ? 1 : ss(t, B.newCaries - 0.2, B.newCaries + 0.4);
  return (
    <g>
      <path d={smoothPath(BONE)} fill="url(#e7Bone)" />
      <path d={smoothPath(BONE)} fill="url(#e7Trab)" opacity={0.7} />
      {/* periodontal ligament */}
      <path d={smoothPath(OUTER)} fill="none" stroke="#e7b3a4" strokeWidth={9} />
      {/* enamel, dentin, pulp */}
      <path d={smoothPath(OUTER)} fill="url(#e7Enamel)" stroke={C.enamelLine} strokeWidth={2.4} />
      <path d={smoothPath(OUTER)} fill="url(#e7Rods)" />
      <path d={smoothPath(DENTIN)} fill="url(#e7Dentin)" stroke={C.dentinLine} strokeWidth={1.8} />
      <path d={smoothPath(DENTIN)} fill="url(#e7Tubules)" />
      <path d={smoothPath(PULP)} fill="url(#e7Pulp)" stroke="#b9505b" strokeWidth={2} opacity={0.92 + 0.08 * breathe} />
      <path d="M430 520 C470 600 450 700 410 830 M560 520 C540 600 560 720 590 840" fill="none" stroke="#b9424f" strokeWidth={2} strokeOpacity={0.4} />
      {/* the lesion, clipped to the tooth */}
      <g clipPath="url(#e7Tooth)" opacity={lesVis}>
        <path d={smoothPath(les)} fill={brown} opacity={0.5} stroke={brown} strokeWidth={14} strokeOpacity={0.35} strokeLinejoin="round" />
        <path d={smoothPath(les)} fill={brownCore} opacity={0.85} />
      </g>
      {/* the composite, clipped to the tooth outline */}
      <g clipPath="url(#e7Tooth)">
        <path d={smoothPath(RESTO, 0.6)} fill="url(#e7Resto)" stroke="#7d93aa" strokeWidth={2.6} />
        <path d="M200 200 L470 200" stroke="#ffffff" strokeOpacity={0.55} strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* the marginal gap */}
      <g clipPath="url(#e7Tooth)">
        <path d={smoothPath(gap, 0.4)} fill="#5d4636" opacity={0.75 * gapAt(t)} />
      </g>
      {/* gingiva */}
      <path d={smoothPath(GUM_L)} fill="url(#e7Gum)" stroke="#d4767c" strokeWidth={2} />
      <path d={smoothPath(GUM_R)} fill="url(#e7Gum)" stroke="#d4767c" strokeWidth={2} />
    </g>
  );
};

// ---------------------------------------------------------------- the outside view
export const Outside: React.FC<{ t: number; rim?: number }> = ({ t, rim = 0 }) => {
  const sweep = ss(t, B.intact - 0.1, B.intact + 1.1);
  return (
    <g>
      <path d={smoothPath(BONE)} fill="url(#e7Bone)" />
      <path d={smoothPath(BONE)} fill="url(#e7Trab)" opacity={0.5} />
      <path d={smoothPath(OUTER)} fill="url(#e7Outside)" stroke={C.enamelLine} strokeWidth={2.4} />
      <path d={smoothPath(OUTER)} fill="url(#e7Side)" />
      {/* buccal groove and cusp ridges */}
      <path d="M500 252 C504 300 498 360 500 420" fill="none" stroke="#b9c6d3" strokeWidth={3} strokeLinecap="round" />
      <path d="M612 206 C640 260 650 330 640 400 M384 200 C360 260 350 330 360 400" fill="none" stroke="#d5dee7" strokeWidth={6} strokeLinecap="round" />
      <ellipse cx={600} cy={330} rx={70} ry={120} fill="#ffffff" opacity={0.6} />
      {/* the composite as seen from outside: a slightly cooler, polished patch with a fine margin line */}
      <g clipPath="url(#e7Tooth)">
        <path d={smoothPath(RESTO, 0.6)} fill="#e9eef3" stroke="#a7b6c6" strokeWidth={1.8} />
        <rect x={lerp(80, 560, sweep)} y={140} width={60} height={440} fill="#ffffff" opacity={0.75 * Math.sin(Math.PI * sweep)} transform={`skewX(-18)`} />
      </g>
      {rim > 0 ? <path d={smoothPath(OUTER)} fill="none" stroke={C.gold} strokeWidth={5} strokeOpacity={0.55 * rim} /> : null}
      <path d={smoothPath(GUM_L)} fill="url(#e7Gum)" stroke="#d4767c" strokeWidth={2} />
      <path d={smoothPath(GUM_R)} fill="url(#e7Gum)" stroke="#d4767c" strokeWidth={2} />
    </g>
  );
};

// ---------------------------------------------------------------- bacteria + acid
const Bugs: React.FC<{ t: number; vis: number }> = ({ t, vis }) => {
  if (t < B.bacteria - 0.3 || vis <= 0.01) return null;
  const film = ss(t, B.pile, B.pile + 1.2);
  return (
    <g opacity={vis}>
      <path d="M206 522 C190 526 170 540 166 560 C164 580 180 598 204 600 C212 592 214 576 214 562 C214 546 212 532 206 522 Z" fill={C.violet} opacity={0.2 * film} />
      <path d="M212 556 C236 557 270 559 300 560 C270 562 236 564 212 566 Z" fill={C.violet} opacity={0.22 * film} />
      {BUGS.map((b, i) => {
        const k = ss(t, B.bacteria - 0.2 + b.delay, B.bacteria + 0.9 + b.delay, EASE);
        if (k <= 0) return null;
        const wob = Math.sin(t * 3 + i) * 1.2 * (1 - film * 0.6);
        const x = lerp(b.from[0], b.home[0], k) + wob;
        const y = lerp(b.from[1], b.home[1], k) + Math.cos(t * 2.4 + i) * 1;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${b.rot + t * 8 * (1 - film)})`} opacity={k}>
            {b.kind === "r" ? (
              <rect x={-5} y={-1.9} width={10} height={3.8} rx={1.9} fill={C.violet} stroke="#4b379a" strokeWidth={0.6} />
            ) : (
              <circle r={2.4} fill="#8a74d6" stroke="#4b379a" strokeWidth={0.6} />
            )}
          </g>
        );
      })}
      {/* acid (H+) diffusing into the enamel next to the margin */}
      {Array.from({ length: 10 }, (_, i) => {
        const p = ((t - B.newCaries) * 0.6 + i / 10) % 1;
        const on = win(t, B.newCaries - 0.2, B.surprise + 1.2, 0.4, 0.6);
        if (on <= 0) return null;
        return <circle key={i} cx={206 + p * 40 + (i % 3) * 6} cy={566 + p * 26 + (i % 4) * 3} r={1.6} fill={C.amber} opacity={on * (1 - p)} />;
      })}
    </g>
  );
};

// ---------------------------------------------------------------- instruments (exam)
const Explorer: React.FC<{ k: number; t: number }> = ({ k, t }) => {
  const probe = Math.sin(Math.max(0, t - B.exam) * 5) * 4;
  const dx = (1 - k) * -160;
  const dy = (1 - k) * -120;
  return (
    <g transform={`translate(${dx + probe} ${dy})`} opacity={k}>
      <path d="M-180 120 L92 404" stroke="#7a8796" strokeWidth={26} strokeLinecap="round" />
      <path d="M-180 120 L92 404" stroke="#e5ebf1" strokeWidth={14} strokeLinecap="round" strokeOpacity={0.8} />
      <path d="M92 404 C150 470 160 520 190 548 C200 556 206 560 210 562" fill="none" stroke="#6e7b8a" strokeWidth={7} strokeLinecap="round" />
      <path d="M92 404 C150 470 160 520 190 548" fill="none" stroke="#f3f6f9" strokeWidth={2.4} strokeLinecap="round" />
    </g>
  );
};
const Mirror: React.FC<{ k: number }> = ({ k }) => (
  <g transform={`translate(${(1 - k) * -200} ${(1 - k) * 80})`} opacity={k}>
    <path d="M-160 760 L90 640" stroke="#7a8796" strokeWidth={22} strokeLinecap="round" />
    <circle cx={128} cy={622} r={58} fill="#c9d3dd" stroke="#7a8796" strokeWidth={7} />
    <circle cx={128} cy={622} r={48} fill="url(#e7Enamel)" opacity={0.95} />
    <path d="M100 596 Q128 584 150 600" stroke="#ffffff" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.8} />
  </g>
);

// ---------------------------------------------------------------- the radiograph (drawn simulation)
const Radiograph: React.FC<{ t: number; k: number }> = ({ t, k }) => {
  if (k <= 0) return null;
  const les = LES_2;
  const pulse = 0.5 + 0.5 * Math.sin((t - B.xray) * 4);
  const lock = ss(t, B.detect - 0.1, B.detect + 0.5, EASE);
  const ok = ss(t, 30.3, 30.8, EASE);
  return (
    <div style={{ position: "absolute", left: 120, top: 360, width: 840, height: 1030, opacity: k, transform: `translateY(${(1 - k) * 40}px) scale(${0.96 + 0.04 * k})` }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 34, background: "#ffffff", boxShadow: "0 30px 70px rgba(13,29,54,0.16)", border: "1px solid #dbe3ec" }} />
      <div style={{ position: "absolute", left: 34, top: 34, right: 34, bottom: 120, borderRadius: 22, background: "linear-gradient(160deg, #50657d, #33465d)", overflow: "hidden" }}>
        <svg width={772} height={876} viewBox="0 0 772 876">
          <g transform={`translate(106 -46) scale(0.56)`}>
            <path d={smoothPath(BONE)} fill="#8191a3" opacity={0.55} />
            <path d={smoothPath(OUTER)} fill="#e9eef3" />
            <path d={smoothPath(DENTIN)} fill="#a9b6c4" />
            <path d={smoothPath(PULP)} fill="#53677e" />
            <g clipPath="url(#e7ToothX)">
              <path d={smoothPath(les)} fill="#22303f" opacity={0.75 + 0.25 * pulse} stroke="#22303f" strokeWidth={10} strokeOpacity={0.5} />
              <path d={smoothPath(RESTO, 0.6)} fill="#ffffff" />
            </g>
            <defs>
              <clipPath id="e7ToothX">
                <path d={smoothPath(OUTER)} />
              </clipPath>
            </defs>
            <circle cx={LES_CENTER[0]} cy={LES_CENTER[1] + 10} r={lerp(140, 92, lock)} fill="none" stroke="#f2c76b" strokeWidth={5} strokeOpacity={lock} strokeDasharray="14 10" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 22, bottom: 16, fontFamily: arabic, fontWeight: 700, fontSize: 26, color: "rgba(255,255,255,0.8)", direction: "rtl" }}>محاكاة توضيحية</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 30, display: "flex", justifyContent: "center", alignItems: "center", gap: 16, direction: "rtl" }}>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 40, color: C.ink }}>ظلّ التسوّس تحت الحشوة</div>
        <div style={{ opacity: ok, transform: `scale(${0.8 + 0.2 * ok})`, display: "flex", alignItems: "center", gap: 8, padding: "6px 18px", borderRadius: 30, background: "#e3f4f1", color: C.teal, fontFamily: arabic, fontWeight: 700, fontSize: 30 }}>
          ✓ اكتشاف مبكر
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- HUD pieces
const Brand: React.FC = () => (
  <div style={{ position: "absolute", left: 64, top: 70, direction: "ltr" }}>
    <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 50, color: C.ink, lineHeight: 1 }}>Dt Sidi</div>
    <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 10 }}>
      <div style={{ width: 34, height: 1.5, background: C.gold }} />
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 17, letterSpacing: 5, color: C.gold }}>DENTAL EDUCATION</div>
    </div>
  </div>
);

type Part = { s: string; c?: string };
const Headline: React.FC<{ t: number; a: number; b: number; parts: Part[]; kicker?: string; chip?: string; size?: number; top?: number }> = ({ t, a, b, parts, kicker, chip, size = 74, top = 190 }) => {
  const k = win(t, a, b, 0.45, 0.3);
  if (k <= 0) return null;
  return (
    <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", opacity: k, transform: `translateY(${(1 - k) * 24}px)` }}>
      {kicker ? <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 30, color: C.teal, direction: "rtl", marginBottom: 6 }}>{kicker}</div> : null}
      <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: size, lineHeight: 1.35, color: C.ink, direction: "rtl", maxWidth: 940, textAlign: "center" }}>
        {parts.map((p, i) => (
          <span key={i} style={{ color: p.c ?? C.ink }}>
            {p.s}
          </span>
        ))}
      </div>
      {chip ? (
        <div style={{ marginTop: 10, fontFamily: sans, fontWeight: 600, fontSize: 24, letterSpacing: 1, color: C.inkSoft, padding: "6px 18px", borderRadius: 30, border: "1px solid #cbd6e2", background: "rgba(255,255,255,0.7)" }}>{chip}</div>
      ) : null}
    </div>
  );
};

const Pin: React.FC<{ t: number; a: number; b: number; at: Pt; text: string; dx?: number; dy?: number; color?: string }> = ({ t, a, b, at, text, dx = 160, dy = -150, color = C.ink }) => {
  const k = win(t, a, b, 0.4, 0.3);
  if (k <= 0) return null;
  const [x, y] = at;
  const lx = x + dx;
  const ly = y + dy;
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: k }}>
        <circle cx={x} cy={y} r={9} fill="#ffffff" stroke={color} strokeWidth={3} />
        <path d={`M${x} ${y} L${lerp(x, lx, k)} ${lerp(y, ly, k)}`} stroke={color} strokeWidth={2.4} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: lx,
          top: ly,
          transform: `translate(${dx >= 0 ? "-10%" : "-90%"}, -100%) scale(${0.9 + 0.1 * k})`,
          opacity: k,
          padding: "10px 20px",
          borderRadius: 18,
          background: "#ffffff",
          boxShadow: "0 10px 30px rgba(13,29,54,0.14)",
          border: `1.5px solid ${color}33`,
          fontFamily: arabic,
          fontWeight: 700,
          fontSize: 34,
          color,
          direction: "rtl",
          whiteSpace: "nowrap",
        }}
      >
        {text}
      </div>
    </>
  );
};

/** a calm, flat pain trace: the pulp is not reporting pain yet */
const NoPain: React.FC<{ t: number; a: number; b: number; at: Pt; text: string }> = ({ t, a, b, at, text }) => {
  const k = win(t, a, b, 0.4, 0.3);
  if (k <= 0) return null;
  const draw = ss(t, a, a + 0.9, EASE);
  return (
    <div style={{ position: "absolute", left: at[0], top: at[1], transform: `translate(-50%, -50%) scale(${0.92 + 0.08 * k})`, opacity: k, display: "flex", alignItems: "center", gap: 14, padding: "12px 22px", borderRadius: 26, background: "#ffffff", boxShadow: "0 12px 30px rgba(13,29,54,0.14)", direction: "rtl" }}>
      <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 34, color: C.teal, whiteSpace: "nowrap" }}>{text}</div>
      <svg width={120} height={40} viewBox="0 0 120 40">
        <path d="M2 20 H118" stroke="#d7e1ea" strokeWidth={4} strokeLinecap="round" />
        <path d="M2 20 H118" stroke={C.teal} strokeWidth={4} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
      </svg>
    </div>
  );
};

const Verdict: React.FC<{ t: number; a: number; b: number; left: string; right: string; strike?: boolean }> = ({ t, a, b, left, right, strike }) => {
  const k = win(t, a, b, 0.5, 0.4);
  if (k <= 0) return null;
  const neq = ss(t, a + 0.35, a + 0.9, EASE);
  return (
    <div style={{ position: "absolute", left: 90, right: 90, top: 1040, opacity: k, transform: `translateY(${(1 - k) * 40}px)` }}>
      <div style={{ borderRadius: 34, background: "rgba(255,255,255,0.96)", boxShadow: "0 30px 70px rgba(13,29,54,0.16)", border: "1px solid #dbe3ec", padding: "38px 30px", display: "flex", alignItems: "center", justifyContent: "center", gap: 28, direction: "rtl" }}>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 62, color: C.ink }}>{left}</div>
        <div style={{ position: "relative", fontFamily: sans, fontWeight: 700, fontSize: 84, color: C.red, opacity: neq, transform: `scale(${0.6 + 0.4 * neq})` }}>≠</div>
        <div style={{ position: "relative", fontFamily: arabicDisplay, fontWeight: 800, fontSize: 62, color: C.teal }}>
          {right}
          {strike ? <div style={{ position: "absolute", left: 0, right: 0, top: "54%", height: 6, borderRadius: 3, background: C.red, transformOrigin: "100% 50%", transform: `scaleX(${neq})` }} /> : null}
        </div>
      </div>
    </div>
  );
};

const Clock: React.FC<{ t: number }> = ({ t }) => {
  const k = win(t, B.time - 0.1, B.gaps + 0.2, 0.4, 0.4);
  if (k <= 0) return null;
  const a = ss(t, B.time, B.gaps, Easing.linear) * 300;
  return (
    <svg width={150} height={150} viewBox="0 0 150 150" style={{ position: "absolute", left: 840, top: 420, opacity: k }}>
      <circle cx={75} cy={75} r={62} fill="#ffffff" stroke="#cbd6e2" strokeWidth={3} />
      <path d={describeArc(75, 75, 62, 0, a)} fill="none" stroke={C.teal} strokeWidth={6} strokeLinecap="round" />
      <path d={`M75 75 L${75 + 40 * Math.sin((a * Math.PI) / 180)} ${75 - 40 * Math.cos((a * Math.PI) / 180)}`} stroke={C.ink} strokeWidth={4} strokeLinecap="round" />
      <circle cx={75} cy={75} r={5} fill={C.ink} />
    </svg>
  );
};
function describeArc(cx: number, cy: number, r: number, a0: number, a1: number) {
  const p = (a: number) => [cx + r * Math.sin((a * Math.PI) / 180), cy - r * Math.cos((a * Math.PI) / 180)];
  const [x0, y0] = p(a0);
  const [x1, y1] = p(Math.max(a0 + 0.01, a1));
  return `M${x0} ${y0} A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`;
}

const Prevention: React.FC<{ t: number }> = ({ t }) => {
  const items = ["فحص دوري", "معجون بالفلورايد", "خيط الأسنان"];
  return (
    <div style={{ position: "absolute", top: 1300, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 18, direction: "rtl" }}>
      {items.map((s, i) => {
        const k = win(t, 32.6 + i * 0.35, OUTRO_START + 0.6, 0.45, 0.3);
        return (
          <div key={s} style={{ opacity: k, transform: `translateY(${(1 - k) * 20}px)`, padding: "12px 24px", borderRadius: 30, background: "#ffffff", boxShadow: "0 10px 26px rgba(13,29,54,0.12)", border: "1px solid #dbe3ec", fontFamily: arabic, fontWeight: 700, fontSize: 32, color: C.ink }}>
            <span style={{ color: C.teal }}>✓ </span>
            {s}
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- sound (no music; soft procedural effects)
const SFX: [string, number, number][] = [
  ["chime", B.intact, 0.1],
  ["whoosh", B.under - 0.1, 0.2],
  ["rewind", B.how, 0.16],
  ["tick", B.time + 0.05, 0.12],
  ["tick", B.time + 0.65, 0.1],
  ["tick", B.time + 1.25, 0.1],
  ["whoosh", B.surprise, 0.12],
  ["impact", B.notProof + 0.4, 0.12],
  ["impact", B.filled + 0.4, 0.1],
  ["scrape", B.exam + 0.15, 0.14],
  ["whoosh", B.xray - 0.1, 0.12],
  ["chime", 30.35, 0.12],
];

// ---------------------------------------------------------------- composition
export const DentalEp07: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const cam = camAt(t);

  // which drawing: outside view (hook, exam, finale) ↔ section; the reveal is a scan cut
  const scan = ss(t, B.under, B.under + 0.9, Easing.inOut(Easing.quad));
  const outsideExam = win(t, B.exam - 0.4, B.xray + 0.2, 0.45, 0.3);
  const finale = ss(t, B.remember - 0.2, B.remember + 0.6);
  const xray = win(t, B.xray, B.remember + 0.1, 0.45, 0.45);
  const scanX = lerp(120, 880, scan);
  const outsideOpacity = t < B.under + 1 ? 1 : Math.max(outsideExam, finale);
  const worldDim = 1 - 0.75 * xray;
  const cardDim = Math.max(win(t, B.notProof, B.filled - 0.05, 0.5, 0.3), win(t, B.filled, B.exam - 0.4, 0.4, 0.4));

  const P = (p: Pt) => toScreen(cam, p);
  const drift = Math.sin(t * 0.6) * 4;
  const scanScreen = toScreen(cam, [scanX, 0])[0];

  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 80% at 50% 38%, ${C.bg0} 0%, #f2f6fa 55%, ${C.bg1} 100%)` }}>
      {/* soft depth blobs */}
      <div style={{ position: "absolute", left: -260 + drift * 6, top: 1080, width: 900, height: 900, borderRadius: "50%", background: "radial-gradient(circle, rgba(23,143,134,0.08), transparent 65%)" }} />
      <div style={{ position: "absolute", left: 560 - drift * 5, top: 180, width: 760, height: 760, borderRadius: "50%", background: "radial-gradient(circle, rgba(184,145,63,0.08), transparent 65%)" }} />

      {/* ---------------- the world (one drawing, one camera) ---------------- */}
      <AbsoluteFill style={{ opacity: worldDim * (1 - 0.35 * cardDim) }}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <Defs />
          <defs>
            <clipPath id="e7ScanLeft">
              <rect x={-2000} y={-2000} width={scanX + 2000} height={6000} />
            </clipPath>
            <clipPath id="e7ScanRight">
              <rect x={scanX} y={-2000} width={4000} height={6000} />
            </clipPath>
          </defs>
          <g transform={`translate(${SCX} ${SCY}) scale(${cam.z * BASE}) translate(${-cam.x} ${-cam.y})`}>
            {/* section (under) */}
            <g clipPath={t < B.under + 1 ? "url(#e7ScanLeft)" : undefined} opacity={t < B.under ? 0 : 1}>
              <Section t={t} />
              <Bugs t={t} vis={t < B.under + 1 ? 1 : 1 - outsideOpacity} />
            </g>
            {/* outside view (over) */}
            <g clipPath={t < B.under + 1 && t >= B.under ? "url(#e7ScanRight)" : undefined} opacity={outsideOpacity}>
              <Outside t={t} rim={finale} />
              <Mirror k={outsideExam} />
              <Explorer k={outsideExam} t={t} />
            </g>
          </g>
        </svg>
        {/* the scan line of the reveal */}
        {scan > 0 && scan < 1 ? (
          <div style={{ position: "absolute", left: scanScreen - 3, top: 280, width: 6, height: 1250, borderRadius: 3, background: `linear-gradient(180deg, transparent, ${C.teal}, transparent)`, boxShadow: `0 0 24px ${C.teal}` }} />
        ) : null}
      </AbsoluteFill>

      <Radiograph t={t} k={xray} />

      {/* ---------------- HUD ---------------- */}
      <Brand />

      <Headline t={t} a={-1} b={B.under} kicker="الحلقة 07" parts={[{ s: "حشوتك " }, { s: "سليمة", c: C.teal }, { s: "؟" }]} />
      <Headline t={t} a={B.under} b={B.how - 0.1} parts={[{ s: "بس " }, { s: "تحتها…", c: C.amber }]} chip="Secondary caries" />
      <Headline t={t} a={B.how} b={B.time - 0.1} parts={[{ s: "كيف", c: C.amber }, { s: " بيصير؟" }]} />
      <Headline t={t} a={B.time} b={B.bacteria - 0.1} kicker="مع مرور الوقت" parts={[{ s: "فراغ عند " }, { s: "الحافة", c: C.amber }]} chip="Marginal gap" />
      <Headline t={t} a={B.bacteria} b={B.newCaries - 0.05} parts={[{ s: "بكتيريا " }, { s: "تتراكم", c: C.violet }]} chip="Biofilm" />
      <Headline t={t} a={B.newCaries} b={B.surprise - 0.05} parts={[{ s: "تسوّس " }, { s: "جديد", c: C.amber }]} chip="Caries adjacent to restorations" />
      <Headline t={t} a={B.surprise} b={B.notProof - 0.05} kicker="المفاجأة" parts={[{ s: "ينتشر " }, { s: "بصمت", c: C.red }]} chip="Often painless at first" />
      <Headline t={t} a={B.exam} b={B.remember - 0.1} kicker="الحل" parts={[{ s: "فحص دوري " }, { s: "+ أشعة", c: C.teal }]} chip="Bitewing radiograph" />
      <Headline t={t} a={B.remember} b={OUTRO_START + 0.5} kicker="تذكّر" size={82} parts={[{ s: "العناية " }, { s: "ما تنتهي", c: C.gold }, { s: " بالعلاج" }]} />

      {/* pins pinned to the anatomy through the camera */}
      <Pin t={t} a={B.caries} b={B.how - 0.1} at={P(LES_CENTER)} text="تسوّس مخفي" dx={230} dy={-210} color={C.amber} />
      <Pin t={t} a={B.gaps + 0.4} b={B.bacteria - 0.1} at={P([256, 562])} text="فراغ دقيق (مكبّر للتوضيح)" dx={40} dy={330} color={C.ink} />
      <Pin t={t} a={B.pile} b={B.newCaries - 0.05} at={P([186, 556])} text="بكتيريا + بقايا طعام" dx={90} dy={-260} color={C.violet} />
      <Pin t={t} a={B.newCaries + 0.4} b={B.surprise - 0.05} at={P([232, 588])} text="المينا تذوب عند الحافة" dx={60} dy={300} color={C.amber} />
      <Pin t={t} a={B.spread + 0.3} b={B.notProof - 0.05} at={P([320, 600])} text="التسوّس داخل العاج" dx={-60} dy={330} color={C.amber} />
      <Pin t={t} a={B.filling + 0.5} b={B.under} at={P([300, 300])} text="حشوة" dx={-170} dy={-120} color={C.inkSoft} />

      <NoPain t={t} a={B.noFeel} b={B.how - 0.1} at={P([620, 1000])} text="ولا ألم" />
      <NoPain t={t} a={B.noPain} b={B.notProof - 0.05} at={[760, 760]} text="لا ألم بالبداية" />

      <Clock t={t} />

      <Verdict t={t} a={B.notProof} b={B.filled - 0.05} left="لا ألم" right="سن سليم" />
      <Verdict t={t} a={B.filled} b={B.exam - 0.4} left="حشوة" right="حماية للأبد" strike />

      <Prevention t={t} />

      {/* subtitles */}
      <Subtitles07 lines={LINES} t={t} />

      {/* the light brand outro, on the last word */}
      <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={3 * FPS}>
        <OutroLight07 />
      </Sequence>

      {/* the owner's voice, whole and unchanged */}
      <Audio src={staticFile(VOICE)} volume={1} />
      {SFX.map(([name, at, vol], i) => (
        <Sequence key={i} from={Math.round(at * FPS)} durationInFrames={90}>
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

