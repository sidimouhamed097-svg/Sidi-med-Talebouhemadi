import React from "react";
import { Easing, interpolate } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../fonts";
import { Pt } from "./geometry";
import { Cam, ramp, window01 } from "./timeline";
import { Word } from "./transcript";

export const W = 1080;
export const H = 1920;
/** Where the tooth SVG (1000 × 1500) sits in the frame before the camera. */
export const WORLD_L = 40;
export const WORLD_T = 190;
/** Screen point the camera focus is held at. */
export const ANCHOR: Pt = [540, 900];

export const ACCENT = {
  red: "#ff4d5e",
  teal: "#3fe0c5",
  gold: "#ffc94d",
  green: "#5be38a",
  amber: "#ffad33",
  violet: "#c86bff",
  ice: "#8fd8ff",
} as const;

/** SVG-space point → screen point under the current camera (2D part). */
export const project = (p: Pt, c: Cam): Pt => {
  const x = (WORLD_L + p[0] - (WORLD_L + c.fx)) * c.z;
  const y = (WORLD_T + p[1] - (WORLD_T + c.fy)) * c.z;
  const r = (c.rot * Math.PI) / 180;
  return [ANCHOR[0] + x * Math.cos(r) - y * Math.sin(r), ANCHOR[1] + x * Math.sin(r) + y * Math.cos(r)];
};

export const worldTransform = (c: Cam) =>
  `translate(${ANCHOR[0]}px, ${ANCHOR[1]}px) rotate(${c.rot}deg) scale(${c.z}) translate(${-(WORLD_L + c.fx)}px, ${-(WORLD_T + c.fy)}px)`;

/* ------------------------------- brand ------------------------------- */

export const Brand: React.FC<{ t: number; hide: number }> = ({ t, hide }) => {
  const a = 1 - hide;
  return (
    <div style={{ position: "absolute", left: 64, top: 78, opacity: a }}>
      <div
        style={{
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 50,
          color: "#ffffff",
          letterSpacing: 1.5,
          textShadow: "0 4px 24px rgba(0,0,0,0.55)",
          direction: "ltr",
        }}
      >
        Dt Sidi
      </div>
      <div style={{ height: 2, width: 128, marginTop: 6, background: "linear-gradient(90deg,#ffffff,rgba(255,255,255,0))" }} />
    </div>
  );
};

/* ------------------------------ headline ------------------------------ */

type HeadlineProps = { t: number; from: number; to: number; text: string; chip?: string; accent: string; size?: number };

