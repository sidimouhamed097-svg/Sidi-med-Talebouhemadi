import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { arabic, sans, serif } from "../../fonts";
import { DtSidiHead } from "./DtSidiHead";
import { DtSidiTorso } from "./DtSidiBody";
import { blinkAt, clamp01 } from "./palette";
import { OUTFITS } from "./types";
import type { Expr, Outfit, Pose } from "./types";

export const CHARACTER_SHEET_FRAMES = 8 * 30;

const ease = (x: number) => x * x * (3 - 2 * x);
/** Cross-fade between expression keys every 1.3 s. */
const HERO: { at: number; e: Expr; p: Pose }[] = [
  { at: 0, e: {}, p: {} },
  { at: 1.3, e: { smile: 1 }, p: { tilt: -4, yaw: -0.2 } },
  { at: 2.6, e: { pain: 1, squeeze: 0.9 }, p: { tilt: 6, yaw: 0.25, nod: 0.4 } },
  { at: 3.9, e: { surprise: 1, mouthOpen: 0.35 }, p: { nod: -0.5 } },
  { at: 5.2, e: { concern: 0.9, gazeX: -0.4, gazeY: 0.3 }, p: { yaw: -0.35, tilt: -2 } },
  { at: 6.5, e: { smile: 0.6, mouthOpen: 0.25 }, p: { yaw: 0.2 } },
];
const lerpObj = <T extends Record<string, number | undefined>>(a: T, b: T, k: number): T => {
  const out: Record<string, number> = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const da = key === "open" ? 0.85 : 0;
    out[key] = (a[key] ?? da) + ((b[key] ?? da) - (a[key] ?? da)) * k;
  }
  return out as T;
};

const Bust: React.FC<{ e: Expr; p: Pose; outfit: Outfit; id: string; night?: number; scale: number }> = ({ e, p, outfit, id, night = 0, scale }) => (
  <g transform={`scale(${scale})`}>
    <g transform="translate(0 300)">
      <DtSidiTorso outfit={outfit} night={night} id={`${id}T`} />
    </g>
    <DtSidiHead expr={e} pose={p} light={{ night }} id={id} collar={outfit.collar === "turtleneck" || outfit.inner ? outfit.inner : undefined} />
  </g>
);

/** Preview / model sheet: hero bust acting through expressions, plus turnaround and outfits. */
export const DtSidiCharacterSheet: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  let i = 0;
  while (i < HERO.length - 1 && t >= HERO[i + 1].at) i++;
  const nxt = HERO[Math.min(i + 1, HERO.length - 1)];
  const k = i === HERO.length - 1 ? 0 : ease(clamp01((t - nxt.at + 0.45) / 0.45));
  const e = lerpObj(HERO[i].e as Record<string, number>, nxt.e as Record<string, number>, k);
  const p = lerpObj(HERO[i].p as Record<string, number>, nxt.p as Record<string, number>, k);
  const idle = { tilt: (p.tilt ?? 0) + Math.sin(t * 1.3) * 1.2, yaw: (p.yaw ?? 0) + Math.sin(t * 0.7) * 0.05, nod: (p.nod ?? 0) + Math.sin(t * 1.9) * 0.08 };
  const cells: { label: string; en: string; e: Expr; p: Pose; o: Outfit; night?: number }[] = [
    { label: "ألم", en: "Pain", e: { pain: 1, squeeze: 0.9 }, p: { tilt: 5 }, o: OUTFITS.sleep, night: 1 },
    { label: "ارتياح", en: "Relief", e: { smile: 1, open: 0.35 }, p: { tilt: -4 }, o: OUTFITS.home },
    { label: "مفاجأة", en: "Surprise", e: { surprise: 1, mouthOpen: 0.3 }, p: {}, o: OUTFITS.home },
    { label: "يسار", en: "Turn L", e: { smile: 0.3 }, p: { yaw: -0.8 }, o: OUTFITS.clinic },
    { label: "أمام", en: "Front", e: { smile: 0.3 }, p: {}, o: OUTFITS.clinic },
    { label: "يمين", en: "Turn R", e: { smile: 0.3 }, p: { yaw: 0.8 }, o: OUTFITS.clinic },
  ];
  return (
    <AbsoluteFill style={{ background: "radial-gradient(120% 80% at 50% 20%, #1b2a4a 0%, #0a1020 60%, #05080f 100%)" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <g transform="translate(540 560)">
          <Bust e={{ ...e, blink: blinkAt(t, 3) }} p={idle} outfit={OUTFITS.clinic} id="hero" scale={1.45} />
        </g>
        {cells.map((c, j) => {
          const cx = 180 + (j % 3) * 360;
          const cy = 1240 + Math.floor(j / 3) * 400;
          return (
            <g key={j}>
              <clipPath id={`cell${j}`}>
                <rect x={cx - 165} y={cy - 190} width={330} height={360} rx={26} />
              </clipPath>
              <rect x={cx - 165} y={cy - 190} width={330} height={360} rx={26} fill={c.night ? "#0b1430" : "#16223b"} stroke="#ffffff" strokeOpacity={0.12} strokeWidth={2} />
              <g clipPath={`url(#cell${j})`}>
                <g transform={`translate(${cx} ${cy - 10})`}>
                  <Bust e={{ ...c.e, blink: blinkAt(t + j * 0.7, 10 + j) }} p={c.p} outfit={c.o} id={`c${j}`} night={c.night} scale={0.72} />
                </g>
              </g>
              <text x={cx} y={cy + 150} textAnchor="middle" fontFamily={arabic} fontWeight={700} fontSize={30} fill="#fff">
                {c.label} <tspan fontFamily={sans} fontSize={20} fill="#9fb3d6">{c.en}</tspan>
              </text>
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", fontFamily: serif, fontSize: 46, color: "#e8c77a", letterSpacing: 2 }}>
        Dt Sidi
        <div style={{ fontFamily: arabic, fontSize: 30, color: "#cfd8ea", marginTop: 6 }}>الشخصية المتحركة · Character sheet</div>
      </div>
    </AbsoluteFill>
  );
};
