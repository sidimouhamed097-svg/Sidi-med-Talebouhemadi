import React from "react";
import { smoothPath } from "../../episodes/ep01/geometry";
import type { Pt } from "../../episodes/ep01/geometry";
import { DTSIDI, mix } from "./palette";
import type { Light, Outfit } from "./types";
import { SkinFilter, lightRig } from "./DtSidiHead";

const { SKIN_HI } = DTSIDI;

/** His right hand from the back, fingers together, slightly curved. Origin at the wrist. */
const HAND_PTS: Pt[] = [
  [-36, 0], [-42, -60], [-58, -84], [-74, -108], [-76, -124], [-64, -124], [-48, -106], [-38, -116], [-34, -160], [-30, -188],
  [-22, -196], [-14, -190], [-10, -204], [-1, -212], [9, -206], [12, -198], [19, -202], [28, -196], [31, -186], [38, -176],
  [46, -168], [50, -156], [46, -120], [44, -70], [38, 0],
];

/**
 * His right hand from the back, sculpted with the same lighting as the face (height map → lit).
 * `press` (0..1) squeezes it against the face; `curl` (0..1) bends the fingers (relaxed/holding).
 */
export const DtSidiHand: React.FC<{ night: number; press?: number; curl?: number; id?: string; light?: Light }> = ({ night, press = 0, curl = 0, id = "dsh", light }) => {
  const rig = lightRig(light ?? { night });
  const pts = HAND_PTS.map(([x, y]) => [x, y < -110 ? -110 + (y + 110) * (1 - 0.35 * curl) : y] as Pt);
  const fy = (y: number) => -110 + (y + 110) * (1 - 0.35 * curl);
  return (
    <g transform={`scale(${1 - 0.03 * press} ${1 - 0.05 * press})`}>
      <defs>
        <SkinFilter id={`${id}lit`} rig={rig} albedo={mix("#b47a63", SKIN_HI, 0.22)} surface={14} />
        <radialGradient id={`${id}hm`} cx="0.45" cy="0.55" r="0.6">
          <stop offset="0%" stopColor="#e0e0e0" />
          <stop offset="80%" stopColor="#8a8a8a" />
          <stop offset="100%" stopColor="#555" />
        </radialGradient>
        <filter id={`${id}b`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={3} />
        </filter>
      </defs>
      <g filter={`url(#${id}lit)`}>
        <path d={smoothPath(pts)} fill={`url(#${id}hm)`} />
        {/* finger grooves, knuckles, tendons, thumb pad */}
        {[[-14, -112, -16, -186], [10, -114, 10, -196], [32, -112, 34, -180]].map(([x1, y1, x2, y2], i) => (
          <path key={i} d={`M${x1} ${y1} Q${x1 + 2} ${(y1 + y2) / 2} ${x2} ${fy(y2)}`} fill="none" stroke="#202020" strokeWidth={5} filter={`url(#${id}b)`} />
        ))}
        {[[-26, -114], [-2, -118], [22, -116], [40, -110]].map(([x, y], i) => (
          <ellipse key={i} cx={x} cy={y} rx={9} ry={6} fill="#fff" filter={`url(#${id}b)`} />
        ))}
        {[[-24, -186], [0, -202], [21, -192], [40, -164]].map(([x, y], i) => (
          <ellipse key={`f${i}`} cx={x} cy={fy(y + 20)} rx={9} ry={22} fill="#e8e8e8" filter={`url(#${id}b)`} />
        ))}
        <path d="M-20 -20 L-24 -100 M2 -20 L0 -104 M22 -20 L26 -100" stroke="#fff" strokeWidth={5} opacity={0.5} filter={`url(#${id}b)`} />
        <ellipse cx={-56} cy={-92} rx={12} ry={22} transform="rotate(-35 -56 -92)" fill="#fff" opacity={0.7} filter={`url(#${id}b)`} />
      </g>
      {/* nails and a little warmth at the fingertips */}
      {[[-24, -186], [0, -202], [21, -192], [40, -164]].map(([x, y], i) => (
        <g key={i}>
          <ellipse cx={x} cy={fy(y + 8)} rx={6.5} ry={8} fill="#e9c1b0" opacity={0.55} />
          <ellipse cx={x - 1.5} cy={fy(y + 5)} rx={2.4} ry={3} fill="#fff" opacity={0.35} />
        </g>
      ))}
      {/* fine knuckle creases */}
      {[[-26, -140], [-2, -146], [22, -142]].map(([x, y], i) => (
        <path key={`c${i}`} d={`M${x - 5} ${fy(y)} q5 -2 10 0`} fill="none" stroke="#5a3324" strokeWidth={1} opacity={0.5} />
      ))}
    </g>
  );
};

/** A long sleeve between two points (shoulder side → wrist), with folds and a cuff. */
export const DtSidiSleeve: React.FC<{ from: Pt; to: Pt; w0: number; w1: number; color: string }> = ({ from, to, w0, w1, color }) => {
  const a = Math.atan2(to[1] - from[1], to[0] - from[0]) + Math.PI / 2;
  const [cx, cy] = [Math.cos(a), Math.sin(a)];
  const p = (q: Pt, w: number, s: number): string => `${q[0] + cx * w * s} ${q[1] + cy * w * s}`;
  const mid: Pt = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2];
  return (
    <g>
      <path d={`M${p(from, w0, -1)} L${p(to, w1, -1)} L${p(to, w1, 1)} L${p(from, w0, 1)} Z`} fill={color} />
      <path d={`M${p(from, w0 * 0.6, 1)} L${p(to, w1 * 0.6, 1)}`} stroke="#000" strokeOpacity={0.22} strokeWidth={w1 * 0.5} strokeLinecap="round" />
      <path d={`M${p(from, w0 * 0.5, -1)} L${p(to, w1 * 0.5, -1)}`} stroke="#fff" strokeOpacity={0.07} strokeWidth={w1 * 0.35} strokeLinecap="round" />
      {/* fabric folds */}
      {[-0.35, 0.1].map((k, i) => (
        <path key={i} d={`M${p(mid, w0 * 0.8, -1)} Q${mid[0] + cx * 6 * k * 10} ${mid[1] + cy * 6 + 10 * k} ${p(mid, w0 * 0.8, 1)}`} transform={`translate(${(to[0] - from[0]) * k * 0.5} ${(to[1] - from[1]) * k * 0.5})`} fill="none" stroke="#000" strokeOpacity={0.16} strokeWidth={3} />
      ))}
      <path d={`M${p(to, w1 + 2, -1)} L${p(to, w1 + 2, 1)}`} stroke={mix(color, "#000", 0.35)} strokeWidth={14} />
    </g>
  );
};

