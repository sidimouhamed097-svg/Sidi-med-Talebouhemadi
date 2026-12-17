import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Cam, H, W, clamp01, rng } from "./kit";

/**
 * Ep02 cast, version 3: the owner's approved 3D character renders, used directly as image plates
 * (never redrawn). Each plate is a background-free cut-out (rembg BiRefNet locally, plus a
 * flood-fill that keeps the bed, pillows and blanket). Life comes from layered 2.5D motion:
 * - camera moves on the plate, with a slower blurred bedroom backdrop (parallax) and faster dust;
 * - breathing (scale anchored at the hips) and small head/torso sway (rotation about the hips);
 * - natural blinking: an aligned closed-eye version of the same plate (eyelids transplanted from
 *   the owner's eyes-closed render with seamless cloning), shown for the blink frames;
 * - light grading per scene: moonlit night, sunrise time-lapse, warm morning, cold «twist».
 */

export type PlateId = "night_pain" | "bed_smile" | "close_neutral" | "close_relief" | "bed_phone" | "gesture";

/** Rest framing of each plate in the 1080×1920 frame (left, top, width) and its natural size. */
export const PLATES: Record<PlateId, { left: number; top: number; width: number; w: number; h: number; closed?: string; hip: [number, number] }> = {
  night_pain: { left: -110, top: 560, width: 1300, w: 1199, h: 1312, hip: [540, 1900] },
  bed_smile: { left: -110, top: 560, width: 1300, w: 1199, h: 1312, closed: "bed_smile_closed", hip: [540, 1900] },
  close_neutral: { left: -335, top: 321, width: 1750, w: 1312, h: 1199, closed: "close_neutral_closed", hip: [540, 2050] },
  close_relief: { left: -85, top: 253, width: 1250, w: 1086, h: 1448, hip: [540, 2050] },
  bed_phone: { left: -310, top: 787, width: 1700, w: 1536, h: 1024, hip: [540, 1900] },
  gesture: { left: -270, top: 880, width: 900, w: 1024, h: 1536, hip: [180, 1900] },
};

/** Image-pixel point of a plate → frame point (rest framing). */
export const platePt = (id: PlateId, [x, y]: [number, number]): [number, number] => {
  const p = PLATES[id];
  const k = p.width / p.w;
  return [p.left + x * k, p.top + y * k];
};

const camTransform = (c: Cam, depth = 1) => {
  // depth < 1 moves/zooms less (far), > 1 more (near)
  const z = 1 + (c.z - 1) * depth;
  const x = W / 2 + (c.x - W / 2) * depth;
  const y = H / 2 + (c.y - H / 2) * depth;
  return `translate(${W / 2}px, ${H / 2}px) scale(${z}) translate(${-x}px, ${-y}px)`;
};

/** One character plate with breathing, sway and blinking. */
export const Plate: React.FC<{
  id: PlateId;
  t: number;
  blink?: number;
  sway?: number; // degrees
  breathe?: number; // amplitude multiplier
  filter?: string;
  opacity?: number;
  kick?: number; // throb scale kick
}> = ({ id, t, blink = 0, sway = 0, breathe = 1, filter, opacity = 1, kick = 0 }) => {
  const p = PLATES[id];
  const h = (p.h / p.w) * p.width;
  const b = Math.sin(t * 1.55) * breathe;
  const closedOn = p.closed ? clamp01((blink - 0.25) / 0.4) : 0;
  const style: React.CSSProperties = { position: "absolute", left: p.left, top: p.top, width: p.width, height: h };
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        opacity,
        filter,
        transformOrigin: `${p.hip[0]}px ${p.hip[1]}px`,
        transform: `rotate(${sway}deg) scale(${1 + 0.004 * b + 0.012 * kick}, ${1 + 0.007 * b + 0.012 * kick})`,
      }}
    >
      <Img src={staticFile(`episodes/ep02/cast/${id}.webp`)} style={style} />
      {p.closed ? <Img src={staticFile(`episodes/ep02/cast/${p.closed}.webp`)} style={{ ...style, opacity: closedOn }} /> : null}
    </div>
  );
};

