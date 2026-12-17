import React from "react";
import { smoothPath } from "../../episodes/ep01/geometry";
import type { Pt } from "../../episodes/ep01/geometry";
import { DTSIDI, clamp01, mix, rng } from "./palette";
import type { Expr, Light, Pose } from "./types";

/**
 * Dt Sidi: personalised, semi-realistic animated head (vector, drawn in code).
 *
 * Likeness notes, from the owner's two portraits (the later one is the reference: dark frames, braces). Keep them identical in every episode.
 * - Face: a long oval with a high forehead and a narrower chin.
 * - Skin: warm light-medium brown.
 * - Hair: short, dense, coily black hair with a natural rounded volume and a straight hairline
 *   that has softly rounded temples.
 * - Brows: dark, medium-thick and almost straight, sitting just above the frames.
 * - Glasses: thin silver-gold metal frames, rounded-square (panto) lenses, a straight top bridge
 *   and nose pads.
 * - Eyes: dark brown and almond-shaped, slightly hooded.
 * - Nose: long and straight, with a rounded tip.
 * - Beard and moustache: a short, dense black beard (full on the chin and jaw, lighter on the
 *   cheeks) and a moustache following the upper lip.
 * - Lips: full, with a rosy lower lip.
 * - Ears: visible.
 */

const { SKIN, SKIN_HI, SKIN_LO, HAIR, HAIR_HI } = DTSIDI;

const FACE: Pt[] = [
  [-120, -128], [-130, -60], [-131, 0], [-127, 58], [-116, 110], [-96, 156], [-66, 194], [-32, 220], [0, 228], [32, 220],
  [66, 194], [96, 156], [116, 110], [127, 58], [131, 0], [130, -60], [120, -128], [94, -178], [44, -204], [-44, -204],
  [-94, -178],
];
const EAR = (s: number): Pt[] => [
  [s * 128, -40], [s * 146, -56], [s * 160, -40], [s * 160, -4], [s * 152, 30], [s * 138, 44], [s * 128, 26],
];

// Beard: a trimmed band along the jaw that thickens into a full chin beard, plus a moustache
// that follows the upper lip and joins the chin at the mouth corners. Cheeks stay clean.
const BEARD: Pt[] = [
  [-132, -30], [-132, 16], [-129, 62], [-119, 112], [-99, 158], [-68, 197], [-33, 223], [0, 232], [33, 223], [68, 197],
  [99, 158], [119, 112], [129, 62], [132, 16], [132, -30], [123, -30], [118, 12], [108, 50], [92, 84], [74, 108], [62, 122], [56, 136],
  [44, 142], [22, 139], [0, 141], [-22, 139], [-44, 142], [-56, 136], [-62, 122], [-74, 108], [-92, 84], [-108, 50],
  [-118, 12], [-123, -30],
];
const MOUSTACHE: Pt[] = [
  [-64, 124], [-52, 106], [-36, 99], [-16, 96], [0, 99], [16, 96], [36, 99], [52, 106], [64, 124], [55, 126],
  [42, 113], [24, 108], [0, 109], [-24, 108], [-42, 113], [-55, 126],
];
const CHIN_CORE: Pt[] = [[-56, 150], [-30, 146], [0, 148], [30, 146], [56, 150], [50, 196], [24, 224], [0, 232], [-24, 224], [-50, 196]];

// Coily hair silhouette: a bumpy dome down to the sideburns, then the hairline.
const HAIR_PTS: Pt[] = (() => {
  const r = rng(42);
  const out: Pt[] = [[-136, -36]];
  const n = 34;
  for (let i = 0; i <= n; i++) {
    const a = Math.PI * (1.04 + (0.92 * i) / n);
    const bump = 1 + 0.018 * Math.sin(i * 2.7) + 0.012 * (r() - 0.5);
    out.push([Math.cos(a) * 144 * bump, -96 + Math.sin(a) * 156 * bump]);
  }
  out.push([136, -36], [125, -44], [124, -100], [114, -140], [86, -164], [42, -174], [0, -176], [-42, -174], [-86, -164],
    [-114, -140], [-124, -100], [-125, -44]);
  return out;
})();