/** Torso in an outfit (local origin at the base of the neck). `night` darkens the fabric. */
export const DtSidiTorso: React.FC<{ outfit: Outfit; night: number; id?: string }> = ({ outfit, night, id = "dst" }) => {
  const body = mix(outfit.body, "#10141e", night * 0.45);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}cloth`} x1="0.2" y1="0" x2="0.8" y2="1">
          <stop offset="0%" stopColor={mix(body, "#ffffff", 0.16)} />
          <stop offset="60%" stopColor={body} />
          <stop offset="100%" stopColor={mix(body, "#05070c", 0.55)} />
        </linearGradient>
      </defs>
      <path d="M-80 0 C-170 10 -250 40 -280 110 L-300 640 L300 640 L280 110 C250 40 170 10 80 0 C50 40 -50 40 -80 0 Z" fill={`url(#${id}cloth)`} />
      {outfit.collar === "vneck" ? (
        <g>
          <path d="M-84 0 L0 150 L84 0 C50 30 -50 30 -84 0 Z" fill={outfit.inner ?? "#4c6fa8"} />
          <path d="M-84 0 L0 150 L84 0" fill="none" stroke={mix(body, "#000", 0.4)} strokeWidth={14} />
        </g>
      ) : (
        <path d="M-80 0 C-50 44 50 44 80 0" fill="none" stroke={mix(body, "#000", 0.35)} strokeWidth={11} />
      )}
      {/* fabric folds + knit texture */}
      <path d="M-200 90 C-190 200 -200 300 -210 420" fill="none" stroke="#000" strokeOpacity={0.18} strokeWidth={6} />
      <path d="M200 90 C190 200 200 300 210 420" fill="none" stroke="#000" strokeOpacity={0.18} strokeWidth={6} />
      <path d="M-120 160 C-60 200 40 190 110 230" fill="none" stroke="#000" strokeOpacity={0.1} strokeWidth={10} />
      <path d="M-150 60 C-120 50 -100 70 -90 110" fill="none" stroke="#fff" strokeOpacity={0.08} strokeWidth={8} />
    </g>
  );
};