/** The bedroom behind every bed shot: drawn soft (out of focus), lit by moon → dawn → morning. */
export const BedroomBackdrop: React.FC<{ dawn: number; clock?: string; clockV?: number; blur?: number; cold?: number }> = ({ dawn, clock, clockV = 1, blur = 7, cold = 0 }) => {
  const d = dawn;
  const wall = d < 0.5 ? mixC("#121a33", "#5a4a63", d * 2) : mixC("#5a4a63", "#d9c3a5", (d - 0.5) * 2);
  const wallLo = d < 0.5 ? mixC("#070b18", "#2a2236", d * 2) : mixC("#2a2236", "#a88d70", (d - 0.5) * 2);
  const win = d < 0.5 ? mixC("#5f86c9", "#ffb27a", d * 2) : mixC("#ffb27a", "#fff3dc", (d - 0.5) * 2);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: `blur(${blur}px)` }}>
      <defs>
        <linearGradient id="bbWall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={wall} />
          <stop offset="1" stopColor={wallLo} />
        </linearGradient>
        <radialGradient id="bbSpill" cx="0.78" cy="0.22" r="0.75">
          <stop offset="0" stopColor={win} stopOpacity={0.55 + 0.2 * d} />
          <stop offset="1" stopColor={win} stopOpacity={0} />
        </radialGradient>
        <radialGradient id="bbClock">
          <stop offset="0" stopColor="#ffb54a" stopOpacity={0.7} />
          <stop offset="1" stopColor="#ffb54a" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect x={-200} y={-200} width={W + 400} height={H + 400} fill="url(#bbWall)" />
      {/* window, upper right, with curtains */}
      <rect x={610} y={120} width={400} height={640} rx={14} fill={win} opacity={0.9} />
      <rect x={803} y={120} width={14} height={640} fill={wallLo} opacity={0.7} />
      <rect x={610} y={430} width={400} height={12} fill={wallLo} opacity={0.7} />
      <path d="M 560 90 C 600 300, 585 600, 620 820 L 520 820 C 540 560, 520 280, 500 90 Z" fill={mixC("#1d2440", "#c7a27e", d)} />
      <path d="M 1000 90 C 980 300, 1000 600, 990 820 L 1100 820 L 1100 90 Z" fill={mixC("#1d2440", "#c7a27e", d)} />
      <rect x={-200} y={-200} width={W + 400} height={H + 400} fill="url(#bbSpill)" />
      {/* framed picture, left wall */}
      <rect x={90} y={300} width={250} height={190} rx={8} fill={mixC("#0e1428", "#b59a80", d)} />
      <rect x={110} y={320} width={210} height={150} rx={4} fill={mixC("#1a2442", "#e7d6bf", d)} />
      {/* nightstand + clock */}
      <rect x={-40} y={1180} width={330} height={360} rx={18} fill={mixC("#0b1020", "#8a6a4c", d)} />
      <rect x={-20} y={1170} width={310} height={26} rx={10} fill={mixC("#141b33", "#a5825f", d)} />
      {clock ? (
        <g opacity={clockV}>
          <circle cx={150} cy={1120} r={150} fill="url(#bbClock)" opacity={1 - 0.75 * d} />
          <rect x={60} y={1080} width={180} height={90} rx={16} fill="#0c0f16" />
          <text x={150} y={1143} textAnchor="middle" fontFamily="Inter" fontWeight={700} fontSize={52} fill="#ffb54a">
            {clock}
          </text>
        </g>
      ) : null}
      {/* cold wash at the twist */}
      <rect x={-200} y={-200} width={W + 400} height={H + 400} fill="#0b1a33" opacity={0.5 * cold} />
    </svg>
  );
};

/** Light dust drifting in the sunbeam: a near (fast) parallax layer. */
export const Dust: React.FC<{ t: number; v: number }> = ({ t, v }) => {
  if (v <= 0.001) return null;
  const r = rng(77);
  const motes = Array.from({ length: 26 }, () => ({ x: r() * W, y: r() * H * 0.7, s: 2 + r() * 5, k: 0.3 + r() * 0.7, ph: r() * 6 }));
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: v, mixBlendMode: "screen" }}>
      {motes.map((m, i) => (
        <circle key={i} cx={(m.x + 18 * Math.sin(t * 0.4 * m.k + m.ph) - t * 9 * m.k + W) % W} cy={m.y + 26 * Math.sin(t * 0.3 * m.k + m.ph) + t * 6 * m.k} r={m.s} fill="#fff1d6" opacity={0.25 + 0.35 * m.k} style={{ filter: `blur(${m.s > 5 ? 2 : 0.6}px)` }} />
      ))}
    </svg>
  );
};

/**
 * The bed scene (night pain → sudden relief → sunrise → «الحمد لله» close-up → the cold twist).
 * `cam` is in frame coordinates (z = 1 is the rest framing of the plates).
 */