const CURLS = (() => {
  const r = rng(7);
  return Array.from({ length: 1500 }, () => {
    const x = (r() - 0.5) * 320;
    const y = -285 + r() * 250;
    return { x, y, rad: 1.2 + r() * 1.6, a: r() * 360, o: 0.15 + r() * 0.3, hi: r() < 0.15 };
  });
})();
// little coils breaking up the silhouette (outer edge + hairline) so it reads as soft coily hair
const FUZZ: [number, number, number][] = (() => {
  const r = rng(23);
  const out: [number, number, number][] = [];
  for (let i = 1; i < 35; i++) {
    const [x0, y0] = HAIR_PTS[i];
    const [x1, y1] = HAIR_PTS[i + 1];
    for (let k = 0; k < 4; k++) {
      const t = r();
      out.push([x0 + (x1 - x0) * t + (r() - 0.5) * 4, y0 + (y1 - y0) * t + (r() - 0.5) * 4, 1.5 + r() * 2.5]);
    }
  }
  return out;
})();
const BEARD_HAIRS = (() => {
  const r = rng(11);
  return Array.from({ length: 900 }, () => {
    const x = (r() - 0.5) * 270;
    const y = -40 + r() * 282;
    const len = 2.5 + r() * 4;
    // hairs grow downward and outward from the chin centre
    const ang = Math.PI / 2 + (x / 140) * 0.9 + (r() - 0.5) * 0.9;
    return { x, y, dx: Math.cos(ang) * len, dy: Math.sin(ang) * len, o: 0.3 + r() * 0.45, hi: r() < 0.06 };
  });
})();
const BROW_HAIRS = (() => {
  const r = rng(5);
  return Array.from({ length: 46 }, () => ({ t: r(), off: (r() - 0.5) * 0.8, len: 6 + r() * 6, o: 0.4 + r() * 0.5 }));
})();

type E = Required<Expr>;

/* ---------------------------------------------------------------- eyes */
const Eye: React.FC<{ s: number; e: E; night: number; pid: string; dx: number }> = ({ s, e, night, pid, dx }) => {
  const ex = s * 56 + dx;
  const ey = -14;
  const w = 27;
  const open = clamp01((e.open * (1 - e.squeeze) + 0.32 * e.surprise) * (1 - e.blink));
  const hu = 13 * open;
  const hl = 7 * (1 - 0.45 * e.smile) * (1 - 0.3 * e.squeeze);
  const inner: Pt = [ex - s * w, ey + 1];
  const outer: Pt = [ex + s * w, ey - 2 + 2 * e.squeeze];
  const up = `M${inner[0]} ${inner[1]} C${ex - s * w * 0.4} ${ey - hu * 1.3} ${ex + s * w * 0.55} ${ey - hu * 1.25} ${outer[0]} ${outer[1]}`;
  const lo = `C${ex + s * w * 0.45} ${ey + hl * 1.1} ${ex - s * w * 0.5} ${ey + hl * 1.2} ${inner[0]} ${inner[1]}`;
  const id = `${pid}eye${s > 0 ? "R" : "L"}`;
  const ix = ex + e.gazeX * 8;
  const iy = ey - 1 + e.gazeY * 4;
  const lash = mix("#120c0a", "#0a0d16", night);
  return (
    <g>
      {/* lid: soft hooded fold above the eye */}
      <path d={`M${inner[0] - s * 3} ${ey - 4} C${ex - s * 10} ${ey - 22 - 4 * open} ${ex + s * 16} ${ey - 22 - 4 * open} ${outer[0] + s * 5} ${outer[1] - 4}`} fill="none" stroke={SKIN_LO} strokeWidth={3} opacity={0.45} />
      {open > 0.06 ? (
        <>
          <clipPath id={id}>
            <path d={`${up} ${lo} Z`} />
          </clipPath>
          <radialGradient id={`${id}ball`} cx="0.5" cy="0.6" r="0.7">
            <stop offset="0%" stopColor={mix("#f3ece6", "#c5cfe0", night * 0.6)} />
            <stop offset="100%" stopColor={mix("#bda99c", "#6e7890", night * 0.6)} />
          </radialGradient>
          <radialGradient id={`${id}iris`} cx="0.5" cy="0.45" r="0.55">
            <stop offset="0%" stopColor="#6b4330" />
            <stop offset="70%" stopColor="#3a2318" />
            <stop offset="100%" stopColor="#1a0f0a" />
          </radialGradient>
          <path d={`${up} ${lo} Z`} fill={`url(#${id}ball)`} />
          <g clipPath={`url(#${id})`}>
            <circle cx={ix} cy={iy} r={11.5} fill={`url(#${id}iris)`} />
            <circle cx={ix} cy={iy} r={5} fill="#070403" />
            <circle cx={ix - 3.6} cy={iy - 3.8} r={2.4} fill="#fff" opacity={0.92} />
            <circle cx={ix + 4} cy={iy + 3.4} r={1.1} fill="#fff" opacity={0.5} />
            {/* upper-lid shadow on the eyeball */}
            <path d={`${up} L${outer[0]} ${ey - hu * 0.1} L${inner[0]} ${ey - hu * 0.1} Z`} fill="#000" opacity={0.22} />
          </g>
          <path d={up} fill="none" stroke={lash} strokeWidth={3.4} strokeLinecap="round" />
          <path d={`M${outer[0]} ${outer[1]} q${s * 5} ${-3} ${s * 8} ${-5}`} fill="none" stroke={lash} strokeWidth={2} strokeLinecap="round" />
          <path d={`M${outer[0]} ${outer[1]} ${lo}`} fill="none" stroke={SKIN_LO} strokeWidth={1.5} opacity={0.65} />
          {/* tear duct */}
          <circle cx={inner[0] + s * 2} cy={inner[1]} r={2.2} fill="#c97a72" opacity={0.6} />
        </>
      ) : (
        <path
          d={`M${inner[0]} ${inner[1]} C${ex - s * 12} ${ey + 7 - 13 * e.squeeze} ${ex + s * 13} ${ey + 7 - 13 * e.squeeze} ${outer[0]} ${outer[1]}`}
          fill="none"
          stroke={lash}
          strokeWidth={3.4}
          strokeLinecap="round"
        />
      )}
      {/* crow's feet when squeezing or smiling broadly */}
      {[0, 1, 2].map((i) => (
        <path
          key={i}
          d={`M${ex + s * (w + 5)} ${ey - 5 + i * 7} q${s * 9} ${-2 + i * 2} ${s * 15} ${-4 + i * 5}`}
          fill="none"
          stroke={SKIN_LO}
          strokeWidth={1.6}
          strokeLinecap="round"
          opacity={0.7 * Math.max(e.squeeze, 0.6 * e.smile)}
        />
      ))}
      <path d={`M${ex - 22} ${ey + 13} Q${ex} ${ey + 22} ${ex + 22} ${ey + 13}`} fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.2 + 0.25 * night} />
    </g>
  );
};

