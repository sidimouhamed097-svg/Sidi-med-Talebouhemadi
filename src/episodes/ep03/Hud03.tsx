import React from "react";
import { Easing } from "remotion";
import { arabic, arabicDisplay, ramp, sans, serif, window01 } from "../../studio";
import { C } from "./palette";

/**
 * Documentary HUD for Ep03: quiet, typographic, clinical. Ivory text, thin teal leader lines,
 * small Latin captions under the Arabic terms (as in an anatomy atlas).
 */

const out = Easing.bezier(0.22, 1, 0.36, 1);

/** Atlas-style callout: a dot on the anatomy, a hairline leader, Arabic term + Latin caption. */
export const Callout: React.FC<{
  t: number;
  from: number;
  to: number;
  at: [number, number];
  to2: [number, number];
  ar: string;
  en?: string;
  color?: string;
  align?: "left" | "right";
  size?: number;
}> = ({ t, from, to, at, to2, ar, en, color = C.teal, align, size = 40 }) => {
  if (t < from - 0.01 || t > to + 0.01) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  const draw = ramp(t, from, from + 0.45, out);
  const txt = ramp(t, from + 0.25, from + 0.7, out);
  const right = align ? align === "right" : to2[0] > at[0];
  const [ax, ay] = at;
  const [bx, by] = to2;
  const ex = ax + (bx - ax) * draw;
  const ey = ay + (by - ay) * draw;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: v }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <circle cx={ax} cy={ay} r={7 + 10 * (1 - draw)} fill="none" stroke={color} strokeWidth={2} opacity={draw} />
        <circle cx={ax} cy={ay} r={4} fill={color} />
        <line x1={ax} y1={ay} x2={ex} y2={ey} stroke={color} strokeWidth={2} opacity={0.85} />
        <line x1={bx} y1={by} x2={bx + (right ? 1 : -1) * 34 * txt} y2={by} stroke={color} strokeWidth={2} opacity={0.85} />
      </svg>
      <div
        style={{
          position: "absolute",
          top: by - size * 0.95,
          ...(right ? { left: bx + 46 } : { right: 1080 - bx + 46 }),
          textAlign: right ? "left" : "right",
          opacity: txt,
          transform: `translateX(${(right ? -1 : 1) * (1 - txt) * 14}px)`,
        }}
      >
        <div style={{ fontFamily: arabic, fontWeight: 600, fontSize: size, color: C.ivory, direction: "rtl", lineHeight: 1.25, textShadow: "0 2px 18px rgba(0,0,0,0.6)", whiteSpace: "nowrap" }}>{ar}</div>
        {en ? (
          <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 17, letterSpacing: 3.2, color, textTransform: "uppercase", marginTop: 4, whiteSpace: "nowrap" }}>{en}</div>
        ) : null}
      </div>
    </div>
  );
};

/** Scene heading: small teal kicker + Arabic title (top of frame). */
export const Heading: React.FC<{ t: number; from: number; to: number; kicker: string; title: string; size?: number; top?: number }> = ({ t, from, to, kicker, title, size = 58, top = 210 }) => {
  if (t < from - 0.01 || t > to + 0.01) return null;
  const v = window01(t, from, to, 0.4, 0.35);
  const k = ramp(t, from, from + 0.6, out);
  return (
    <div style={{ position: "absolute", top, width: 1080, textAlign: "center", opacity: v }}>
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 6, color: C.teal, textTransform: "uppercase", opacity: k }}>{kicker}</div>
      <div style={{ margin: "14px auto 0", width: 70 * k, height: 1.5, background: C.teal, opacity: 0.7 }} />
      <div
        style={{
          marginTop: 18,
          fontFamily: arabicDisplay,
          fontWeight: 700,
          fontSize: size,
          lineHeight: 1.35,
          color: C.ivory,
          direction: "rtl",
          transform: `translateY(${(1 - k) * 16}px)`,
          textShadow: "0 4px 30px rgba(0,0,0,0.55)",
          whiteSpace: "pre-line",
        }}
      >
        {title}
      </div>
    </div>
  );
};

/** Small pill (status / disclaimer). */
export const Pill: React.FC<{ t: number; from: number; to: number; text: string; x: number; y: number; color?: string; size?: number; dir?: "rtl" | "ltr" }> = ({
  t,
  from,
  to,
  text,
  x,
  y,
  color = C.teal,
  size = 26,
  dir = "rtl",
}) => {
  if (t < from - 0.01 || t > to + 0.01) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: y, display: "flex", justifyContent: x < 0 ? "center" : "flex-start", paddingLeft: x < 0 ? 0 : x, opacity: v }}>
      <div
        style={{
          fontFamily: dir === "rtl" ? arabic : sans,
          fontWeight: 500,
          fontSize: size,
          color,
          direction: dir,
          padding: "8px 22px 10px",
          borderRadius: 999,
          border: `1.5px solid ${color}`,
          background: "rgba(7,17,31,0.55)",
          letterSpacing: dir === "ltr" ? 2 : 0,
          transform: `scale(${0.94 + 0.06 * ramp(t, from, from + 0.35, out)})`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Brand mark: "Dt Sidi — Dental Education". */
export const Brand03: React.FC<{ hide: number }> = ({ hide }) => (
  <div style={{ position: "absolute", left: 64, top: 76, opacity: 1 - hide }}>
    <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 46, color: C.ivory, letterSpacing: 1.2, direction: "ltr" }}>Dt Sidi</div>
    <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 4 }}>
      <div style={{ width: 26, height: 1.5, background: C.teal }} />
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 4.5, color: C.teal }}>DENTAL EDUCATION</div>
    </div>
  </div>
);

/** Chapter index, top right: "01  البنية". */
export const Chapter: React.FC<{ t: number; chapters: [number, number, string, string][] }> = ({ t, chapters }) => {
  const c = chapters.find(([a, b]) => t >= a && t < b);
  if (!c) return null;
  const [a, b, n, ar] = c;
  const v = window01(t, a, b, 0.35, 0.3);
  return (
    <div style={{ position: "absolute", right: 64, top: 88, display: "flex", alignItems: "baseline", gap: 14, direction: "rtl", opacity: v * 0.9 }}>
      <div style={{ fontFamily: arabic, fontWeight: 500, fontSize: 28, color: C.ivoryDim }}>{ar}</div>
      <div style={{ fontFamily: sans, fontWeight: 300, fontSize: 30, color: C.teal, letterSpacing: 2 }}>{n}</div>
    </div>
  );
};
