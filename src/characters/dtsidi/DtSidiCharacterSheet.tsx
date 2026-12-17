import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { arabic, sans, serif } from "../../fonts";
import { DtSidiCharacter, EXPRESSIONS, POSES } from "./DtSidiCharacter";
import type { ArmPose } from "./DtSidiCharacter";
import { blinkAt, clamp01 } from "./palette";
import { OUTFITS } from "./types";
import type { Expr, Light, Outfit, Pose } from "./types";

export const CHARACTER_SHEET_FRAMES = 10 * 30;

const ease = (x: number) => x * x * (3 - 2 * x);
/** The hero performs a short beat: ache → wince → relief → surprise → concern → warm smile. */
const HERO: { at: number; e: Expr; p: Pose; arm: ArmPose; light: Light }[] = [
  { at: 0, e: EXPRESSIONS.ache, p: POSES.tiltPain, arm: "jaw", light: { night: 1 } },
  { at: 1.6, e: EXPRESSIONS.wince, p: { tilt: 7, yaw: 0.15, nod: 0.3 }, arm: "jaw", light: { night: 1 } },
  { at: 3.2, e: EXPRESSIONS.relief, p: POSES.tiltRelief, arm: "none", light: { night: 0 } },
  { at: 4.8, e: EXPRESSIONS.surprise, p: { nod: -0.3 }, arm: "none", light: { night: 0 } },
  { at: 6.2, e: EXPRESSIONS.focused, p: POSES.lookDown, arm: "phone", light: { night: 0, phone: 0.6 } },
  { at: 7.8, e: EXPRESSIONS.smile, p: { yaw: -0.25, tilt: -3 }, arm: "none", light: { night: 0 } },
];
const lerpObj = <T extends Record<string, number | undefined>>(a: T, b: T, k: number): T => {
  const out: Record<string, number> = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const da = key === "open" ? 0.8 : 0;
    out[key] = (a[key] ?? da) + ((b[key] ?? da) - (a[key] ?? da)) * k;
  }
  return out as T;
};

type Cell = { label: string; en: string; e: Expr; p: Pose; o: Outfit; light: Light; arm?: ArmPose; bg: string };
const CELLS: Cell[] = [
  { label: "ألم", en: "Ache", e: EXPRESSIONS.wince, p: POSES.tiltPain, o: OUTFITS.sleep, light: { night: 1 }, arm: "jaw", bg: "#0a1330" },
  { label: "ارتياح", en: "Relief", e: EXPRESSIONS.relief, p: POSES.tiltRelief, o: OUTFITS.home, light: { night: 0 }, bg: "#3a2a20" },
  { label: "قلق", en: "Concern", e: EXPRESSIONS.concern, p: {}, o: OUTFITS.home, light: { night: 0.2 }, bg: "#1f2a3d" },
  { label: "ثلاثة أرباع", en: "3/4 L", e: EXPRESSIONS.warm, p: POSES.threeQuarterL, o: OUTFITS.clinic, light: { night: 0 }, bg: "#16223b" },
  { label: "أمام", en: "Front", e: EXPRESSIONS.smile, p: {}, o: OUTFITS.clinic, light: { night: 0 }, bg: "#16223b" },
  { label: "ثلاثة أرباع", en: "3/4 R", e: EXPRESSIONS.warm, p: POSES.threeQuarterR, o: OUTFITS.clinic, light: { night: 0, key: "right" }, bg: "#16223b" },
  { label: "نوم", en: "Sleep", e: EXPRESSIONS.neutral, p: {}, o: OUTFITS.sleep, light: { night: 1 }, bg: "#0a1330" },
  { label: "بيت", en: "Home", e: EXPRESSIONS.warm, p: {}, o: OUTFITS.home, light: { night: 0 }, bg: "#3a2a20" },
  { label: "عيادة", en: "Clinic", e: EXPRESSIONS.talking, p: { yaw: 0.15 }, o: OUTFITS.clinic, light: { night: 0 }, arm: "explain", bg: "#16223b" },
];