/* ---------------------------------------------------------------- brows */
const Brow: React.FC<{ s: number; e: E; dx: number }> = ({ s, e, dx }) => {
  const iy = -56 - 10 * e.pain - 8 * e.concern - 12 * e.surprise - 2 * e.smile;
  const ix = 20 - 7 * e.pain - 5 * e.concern;
  const py = -66 + 1 * e.pain - 12 * e.surprise - 2 * e.smile;
  const oy = -58 + 7 * e.pain + 3 * e.concern - 8 * e.surprise;
  const X = (x: number) => s * x + dx;
  const top = `M${X(ix)} ${iy} C${X(44)} ${py - 5} ${X(74)} ${py - 4} ${X(100)} ${oy}`;
  const bot = `C${X(76)} ${py + 7} ${X(46)} ${py + 8} ${X(ix)} ${iy + 12}`;
  // hair strokes along the brow, angled outward
  const pt = (t: number): Pt => {
    const x = ix + (100 - ix) * t;
    const y = iy + (oy - iy) * t - Math.sin(Math.PI * t) * (iy - py + 4) + 6 * (1 - t);
    return [X(x), y];
  };
  return (
    <g>
      <path d={`${top} ${bot} Z`} fill={HAIR} />
      {BROW_HAIRS.map((h, i) => {
        const [x, y] = pt(h.t);
        return (
          <line key={i} x1={x} y1={y + h.off * 8} x2={x + s * h.len} y2={y + h.off * 8 - 3} stroke={i % 3 ? "#0d0807" : HAIR_HI} strokeWidth={1.4} opacity={h.o} strokeLinecap="round" />
        );
      })}
    </g>
  );
};

