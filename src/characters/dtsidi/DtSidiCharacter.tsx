import React from "react";
import type { Pt } from "../../episodes/ep01/geometry";
import { DtSidiHead } from "./DtSidiHead";
import { DtSidiHand, DtSidiSleeve, DtSidiTorso } from "./DtSidiBody";
import type { Expr, Light, Outfit, Pose } from "./types";
import { OUTFITS } from "./types";

/**
 * DtSidiCharacter: the reusable, personalised character system of Dt Sidi Studio.
 *
 * One component draws him (head and upper body) in character-local units:
 * - head centre at (0,0);
 * - neck base at (0,300);
 * - shoulders about ±300 wide.
 *
 * Episodes place it with a transform, or with `SHOTS` for standard framings, and drive it with:
 * - `expr`: an `EXPRESSIONS` preset, or blended values;
 * - `pose`: head yaw/tilt/nod;
 * - `arm`: a hand gesture;
 * - `outfit`: an `OUTFITS` preset;
 * - `light`: night/day key, phone glow;
 * - `t`: seconds, for idle life (breathing, micro head motion).
 *
 * Rendering is sculpted light (see `DtSidiHead`), so the same face holds across scenes, angles
 * and lighting.
 */

/** Restrained, believable expression presets (blend them; don't max them out). */
export const EXPRESSIONS = {
  neutral: {} as Expr,
  /** soft closed smile */
  warm: { smile: 0.45 } as Expr,
  /** open smile, braces showing */
  smile: { smile: 1 } as Expr,
  /** eyes softly closed, slow exhale: the pain is gone */
  relief: { smile: 0.55, open: 0.25 } as Expr,
  /** dull, constant ache: knit brows, narrowed eyes, pressed lips */
  ache: { pain: 0.65, squeeze: 0.35, open: 0.7 } as Expr,
  /** a throb: the wince peaks, then eases (animate squeeze with the pulse) */
  wince: { pain: 1, squeeze: 0.85, open: 0.6 } as Expr,
  surprise: { surprise: 0.8, mouthOpen: 0.25 } as Expr,
  concern: { concern: 0.85, open: 0.75 } as Expr,
  /** looking down at a phone, thinking */
  focused: { concern: 0.4, gazeY: 0.85, open: 0.72 } as Expr,
  /** mid-sentence (animate mouthOpen with speech) */
  talking: { smile: 0.2, mouthOpen: 0.35 } as Expr,
} satisfies Record<string, Expr>;

/** Head poses (combine with idle motion). */
export const POSES = {
  front: {} as Pose,
  threeQuarterL: { yaw: -0.65 } as Pose,
  threeQuarterR: { yaw: 0.65 } as Pose,
  lookDown: { nod: 0.55 } as Pose,
  lookUp: { nod: -0.45 } as Pose,
  tiltRelief: { tilt: -5, nod: -0.25 } as Pose,
  tiltPain: { tilt: 5, yaw: 0.12, nod: 0.25 } as Pose,
} satisfies Record<string, Pose>;

/**
 * Camera framings for a 1080×1920 frame: where to place the character (translate + scale), plus the
 * head pose that sells the angle. Low/high angles combine a nod with a slight vertical squash.
 */
export type Shot = { x: number; y: number; scale: number; pose?: Pose; squash?: number };
export const SHOTS = {
  extremeCloseup: { x: 540, y: 980, scale: 3.1 },
  closeup: { x: 540, y: 860, scale: 2.1 },
  medium: { x: 540, y: 760, scale: 1.35 },
  wide: { x: 540, y: 820, scale: 0.85 },
  threeQuarterL: { x: 560, y: 860, scale: 2.0, pose: { yaw: -0.6 } },
  threeQuarterR: { x: 520, y: 860, scale: 2.0, pose: { yaw: 0.6 } },
  lowAngle: { x: 540, y: 900, scale: 1.9, pose: { nod: -0.35 }, squash: 0.96 },
  highAngle: { x: 540, y: 820, scale: 1.9, pose: { nod: 0.4 }, squash: 0.96 },
} satisfies Record<string, Shot>;
export const shotTransform = (s: Shot) => `translate(${s.x} ${s.y}) scale(${s.scale} ${s.scale * (s.squash ?? 1)})`;

export type ArmPose = "none" | "jaw" | "phone" | "explain";

