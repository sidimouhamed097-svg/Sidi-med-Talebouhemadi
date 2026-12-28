import React from "react";
import { Easing } from "remotion";
import { arabic } from "../fonts";
import { ramp, window01 } from "../episodes/ep01/timeline";

/**
 * Dt Sidi Studio · cinematic 3D HUD (permanent standard since Ep05).
 * Typography that sits over Blender/Cycles plates: a kicker line, a kinetic two-line title,
 * leader-line pins anchored to projected anatomy (see cinema3d.ts `project`), and a bottom note.
 * Every component takes the narration time `t` (s) and a [from, to] window.
 */
/** the cinematic palette: navy stage, ivory type, gold = the hero structure, teal = development */
export const C = {
  navy: "#060d1b",
  navy2: "#0c1a31",
  ivory: "#f3ecdf",
  ivoryDim: "rgba(243,236,223,0.66)",
  gold: "#d9b36c",
  goldSoft: "#e2c27f",
  teal: "#5fc9bc",
  amber: "#e0a458",
  blue: "#6fa8ff",
};
export const out = Easing.bezier(0.22, 1, 0.36, 1);
export const AR = (n: number) => String(n).replace(/\d/g, (d) => "٠١٢٣٤٥٦٧٨٩"[Number(d)]);

/* ------------------------------------------------ typography */
export const Kicker: React.FC<{ t: number; from: number; to: number; text: string; top?: number }> = ({ t, from, to, text, top = 168 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.35, 0.35);
  return (
    <div dir="rtl" style={{ position: "absolute", top, right: 72, display: "flex", alignItems: "center", gap: 14, opacity: v }}>
      <div style={{ width: 46 * ramp(t, from, from + 0.6, out), height: 1.5, background: C.gold }} />
      <div style={{ fontFamily: arabic, fontWeight: 500, fontSize: 25, color: C.goldSoft }}>{text}</div>
    </div>
  );
};
export const Title: React.FC<{ t: number; from: number; to: number; lines: React.ReactNode[]; top?: number; size?: number }> = ({ t, from, to, lines, top = 214, size = 66 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.35, 0.35);
  return (
    <div dir="rtl" style={{ position: "absolute", top, right: 72, left: 72, opacity: v }}>
      {lines.map((l, i) => {
        const k = ramp(t, from + 0.12 * i, from + 0.12 * i + 0.55, out);
        return (
          <div key={i} style={{ fontFamily: arabic, fontWeight: 700, fontSize: size, lineHeight: 1.32, color: C.ivory, opacity: k, transform: `translateY(${(1 - k) * 22}px)`, textShadow: "0 4px 30px rgba(0,0,0,0.55)" }}>
            {l}
          </div>
        );
      })}
    </div>
  );
};
/** a pin anchored on the anatomy: dot, stem, glass label */
export const Pin: React.FC<{ t: number; from: number; to: number; at: [number, number]; text: React.ReactNode; color?: string; up?: number; size?: number; dashed?: boolean; strike?: number }> = ({
  t,
  from,
  to,
  at,
  text,
  color = C.gold,
  up = 120,
  size = 30,
  dashed,
  strike = 0,
}) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.25, 0.3);
  const k = ramp(t, from, from + 0.45, out);
  const [x, y] = at;
  const tipY = y - up * k;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: v, pointerEvents: "none" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <circle cx={x} cy={y} r={9 + 5 * (1 - k)} fill="none" stroke={color} strokeWidth={2} opacity={0.7 * k} />
        <circle cx={x} cy={y} r={4.5} fill={color} />
        <line x1={x} y1={y - 9} x2={x} y2={tipY} stroke={color} strokeWidth={1.8} strokeDasharray={dashed ? "5 6" : undefined} />
      </svg>
      <div style={{ position: "absolute", left: Math.min(Math.max(x - 300, 40), 1080 - 640), top: tipY - size * 1.9, width: 600, display: "flex", justifyContent: "center" }}>
        <div
          dir="rtl"
          style={{
            position: "relative",
            fontFamily: arabic,
            fontWeight: 700,
            fontSize: size,
            color: dashed ? C.ivoryDim : C.ivory,
            padding: "6px 20px 10px",
            borderRadius: 16,
            background: "rgba(6,12,24,0.62)",
            border: `1.5px ${dashed ? "dashed" : "solid"} ${color}`,
            boxShadow: "0 10px 30px rgba(0,0,0,0.45)",
            whiteSpace: "nowrap",
            transform: `scale(${0.9 + 0.1 * k})`,
          }}
        >
          {text}
          {strike > 0 ? <div style={{ position: "absolute", right: 14, top: "52%", height: 3, width: `calc(${strike * 100}% - 28px)`, background: C.amber, borderRadius: 2 }} /> : null}
        </div>
      </div>
    </div>
  );
};
export const Note: React.FC<{ t: number; from: number; to: number; text: React.ReactNode; y: number; color?: string; size?: number }> = ({ t, from, to, text, y, color = C.gold, size = 28 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  const k = ramp(t, from, from + 0.4, out);
  return (
    <div style={{ position: "absolute", top: y, width: 1080, display: "flex", justifyContent: "center", opacity: v, transform: `translateY(${(1 - k) * 14}px)` }}>
      <div dir="rtl" style={{ maxWidth: 940, textAlign: "center", fontFamily: arabic, fontWeight: 500, fontSize: size, lineHeight: 1.45, color: C.ivory, padding: "8px 26px 12px", borderRadius: 18, background: "rgba(6,12,24,0.6)", borderRight: `3px solid ${color}` }}>
        {text}
      </div>
    </div>
  );
};