/* ---------------------------------------------------------------- glasses */
const lensPts = (cx: number, cy: number): Pt[] => {
  // rounded-square panto lens: flatter top, rounder bottom
  const pts: Pt[] = [];
  for (let i = 0; i < 40; i++) {
    const a = (i / 40) * Math.PI * 2;
    const c = Math.cos(a);
    const sn = Math.sin(a);
    const n = sn < 0 ? 2.9 : 2.05;
    const x = Math.sign(c) * Math.abs(c) ** (2 / (sn < 0 ? 2.7 : 2.1)) * 52;
    const y = Math.sign(sn) * Math.abs(sn) ** (2 / n) * (sn < 0 ? 37 : 41);
    pts.push([cx + x, cy + y]);
  }
  return pts;
};
const Glasses: React.FC<{ dx: number; night: number; pid: string; nod: number; frame: "dark" | "silver" }> = ({ dx, night, pid, nod, frame }) => {
  const cy = -10 + nod * 2;
  const L = lensPts(-61 + dx, cy);
  const R = lensPts(61 + dx, cy);
  const metal = frame === "dark" ? mix("#3a3436", "#56627e", night * 0.6) : mix("#d9cdb8", "#9fb3d6", night * 0.7);
  const metalLo = frame === "dark" ? mix("#0d0b0c", "#10141f", night * 0.6) : mix("#8b7f6c", "#46516e", night * 0.7);
  return (
    <g>
      <defs>
        <linearGradient id={`${pid}glare`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.32} />
          <stop offset="30%" stopColor="#ffffff" stopOpacity={0.04} />
          <stop offset="70%" stopColor="#bfe3ff" stopOpacity={0.02} />
          <stop offset="100%" stopColor="#bfe3ff" stopOpacity={0.14} />
        </linearGradient>
        <filter id={`${pid}gsh`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={2.2} />
        </filter>
      </defs>
      {/* frame shadow on the skin */}
      <g transform="translate(3 7)" filter={`url(#${pid}gsh)`} opacity={0.28}>
        <path d={smoothPath(L)} fill="none" stroke="#2a160e" strokeWidth={3.4} />
        <path d={smoothPath(R)} fill="none" stroke="#2a160e" strokeWidth={3.4} />
      </g>
      {/* temples to the ears */}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 111 + dx} ${cy - 22} L${s * 134} ${-26}`} stroke={metal} strokeWidth={3.4} strokeLinecap="round" />
      ))}
      {/* lenses: faint tint + glare */}
      {[L, R].map((p, i) => (
        <path key={i} d={smoothPath(p)} fill={`url(#${pid}glare)`} />
      ))}
      {/* glare streaks */}
      {[-60, 60].map((x) => (
        <path key={x} d={`M${x + dx - 34} ${cy - 18} L${x + dx - 14} ${cy - 30} M${x + dx - 36} ${cy - 6} L${x + dx - 4} ${cy - 26}`} stroke="#fff" strokeWidth={3} opacity={0.18 + 0.12 * night} strokeLinecap="round" />
      ))}
      {/* rims */}
      {[L, R].map((p, i) => (
        <g key={i}>
          <path d={smoothPath(p)} fill="none" stroke={metalLo} strokeWidth={3.4} />
          <path d={smoothPath(p)} fill="none" stroke={metal} strokeWidth={1.9} />
        </g>
      ))}
      {/* straight top bridge + nose pads */}
      <path d={`M${-12 + dx} ${cy - 33} L${12 + dx} ${cy - 33}`} fill="none" stroke={metalLo} strokeWidth={3.4} />
      <path d={`M${-12 + dx} ${cy - 33} L${12 + dx} ${cy - 33}`} fill="none" stroke={metal} strokeWidth={1.9} />
      {[-1, 1].map((s) => (
        <path key={`a${s}`} d={`M${s * 12 + dx} ${cy - 30} Q${s * 14 + dx} ${cy - 10} ${s * 15 + dx} ${cy + 4}`} fill="none" stroke={metal} strokeWidth={1.4} opacity={0.7} />
      ))}
      {[-1, 1].map((s) => (
        <ellipse key={s} cx={s * 15 + dx * 1.1} cy={cy + 8} rx={3.4} ry={6} fill={metal} opacity={0.55} />
      ))}
    </g>
  );
};