export type BedShot = {
  t: number;
  cam: Cam;
  plates: { id: PlateId; v: number; blink?: number; sway?: number; kick?: number; breathe?: number }[];
  dawn: number; // 0 night → 1 morning
  cold: number; // 0 → 1 at the twist
  clock?: string;
  clockV?: number;
  backBlur?: number;
  dust?: number;
};

export const BedScene: React.FC<{ s: BedShot }> = ({ s }) => {
  const n = 1 - s.dawn;
  // night: dim, cooler, moon rim from the window; morning: warm and open
  const grade = `brightness(${0.62 + 0.38 * s.dawn - 0.12 * s.cold}) saturate(${0.72 + 0.28 * s.dawn - 0.35 * s.cold}) contrast(${1.04 + 0.04 * n})`;
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#04070d" }}>
      <AbsoluteFill style={{ transform: camTransform(s.cam, 0.45), transformOrigin: "0 0" }}>
        <BedroomBackdrop dawn={s.dawn} clock={s.clock} clockV={s.clockV} blur={s.backBlur ?? 7} cold={s.cold} />
      </AbsoluteFill>
      <AbsoluteFill style={{ transform: camTransform(s.cam, 1), transformOrigin: "0 0" }}>
        {s.plates.map((p) =>
          p.v > 0.001 ? <Plate key={p.id} id={p.id} t={s.t} blink={p.blink} sway={p.sway} kick={p.kick} breathe={p.breathe} opacity={p.v} filter={grade} /> : null,
        )}
      </AbsoluteFill>
      {/* moonlight / sunlight from the window (upper right) */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 85% 18%, rgba(130,165,255,${0.32 * n}) 0%, rgba(130,165,255,0) 55%)`, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 85% 15%, rgba(255,214,160,${0.42 * s.dawn * (1 - s.cold)}) 0%, rgba(255,190,130,0) 60%)`, mixBlendMode: "screen" }} />
      {/* night colour: blue multiply */}
      <AbsoluteFill style={{ backgroundColor: "#2a3d78", opacity: 0.5 * n, mixBlendMode: "multiply" }} />
      {/* the twist: cold wash */}
      <AbsoluteFill style={{ backgroundColor: "#0b1a33", opacity: 0.45 * s.cold, mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ backgroundColor: "#5a7fb0", opacity: 0.16 * s.cold, mixBlendMode: "color" }} />
      <AbsoluteFill style={{ transform: camTransform(s.cam, 1.4), transformOrigin: "0 0" }}>
        <Dust t={s.t} v={(s.dust ?? 0) * (1 - s.cold)} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Phone scene: concerned look at the phone, warm morning. */
export const PhoneScene: React.FC<{ t: number; cam: Cam }> = ({ t, cam }) => (
  <BedScene s={{ t, cam, plates: [{ id: "bed_phone", v: 1, sway: 0.5 * Math.sin(t * 0.9) }], dawn: 1, cold: 0, backBlur: 9, dust: 0.6 }} />
);

/** Lesson scene: Dr. Sidi presents the message (bottom left), with a soft key light behind him. */
export const PresenterPlate: React.FC<{ t: number; v: number }> = ({ t, v }) =>
  v > 0.001 ? (
    <AbsoluteFill style={{ opacity: v, transform: `translateY(${(1 - v) * 60}px)` }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 18% 78%, rgba(120,160,255,0.22) 0%, rgba(120,160,255,0) 45%)" }} />
      <Plate id="gesture" t={t} sway={0.6 * Math.sin(t * 0.8)} />
    </AbsoluteFill>
  ) : null;

/** «الحمد لله… راحت» inset during the tooth sequence. */
export const ReliefInset: React.FC<{ t: number }> = ({ t }) => (
  <div style={{ position: "absolute", inset: 0, background: "linear-gradient(#e7d2b8, #b79a7c)" }}>
    <Img
      src={staticFile("episodes/ep02/cast/close_relief.webp")}
      style={{ position: "absolute", left: -40, top: 10, width: 440, transform: `scale(${1.04 + 0.02 * Math.sin(t)})`, transformOrigin: "50% 40%" }}
    />
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 20% 10%, rgba(255,220,170,0.35), transparent 60%)" }} />
  </div>
);

/* tiny local colour mix (hex) */
function mixC(a: string, b: string, t: number) {
  const k = clamp01(t);
  const A = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const B = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `#${A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, "0")).join("")}`;
}