export type DtSidiCharacterProps = {
  expr?: Expr;
  pose?: Pose;
  light?: Light;
  outfit?: Outfit;
  /** seconds: drives breathing and micro head motion */
  t?: number;
  /** hand gesture, and how far into it (0..1) */
  arm?: ArmPose;
  armAmt?: number;
  /** extra press of the hand on the jaw (pain pulse), 0..1 */
  press?: number;
  /** idle life on/off (breathing, micro motion) */
  idle?: boolean;
  frame?: "dark" | "silver";
  id?: string;
};

const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lp = (a: Pt, b: Pt, k: number): Pt => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];

/** Arm keyframes (character-local): shoulder → elbow-ish → wrist; hand rotation/scale. */
const ARMS: Record<Exclude<ArmPose, "none">, { from: Pt; to: Pt; rest: Pt; rot: number; restRot: number; curl: number }> = {
  jaw: { from: [250, 520], to: [150, 236], rest: [260, 760], rot: -24, restRot: 10, curl: 0.15 },
  phone: { from: [220, 600], to: [70, 470], rest: [260, 760], rot: -62, restRot: 10, curl: 0.55 },
  explain: { from: [-240, 560], to: [-250, 400], rest: [-260, 760], rot: 12, restRot: -10, curl: 0.1 },
};

export const DtSidiCharacter: React.FC<DtSidiCharacterProps> = ({
  expr = {},
  pose = {},
  light = { night: 0 },
  outfit = OUTFITS.home as Outfit,
  t = 0,
  arm = "none",
  armAmt = 1,
  press = 0,
  idle = true,
  frame = "dark",
  id = "dsc",
}) => {
  // breathing: ~15 breaths/min; the chest rises, shoulders lift, the head rides on top
  const br = idle ? Math.sin(t * 1.6) : 0;
  const chest = 1 + 0.012 * br;
  const lift = -3 * br;
  const micro = idle
    ? { tilt: 0.8 * Math.sin(t * 0.9) + 0.4 * Math.sin(t * 2.3), yaw: 0.03 * Math.sin(t * 0.6), nod: 0.04 * Math.sin(t * 1.1 + 1) }
    : { tilt: 0, yaw: 0, nod: 0 };
  const p: Pose = { tilt: (pose.tilt ?? 0) + micro.tilt, yaw: (pose.yaw ?? 0) + micro.yaw, nod: (pose.nod ?? 0) + micro.nod };
  const night = light.night;
  const a = arm === "none" ? null : ARMS[arm];
  const k = Math.max(0, Math.min(1, armAmt));
  const ease = k * k * (3 - 2 * k);
  const wrist = a ? lp(a.rest, a.to, ease) : null;
  return (
    <g>
      {/* soft contact shadow of the head on the chest */}
      <ellipse cx={0} cy={300} rx={120} ry={34} fill="#000" opacity={0.22} style={{ filter: "blur(10px)" }} />
      {/* head first, then the shirt over the base of the neck */}
      <g transform={`translate(0 ${lift * 0.8})`}>
        <DtSidiHead expr={expr} pose={p} light={light} id={`${id}H`} collar={outfit.inner && outfit.collar === "turtleneck" ? outfit.inner : undefined} frame={frame} />
      </g>
      <g transform={`translate(0 ${262 + lift}) scale(1 ${chest})`}>
        <DtSidiTorso outfit={outfit} night={night} id={`${id}T`} />
      </g>
      {a && wrist ? (
        <g opacity={Math.min(1, k * 3)}>
          <DtSidiSleeve from={[a.from[0], a.from[1] + lift]} to={wrist} w0={62} w1={44} color={outfit.sleeve} />
          <g transform={`translate(${wrist[0]} ${wrist[1]}) rotate(${lerp(a.restRot, a.rot, ease)}) scale(0.9)`}>
            {arm === "phone" ? (
              <g transform="translate(-6 -150) rotate(8)">
                <rect x={-46} y={-80} width={92} height={170} rx={14} fill="#0c0e13" />
                <rect x={-41} y={-74} width={82} height={158} rx={10} fill={night > 0.5 ? "#3a5f9e" : "#9fc4ef"} opacity={0.9} />
              </g>
            ) : null}
            <DtSidiHand night={night} light={light} press={press} curl={a.curl} id={`${id}Hand`} />
          </g>
        </g>
      ) : null}
    </g>
  );
};