/* ---------------------------------------------------------------- mouth */
const Mouth: React.FC<{ e: E; pid: string; dx: number; braces: boolean }> = ({ e, pid, dx, braces }) => {
  const cx = 40 + 16 * e.smile + 10 * e.pain - 4 * e.mouthOpen;
  const cy = 122 - 13 * e.smile + 5 * e.concern + 4 * e.pain;
  const up = 116 - 2 * e.smile + 1 * e.pain;
  const gap = 1.5 + 7 * e.pain + 20 * e.mouthOpen + 11 * e.smile;
  const lo = up + gap;
  const X = (x: number) => x + dx;
  const opening = `M${X(-cx)} ${cy} C${X(-cx * 0.5)} ${up + 1} ${X(cx * 0.5)} ${up + 1} ${X(cx)} ${cy} C${X(cx * 0.5)} ${lo + 3} ${X(-cx * 0.5)} ${lo + 3} ${X(-cx)} ${cy} Z`;
  const upperLip = `M${X(-cx)} ${cy} C${X(-cx * 0.62)} ${up - 6} ${X(-20)} ${up - 13} ${X(-9)} ${up - 11} Q${X(0)} ${up - 7} ${X(9)} ${up - 11} C${X(20)} ${up - 13} ${X(cx * 0.62)} ${up - 6} ${X(cx)} ${cy} C${X(cx * 0.5)} ${up + 1} ${X(-cx * 0.5)} ${up + 1} ${X(-cx)} ${cy} Z`;
  const lowerLip = `M${X(cx)} ${cy} C${X(cx * 0.5)} ${lo + 3} ${X(-cx * 0.5)} ${lo + 3} ${X(-cx)} ${cy} C${X(-cx * 0.66)} ${lo + 27} ${X(cx * 0.66)} ${lo + 27} ${X(cx)} ${cy} Z`;
  return (
    <g>
      <clipPath id={`${pid}mouth`}>
        <path d={opening} />
      </clipPath>
      <path d={opening} fill="#2f100d" />
      <g clipPath={`url(#${pid}mouth)`}>
        <rect x={X(-cx)} y={up - 2} width={cx * 2} height={9 + 5 * e.smile} rx={3} fill="#f3ede4" opacity={clamp01((gap - 3) / 4)} />
        <rect x={X(-cx)} y={lo - 8} width={cx * 2} height={8} rx={3} fill="#e4ddd2" opacity={clamp01(e.pain * 1.5)} />
        {[-22, -7, 7, 22].map((x) => (
          <line key={x} x1={X(x)} y1={up - 2} x2={X(x)} y2={up + 8} stroke="#cfc6b8" strokeWidth={1} />
        ))}
        {/* braces: a bracket on each tooth + the archwire */}
        {braces ? (
          <g opacity={clamp01((gap - 3) / 4)}>
            <line x1={X(-cx)} y1={up + 3.5} x2={X(cx)} y2={up + 3.5} stroke="#c9ced6" strokeWidth={1.3} />
            {[-30, -14.5, 0, 14.5, 30].map((x) => (
              <g key={x}>
                <rect x={X(x) - 3.2} y={up + 1} width={6.4} height={5.4} rx={1.2} fill="#aeb5bf" />
                <rect x={X(x) - 2} y={up + 1.6} width={2.2} height={1.6} fill="#fff" opacity={0.8} />
              </g>
            ))}
          </g>
        ) : null}
      </g>
      <path d={upperLip} fill={DTSIDI.LIP_UP} />
      <path d={lowerLip} fill={DTSIDI.LIP_LO} />
      {/* lower-lip volume + specular */}
      <path d={`M${X(-cx * 0.5)} ${lo + 12} Q${X(0)} ${lo + 18} ${X(cx * 0.5)} ${lo + 12}`} fill="none" stroke="#fff" strokeOpacity={0.22} strokeWidth={4} strokeLinecap="round" />
      <path d={`M${X(-cx * 0.7)} ${cy + 1} C${X(-cx * 0.4)} ${up + 2} ${X(cx * 0.4)} ${up + 2} ${X(cx * 0.7)} ${cy + 1}`} fill="none" stroke="#3a1612" strokeWidth={1.4} opacity={0.6} />
      <circle cx={X(-cx)} cy={cy} r={2} fill="#3a2016" opacity={0.7} />
      <circle cx={X(cx)} cy={cy} r={2} fill="#3a2016" opacity={0.7} />
    </g>
  );
};