export const Headline: React.FC<HeadlineProps> = ({ t, from, to, text, chip, accent, size = 76 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const out = ramp(t, to - 0.35, to, Easing.in(Easing.cubic));
  const words = text.split(" ");
  const chipIn = ramp(t, from + 0.25, from + 0.7, Easing.out(Easing.back(1.6)));
  return (
    <div style={{ position: "absolute", top: 190, left: 60, width: W - 120, textAlign: "center", opacity: 1 - out }}>
      <div style={{ direction: "rtl", fontFamily: arabicDisplay, fontWeight: 800, fontSize: size, lineHeight: 1.5, color: "#fff" }}>
        {words.map((w, i) => {
          const k = ramp(t, from + i * 0.08, from + 0.45 + i * 0.08, Easing.out(Easing.cubic));
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                margin: "0 10px",
                opacity: k,
                transform: `translateY(${(1 - k) * 46 + out * -24}px) scale(${0.92 + 0.08 * k})`,
                filter: `blur(${(1 - k) * 10}px)`,
                textShadow: `0 0 34px ${accent}66, 0 6px 26px rgba(0,0,0,0.6)`,
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
      {chip ? (
        <div
          style={{
            display: "inline-block",
            marginTop: 6,
            padding: "10px 26px",
            borderRadius: 40,
            border: `2px solid ${accent}`,
            background: `${accent}22`,
            color: "#fff",
            fontFamily: sans,
            fontWeight: 500,
            fontSize: 28,
            letterSpacing: 1,
            opacity: chipIn,
            transform: `scale(${0.7 + 0.3 * chipIn})`,
            boxShadow: `0 0 30px ${accent}55`,
          }}
        >
          {chip}
        </div>
      ) : null}
    </div>
  );
};

/* ---------------------------- anatomical label ---------------------------- */

type LabelProps = {
  t: number;
  cam: Cam;
  from: number;
  to: number;
  at: Pt; // SVG-space anchor
  dx: number; // label offset from the anchor on screen
  dy: number;
  ar: string;
  en: string;
  color: string;
  strike?: boolean;
};

export const Label: React.FC<LabelProps> = ({ t, cam, from, to, at, dx: dx0, dy: dy0, ar, en, color, strike }) => {
  let dx = dx0;
  let dy = dy0;
  if (t < from || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.45, 0.3);
  const draw = ramp(t, from, from + 0.4);
  const pop = ramp(t, from + 0.25, from + 0.6, Easing.out(Easing.back(1.8)));
  const [ax, ay] = project(at, cam);
  // keep every label box inside the safe area of a vertical reel
  const lx = Math.min(W - 300, Math.max(300, ax + dx));
  const ly = Math.min(1360, Math.max(560, ay + dy));
  dx = lx - ax;
  dy = ly - ay;
  const right = dx > 0;
  const len = Math.hypot(dx, dy);
  const pulse = 1 + 0.25 * Math.sin(t * 8);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: v }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line
          x1={ax}
          y1={ay}
          x2={lx}
          y2={ly}
          stroke={color}
          strokeWidth={3}
          strokeDasharray={`${len * draw} ${len}`}
          strokeLinecap="round"
        />
        <circle cx={ax} cy={ay} r={9 * pulse} fill="none" stroke={color} strokeWidth={3} opacity={0.6} />
        <circle cx={ax} cy={ay} r={6} fill={color} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: right ? lx : undefined,
          right: right ? undefined : W - lx,
          top: ly - 42,
          transform: `scale(${pop})`,
          transformOrigin: right ? "left center" : "right center",
          padding: "12px 22px 12px",
          borderRadius: 18,
          background: "rgba(8,14,24,0.72)",
          border: `2px solid ${color}`,
          boxShadow: `0 10px 30px rgba(0,0,0,0.45), 0 0 24px ${color}44`,
          textAlign: "center",
          whiteSpace: "nowrap",
        }}
      >
        <div
          style={{
            direction: "rtl",
            fontFamily: arabic,
            fontWeight: 700,
            fontSize: 34,
            color: "#fff",
            lineHeight: 1.35,
            textDecoration: strike ? "line-through" : undefined,
            textDecorationColor: color,
            textDecorationThickness: 4,
          }}
        >
          {ar}
        </div>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 21, color, letterSpacing: 1, marginTop: 2 }}>{en}</div>
      </div>
    </div>
  );
};

/* ------------------------------ subtitles ------------------------------ */

export const Subtitles: React.FC<{ t: number; lines: Word[][]; hide: number }> = ({ t, lines: LINES, hide }) => {
  const idx = LINES.findIndex((line, i) => {
    const a = line[0].start - 0.12;
    const next = LINES[i + 1];
    const b = next ? Math.min(next[0].start - 0.12, line[line.length - 1].end + 0.9) : line[line.length - 1].end + 0.5;
    return t >= a && t < b;
  });
  if (idx < 0) return null;
  const line = LINES[idx];
  const a = line[0].start - 0.12;
  const enter = ramp(t, a, a + 0.22, Easing.out(Easing.cubic));
  return (
    <div style={{ position: "absolute", top: 1500, left: 0, width: W, display: "flex", justifyContent: "center", opacity: enter * (1 - hide) }}>
      <div
        style={{
          direction: "rtl",
          maxWidth: 940,
          padding: "16px 34px 20px",
          borderRadius: 30,
          background: "rgba(6,10,18,0.62)",
          border: "1.5px solid rgba(255,255,255,0.14)",
          boxShadow: "0 18px 50px rgba(0,0,0,0.5)",
          transform: `translateY(${(1 - enter) * 26}px)`,
          textAlign: "center",
          fontFamily: arabic,
          fontWeight: 700,
          fontSize: 50,
          lineHeight: 1.55,
        }}
      >
        {line.map((w, i) => {
          const spoken = t >= w.start - 0.03;
          const k = ramp(t, w.start - 0.05, w.start + 0.12);
          const color = w.hl ? ACCENT.gold : "#ffffff";
          return (
            <React.Fragment key={i}>
              <span
                style={{
                  display: "inline-block",
                  color: spoken ? color : "rgba(255,255,255,0.42)",
                  transform: `translateY(${interpolate(k, [0, 0.5, 1], [0, -6, 0])}px) scale(${1 + 0.06 * Math.sin(k * Math.PI)})`,
                  textShadow: spoken && w.hl ? `0 0 22px ${ACCENT.gold}88` : "none",
                  borderBottom: w.hl ? `4px solid ${spoken ? ACCENT.gold : "transparent"}` : "4px solid transparent",
                  paddingBottom: 2,
                }}
              >
                {w.w}
              </span>
              {i < line.length - 1 ? " " : null}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};