/** Model sheet + preview of the DtSidiCharacter system. */
export const DtSidiCharacterSheet: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  let i = 0;
  while (i < HERO.length - 1 && t >= HERO[i + 1].at) i++;
  const cur = HERO[i];
  const nxt = HERO[Math.min(i + 1, HERO.length - 1)];
  const k = i === HERO.length - 1 ? 0 : ease(clamp01((t - nxt.at + 0.5) / 0.5));
  const throb = cur.arm === "jaw" ? 0.5 + 0.5 * Math.sin(t * 8.4) : 0;
  const e = lerpObj(cur.e as Record<string, number>, nxt.e as Record<string, number>, k);
  const p = lerpObj(cur.p as Record<string, number>, nxt.p as Record<string, number>, k);
  const night = cur.light.night + (nxt.light.night - cur.light.night) * k;
  const phone = (cur.light.phone ?? 0) + ((nxt.light.phone ?? 0) - (cur.light.phone ?? 0)) * k;
  const armAmt = cur.arm === nxt.arm ? 1 : 1 - k;
  const outfit = night > 0.5 ? OUTFITS.sleep : OUTFITS.home;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 70% at 50% 25%, ${night > 0.5 ? "#13244a" : "#4a3626"} 0%, #0a1020 65%, #05080f 100%)` }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <clipPath id="heroClip">
            <rect x={0} y={150} width={1080} height={860} />
          </clipPath>
        </defs>
        <g clipPath="url(#heroClip)">
          <g transform="translate(540 470) scale(1.15)">
            <DtSidiCharacter
              expr={{ ...e, squeeze: (e.squeeze ?? 0) * (0.75 + 0.25 * throb), blink: cur.arm === "jaw" ? 0 : blinkAt(t, 3) }}
              pose={p}
              light={{ night, phone }}
              outfit={outfit}
              t={t}
              arm={armAmt > 0.02 ? cur.arm : "none"}
              armAmt={armAmt}
              press={throb}
              id="hero"
            />
          </g>
        </g>
        {CELLS.map((c, j) => {
          const cx = 180 + (j % 3) * 360;
          const cy = 1180 + Math.floor(j / 3) * 250;
          return (
            <g key={j}>
              <clipPath id={`cell${j}`}>
                <rect x={cx - 170} y={cy - 115} width={340} height={235} rx={22} />
              </clipPath>
              <rect x={cx - 170} y={cy - 115} width={340} height={235} rx={22} fill={c.bg} stroke="#ffffff" strokeOpacity={0.12} strokeWidth={2} />
              <g clipPath={`url(#cell${j})`}>
                <g transform={`translate(${cx} ${cy - 10}) scale(0.62)`}>
                  <DtSidiCharacter expr={{ ...c.e, blink: c.arm === "jaw" ? 0 : blinkAt(t + j * 0.7, 10 + j) }} pose={c.p} light={c.light} outfit={c.o} t={t + j} arm={c.arm} id={`c${j}`} />
                </g>
              </g>
              <text x={cx + 155} y={cy + 105} fontFamily={arabic} fontWeight={700} fontSize={24} fill="#fff" textAnchor="end">
                {c.label}
              </text>
              <text x={cx - 155} y={cy + 105} fontFamily={sans} fontSize={18} fill="#9fb3d6" textAnchor="start">
                {c.en}
              </text>
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", top: 60, width: "100%", textAlign: "center", fontFamily: serif, fontSize: 46, color: "#e8c77a", letterSpacing: 2 }}>
        DtSidiCharacter
        <div style={{ fontFamily: arabic, fontSize: 28, color: "#cfd8ea", marginTop: 4 }}>الشخصية المتحركة · تعابير · زوايا · ملابس</div>
      </div>
    </AbsoluteFill>
  );
};