/* ---------------------------------------------------------------- head */
export const DtSidiHead: React.FC<{
  expr: Expr;
  light: Light;
  pose?: Pose;
  id?: string;
  /** Draw a turtleneck collar around the neck in this colour. */
  collar?: string;
  /** Glasses frame: thin dark metal (default, latest portrait) or silver-gold. */
  frame?: "dark" | "silver";
  /** Orthodontic brackets on the visible teeth (as in his portrait). */
  braces?: boolean;
}> = ({ expr, light, pose = {}, id = "ds", collar, frame = "dark", braces = true }) => {
  const e: E = { pain: 0, squeeze: 0, open: 0.74, blink: 0, smile: 0, surprise: 0, concern: 0, mouthOpen: 0, gazeX: 0, gazeY: 0, ...expr };
  const yaw = pose.yaw ?? 0;
  const tilt = pose.tilt ?? 0;
  const nod = pose.nod ?? 0;
  const n = light.night;
  // parallax by depth: features in front of the face plane move more than the outline
  const dxE = yaw * 22;
  const dxN = yaw * 34;
  const dxM = yaw * 18;
  const face = smoothPath(FACE.map(([x, y]) => [x + yaw * 10 * (1 - Math.abs(x) / 140), y] as Pt));
  const beardD = smoothPath(BEARD.map(([x, y]) => [x + dxM * (1 - Math.abs(x) / 150), y + (y > 140 ? (expr.mouthOpen ?? 0) * 14 * (y / 230) : 0)] as Pt));
  const mousD = smoothPath(MOUSTACHE.map(([x, y]) => [x + dxM, y] as Pt));
  const fold = 0.3 + 0.55 * Math.max(e.smile, e.pain);
  const ny = nod * 6; // features slide when nodding
  const keyRight = light.key === "right";
  return (
    <g transform={`rotate(${tilt} 0 220)`}>
      <defs>
        <radialGradient id={`${id}skin`} cx={keyRight ? "0.58" : "0.42"} cy="0.4" r="0.64">
          <stop offset="0%" stopColor={SKIN_HI} />
          <stop offset="55%" stopColor={SKIN} />
          <stop offset="100%" stopColor={SKIN_LO} />
        </radialGradient>
        <linearGradient id={`${id}moon`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#9fc3ff" stopOpacity={0.5} />
          <stop offset="22%" stopColor="#6f8fc8" stopOpacity={0.12} />
          <stop offset="60%" stopColor="#0a1430" stopOpacity={0.52} />
          <stop offset="100%" stopColor="#050a1c" stopOpacity={0.76} />
        </linearGradient>
        <linearGradient id={`${id}sun`} x1={keyRight ? "1" : "0"} y1="0" x2={keyRight ? "0" : "1"} y2="0.3">
          <stop offset="0%" stopColor="#ffd6a3" stopOpacity={0.42} />
          <stop offset="35%" stopColor="#ffb37a" stopOpacity={0.08} />
          <stop offset="100%" stopColor="#3a1d10" stopOpacity={0.26} />
        </linearGradient>
        <radialGradient id={`${id}phone`} cx="0.5" cy="1" r="0.8">
          <stop offset="0%" stopColor="#bfe0ff" stopOpacity={0.45} />
          <stop offset="100%" stopColor="#bfe0ff" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={`${id}hair`} x1="0.3" y1="0" x2="0.6" y2="1">
          <stop offset="0%" stopColor="#1e1714" />
          <stop offset="55%" stopColor={HAIR} />
          <stop offset="100%" stopColor="#0f0a09" />
        </linearGradient>
        <filter id={`${id}blur`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={8} />
        </filter>
        <filter id={`${id}soft`} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={2.4} />
        </filter>
        <clipPath id={`${id}clip`}>
          <path d={face} />
          <path d={smoothPath(EAR(-1))} />
          <path d={smoothPath(EAR(1))} />
          <path d="M-62 140 L62 140 L74 300 L-74 300 Z" />
          <path d={smoothPath(HAIR_PTS)} />
        </clipPath>
        <filter id={`${id}grain`} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} />
          <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.2  0 0 0 0 0.14  0 0 0 0.9 -0.35" />
        </filter>
        <clipPath id={`${id}hairClip`}>
          <path d={smoothPath(HAIR_PTS)} />
        </clipPath>
        <clipPath id={`${id}beardClip`}>
          <path d={beardD} />
          <path d={mousD} />
        </clipPath>
      </defs>

      {/* neck */}
      <path d="M-58 120 C-56 190 -62 240 -76 300 L76 300 C62 240 56 190 58 120 Z" fill={SKIN} />
      <path d="M-58 150 C-20 214 20 214 58 150 L60 204 C20 244 -20 244 -60 204 Z" fill={SKIN_LO} opacity={0.6} />
      {/* ears (subsurface warmth) */}
      {[-1, 1].map((s) => (
        <g key={s} transform={`translate(${s * 128 + yaw * 6} 0) scale(${1 - 0.45 * Math.max(0, s * yaw)} 1) translate(${-s * 128} 0)`}>
          <path d={smoothPath(EAR(s))} fill={SKIN} />
          <path d={smoothPath(EAR(s))} fill="#d07a68" opacity={0.18} />
          <path d={`M${s * 138} ${-30} C${s * 152} ${-38} ${s * 154} ${8} ${s * 140} ${28}`} fill="none" stroke={SKIN_LO} strokeWidth={4} opacity={0.65} />
          <path d={`M${s * 144} ${-14} C${s * 148} ${-6} ${s * 146} ${6} ${s * 140} ${12}`} fill="none" stroke={SKIN_LO} strokeWidth={3} opacity={0.45} />
        </g>
      ))}
      {/* face */}
      <path d={face} fill={`url(#${id}skin)`} />
      {/* form shading: sockets, brow ridge, temples, cheek planes, nose, edges (all blurred) */}
      <g filter={`url(#${id}blur)`} transform={`translate(0 ${ny * 0.5})`}>
        <ellipse cx={-56 + dxE} cy={-18} rx={40} ry={24} fill={SKIN_LO} opacity={0.3 + 0.12 * n} />
        <ellipse cx={56 + dxE} cy={-18} rx={40} ry={24} fill={SKIN_LO} opacity={0.3 + 0.12 * n} />
        <ellipse cx={-58 + dxE} cy={-52} rx={34} ry={9} fill={SKIN_HI} opacity={0.3} />
        <ellipse cx={58 + dxE} cy={-52} rx={34} ry={9} fill={SKIN_HI} opacity={0.3} />
        <ellipse cx={-118} cy={-74} rx={20} ry={34} fill={SKIN_LO} opacity={0.3} />
        <ellipse cx={118} cy={-74} rx={20} ry={34} fill={SKIN_LO} opacity={0.3} />
        <ellipse cx={-114} cy={40} rx={24} ry={70} fill={SKIN_LO} opacity={0.38} />
        <ellipse cx={114} cy={40} rx={24} ry={70} fill={SKIN_LO} opacity={0.38} />
        <ellipse cx={-70 + dxE} cy={26} rx={30} ry={14} fill={SKIN_HI} opacity={0.35} />
        <ellipse cx={70 + dxE} cy={26} rx={30} ry={14} fill={SKIN_HI} opacity={0.35} />
        <ellipse cx={-72 + dxE} cy={50} rx={26} ry={14} fill="#d77a6e" opacity={0.1 + 0.12 * e.smile} />
        <ellipse cx={72 + dxE} cy={50} rx={26} ry={14} fill="#d77a6e" opacity={0.1 + 0.12 * e.smile} />
        <ellipse cx={0} cy={-136} rx={70} ry={32} fill={SKIN_HI} opacity={0.42} />
        <path d={`M${dxN * 0.4} -22 L${dxN * 0.8} 34`} stroke={SKIN_HI} strokeWidth={10} opacity={0.42} />
        <ellipse cx={-16 + dxN * 0.7} cy={18} rx={7} ry={28} fill={SKIN_LO} opacity={0.38} />
        <ellipse cx={16 + dxN * 0.7} cy={18} rx={7} ry={28} fill={SKIN_LO} opacity={0.3} />
        <ellipse cx={dxN * 0.8} cy={74} rx={26} ry={6} fill={SKIN_LO} opacity={0.45} />
        <path d={face} fill="none" stroke={SKIN_LO} strokeWidth={16} opacity={0.35} />
      </g>
      {/* forehead lines and the knit between the brows (pain / concern) */}
      {[0, 1].map((i) => (
        <path key={i} d={`M${-48 + i * 6 + dxE} ${-104 + i * 13} Q${dxE} ${-112 + i * 13 - 6 * e.surprise} ${48 - i * 6 + dxE} ${-104 + i * 13}`} fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.5 * Math.max(e.pain, e.surprise, e.concern * 0.6)} />
      ))}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 8 + dxE} ${-70} q${s * 3} ${10} ${s * 1} ${19}`} fill="none" stroke={SKIN_LO} strokeWidth={2.4} opacity={0.7 * Math.max(e.pain, 0.5 * e.concern)} />
      ))}

      {/* beard: soft dense base, a darker chin core, then individual hairs */}
      <g clipPath={`url(#${id}beardClip)`}>
        <g filter={`url(#${id}soft)`}>
          <path d={beardD} fill={HAIR} opacity={0.92} />
          <path d={mousD} fill={HAIR} opacity={0.92} />
          <path d={smoothPath(CHIN_CORE.map(([x, y]) => [x + dxM, y + e.mouthOpen * 14 * (y / 230)] as Pt))} fill="#0b0706" opacity={0.5} />
        </g>
        {BEARD_HAIRS.map((h, i) => (
          <line key={i} x1={h.x + dxM} y1={h.y} x2={h.x + dxM + h.dx} y2={h.y + h.dy} stroke={h.hi ? HAIR_HI : "#0b0706"} strokeWidth={1.3} opacity={h.o} strokeLinecap="round" />
        ))}
      </g>
      {/* faint stubble shadow on the cheeks above the beard line */}
      <g filter={`url(#${id}blur)`} opacity={0.14}>
        <path d={`M-122 0 C-116 60 -96 104 ${-60 + dxM} 124 L${60 + dxM} 124 C96 104 116 60 122 0`} fill="none" stroke={HAIR} strokeWidth={22} />
      </g>

      <g transform={`translate(0 ${ny})`}>
        <Brow s={-1} e={e} dx={dxE} />
        <Brow s={1} e={e} dx={dxE} />
        <Eye s={-1} e={e} night={n} pid={id} dx={dxE} />
        <Eye s={1} e={e} night={n} pid={id} dx={dxE} />
      </g>

      {/* nose: long straight bridge, rounded tip, alar wings */}
      <g transform={`translate(0 ${ny * 0.8})`}>
        <path d={`M${-8 + dxN * 0.5} -18 C${-12 + dxN * 0.7} 8 ${-16 + dxN} 26 ${-20 + dxN} 42`} fill="none" stroke={SKIN_LO} strokeWidth={4.5} opacity={0.32} strokeLinecap="round" />
        <ellipse cx={dxN} cy={48} rx={19} ry={13} fill={SKIN_HI} opacity={0.22} />
        <ellipse cx={dxN} cy={46} rx={16} ry={12} fill="#d4806f" opacity={0.14} />
        <ellipse cx={dxN - 4} cy={42} rx={5} ry={3} fill="#fff" opacity={0.16} />
        <path d={`M${-30 + dxN} 58 C${-32 + dxN} 42 ${-18 + dxN} 40 ${-13 + dxN} 54 M${30 + dxN} 58 C${32 + dxN} 42 ${18 + dxN} 40 ${13 + dxN} 54`} fill="none" stroke={SKIN_LO} strokeWidth={2.4} opacity={0.3} strokeLinecap="round" />
        <ellipse cx={-12 + dxN} cy={61} rx={6} ry={3.2} transform={`rotate(16 ${-12 + dxN} 61)`} fill="#3b1d14" opacity={0.42} />
        <ellipse cx={12 + dxN} cy={61} rx={6} ry={3.2} transform={`rotate(-16 ${12 + dxN} 61)`} fill="#3b1d14" opacity={0.42} />
        <path d={`M${-9 + dxN} 64 C${-4 + dxN} 70 ${4 + dxN} 70 ${9 + dxN} 64`} fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.45} />
      </g>
      {/* nasolabial folds */}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 30 + dxM} 58 C${s * 44 + dxM} 76 ${s * 50 + dxM} 94 ${s * (49 + 6 * e.smile) + dxM} ${114 - 8 * e.smile}`} fill="none" stroke={SKIN_LO} strokeWidth={2.2} opacity={fold * 0.32} strokeLinecap="round" />
      ))}
      <Mouth e={e} pid={id} dx={dxM} braces={braces} />

      {/* glasses */}
      <Glasses dx={dxE} night={n} pid={id} nod={nod} frame={frame} />

      {/* hair: coily mass with curl texture, sheen on the key side, dark hairline edge */}
      <g transform={`translate(${yaw * 8} 0)`}>
        <path d={smoothPath(HAIR_PTS)} fill={`url(#${id}hair)`} />
        {FUZZ.map((f, i) => (
          <circle key={i} cx={f[0]} cy={f[1]} r={f[2]} fill={HAIR} opacity={0.85} />
        ))}
        <g clipPath={`url(#${id}hairClip)`}>
          {CURLS.map((c, i) => (
            <path
              key={i}
              d={`M${c.x + c.rad} ${c.y} A${c.rad} ${c.rad} 0 1 1 ${c.x} ${c.y - c.rad}`}
              transform={`rotate(${c.a} ${c.x} ${c.y})`}
              fill="none"
              stroke={c.hi ? HAIR_HI : "#070504"}
              strokeWidth={1.2}
              opacity={c.o}
            />
          ))}
          <ellipse cx={keyRight ? 40 : -40} cy={-212} rx={84} ry={30} fill={n > 0.5 ? "#6a7fae" : "#6e5649"} opacity={0.22} filter={`url(#${id}blur)`} />
          <path d="M-124 -100 L-114 -140 L-86 -164 L-42 -174 L0 -176 L42 -174 L86 -164 L114 -140 L124 -100" fill="none" stroke="#050302" strokeWidth={7} opacity={0.5} filter={`url(#${id}soft)`} />
        </g>
      </g>

      {/* skin grain */}
      <g clipPath={`url(#${id}clip)`} opacity={0.35}>
        <rect x={-190} y={-290} width={380} height={610} filter={`url(#${id}grain)`} />
      </g>
      {/* lighting grade, clipped to skin + hair */}
      <g clipPath={`url(#${id}clip)`}>
        <rect x={-190} y={-290} width={380} height={610} fill={`url(#${id}moon)`} opacity={n} />
        <rect x={-190} y={-290} width={380} height={610} fill={`url(#${id}sun)`} opacity={1 - n} />
        <rect x={-190} y={-290} width={380} height={610} fill={`url(#${id}phone)`} opacity={light.phone ?? 0} />
      </g>
      {/* rim light on the key side */}
      <path
        d={keyRight ? "M122 -112 C136 -40 134 30 124 80 C114 118 100 142 82 160" : "M-122 -112 C-136 -40 -134 30 -124 80 C-114 118 -100 142 -82 160"}
        fill="none"
        stroke={n > 0.5 ? "#a9c8ff" : "#ffe1b8"}
        strokeWidth={4}
        opacity={0.5}
        strokeLinecap="round"
        filter={`url(#${id}blur)`}
      />
      {/* turtleneck collar */}
      {collar ? (
        <g>
          <path d="M-72 236 C-30 254 30 254 72 236 L84 300 L-84 300 Z" fill={collar} />
          <path d="M-72 236 C-30 254 30 254 72 236" fill="none" stroke="#000" strokeOpacity={0.25} strokeWidth={5} />
          {Array.from({ length: 13 }, (_, i) => -66 + i * 11).map((x) => (
            <line key={x} x1={x} y1={238} x2={x * 1.15} y2={298} stroke="#000" strokeOpacity={0.12} strokeWidth={2} />
          ))}
        </g>
      ) : null}
      {/* sweat beads */}
      {[[-100, -100], [-114, -62], [108, -92]].map(([x, y], i) => (
        <g key={i} opacity={light.sweat ?? 0}>
          <path d={`M${x} ${y - 9} C${x + 6} ${y} ${x + 6} ${y + 7} ${x} ${y + 7} C${x - 6} ${y + 7} ${x - 6} ${y} ${x} ${y - 9} Z`} fill="#cfe1ff" opacity={0.55} />
          <circle cx={x - 1.5} cy={y + 1} r={1.8} fill="#fff" />
        </g>
      ))}
    </g>
  );
};
