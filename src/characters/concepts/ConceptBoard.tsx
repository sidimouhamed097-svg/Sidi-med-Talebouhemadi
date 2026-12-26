import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { arabic, sans, serif } from "../../fonts";
import { blinkAt } from "../dtsidi/palette";
import { CONCEPTS, ConceptBust, ConceptHead, ConceptStyle } from "./ConceptHead";

export const CONCEPT_BOARD_FRAMES = 120;

const META: Record<ConceptStyle["key"], { ar: string; en: string; note: string; bg: [string, string]; glow: string }> = {
  A: { ar: "أ · رسوم سينمائية دافئة", en: "A · Feature animation", note: "ملامح ودودة · عيون أكبر قليلاً · إضاءة دافئة", bg: ["#3b2a22", "#17121a"], glow: "#ffb27a" },
  B: { ar: "ب · سينمائي شبه واقعي", en: "B · Cinematic semi-stylised", note: "أقرب نِسَب لوجهك · إضاءة سينمائية هادئة", bg: ["#1d3340", "#0b1218"], glow: "#7fc4ff" },
  C: { ar: "ج · طين ناعم فاخر", en: "C · Soft clay", note: "أشكال مبسّطة ناعمة · ألوان فاتحة · بلا تفاصيل حادة", bg: ["#c9d9e6", "#8ea6bd"], glow: "#ffffff" },
};

/** One concept rendered as a portrait card: hero bust (warm smile) + ache and relief insets. */
export const ConceptCard: React.FC<{ s: ConceptStyle; w: number; h: number; t: number; insets?: boolean }> = ({ s, w, h, t, insets = true }) => {
  const m = META[s.key];
  const light = s.key === "C";
  const id = `cc${s.key}${w}`;
  const breathe = Math.sin(t * 1.7);
  const heroH = insets ? h * 0.7 : h;
  const sc = (heroH / 760) * 1.05;
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <radialGradient id={`${id}bg`} cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor={m.bg[0]} />
          <stop offset="1" stopColor={m.bg[1]} />
        </radialGradient>
        <radialGradient id={`${id}gl`}>
          <stop offset="0" stopColor={m.glow} stopOpacity={light ? 0.6 : 0.28} />
          <stop offset="1" stopColor={m.glow} stopOpacity={0} />
        </radialGradient>
        <clipPath id={`${id}clip`}>
          <rect x={0} y={0} width={w} height={heroH} rx={28} />
        </clipPath>
      </defs>
      <rect width={w} height={h} rx={28} fill={`url(#${id}bg)`} />
      <g clipPath={`url(#${id}clip)`}>
        <ellipse cx={w * 0.38} cy={heroH * 0.36} rx={w * 0.55} ry={heroH * 0.45} fill={`url(#${id}gl)`} />
        <g transform={`translate(${w / 2} ${heroH * 0.47}) scale(${sc})`}>
          <ConceptBust s={s} id={`${id}b`} breathe={breathe} />
          <g transform={`translate(0 ${-2 * breathe})`}>
            <ConceptHead s={s} id={`${id}h`} expr={{ smile: 0.6, blink: blinkAt(t, s.key.charCodeAt(0)), gazeX: 0.05 }} tilt={-2 + 0.8 * Math.sin(t * 0.9)} />
          </g>
        </g>
      </g>
      {insets &&
        [
          { label: "ألم", expr: { pain: 0.8, blink: 0 }, tilt: 5 },
          { label: "ارتياح", expr: { smile: 0.85, blink: 0.8 }, tilt: -5 },
        ].map((c, k) => {
          const iw = (w - 36) / 2;
          const ih = h - heroH - 24;
          const x = 12 + k * (iw + 12);
          const y = heroH + 12;
          return (
            <g key={k}>
              <clipPath id={`${id}in${k}`}>
                <rect x={x} y={y} width={iw} height={ih} rx={18} />
              </clipPath>
              <rect x={x} y={y} width={iw} height={ih} rx={18} fill="#000" opacity={light ? 0.08 : 0.25} />
              <g clipPath={`url(#${id}in${k})`}>
                <g transform={`translate(${x + iw / 2} ${y + ih * 0.62}) scale(${ih / 470})`}>
                  <ConceptHead s={s} id={`${id}i${k}`} expr={c.expr} tilt={c.tilt} />
                </g>
              </g>
              <text x={x + iw - 14} y={y + 34} textAnchor="end" fontFamily={arabic} fontWeight={700} fontSize={24} fill={light ? "#1b2a3d" : "#fff"}>
                {c.label}
              </text>
            </g>
          );
        })}
      <text x={w - 22} y={44} textAnchor="end" fontFamily={arabic} fontWeight={700} fontSize={28} fill={light ? "#14233a" : "#fff"}>
        {m.ar}
      </text>
      <text x={22} y={42} fontFamily={sans} fontSize={17} fill={light ? "#2d4766" : "#b9c8dc"}>
        {m.en}
      </text>
      <text x={w - 22} y={76} textAnchor="end" fontFamily={arabic} fontSize={18} fill={light ? "#14233a" : "#e6ecf5"} opacity={0.8}>
        {m.note}
      </text>
    </svg>
  );
};

/** Side-by-side comparison of the three concepts (landscape board). */
export const ConceptBoard: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cw = 610;
  const ch = 960;
  return (
    <AbsoluteFill style={{ background: "#0b0f17" }}>
      <div style={{ position: "absolute", top: 18, width: "100%", textAlign: "center", fontFamily: serif, fontSize: 30, color: "#e8c77a", letterSpacing: 2 }}>
        Dt Sidi · Character concepts
        <span style={{ fontFamily: arabic, fontSize: 24, color: "#cfd8ea", marginInlineStart: 18 }}>ثلاثة اتجاهات فنية — اختر واحداً</span>
      </div>
      {CONCEPTS.map((s, k) => (
        <div key={s.key} style={{ position: "absolute", left: 30 + k * (cw + 20), top: 100, width: cw, height: ch }}>
          <ConceptCard s={s} w={cw} h={ch} t={t + k * 0.7} />
        </div>
      ))}
    </AbsoluteFill>
  );
};

/** One concept, full-portrait, for a close look at detail. */
export const ConceptHero: React.FC<{ which: ConceptStyle["key"] }> = ({ which }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const s = CONCEPTS.find((c) => c.key === which)!;
  return (
    <AbsoluteFill style={{ background: "#0b0f17" }}>
      <ConceptCard s={s} w={width} h={height} t={frame / fps} insets={false} />
    </AbsoluteFill>
  );
};
