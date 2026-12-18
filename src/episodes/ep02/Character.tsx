import React from "react";
import { smoothPath } from "../../studio";
import type { Pt } from "../../studio";
import { clamp01, lerp, mix } from "./kit";

/**
 * Original character rig: a frontal, softly lit young man. All shapes are vector and every
 * feature is driven by expression parameters, so pain, relief, surprise and concern read
 * through brows, lids, mouth and cheek tension rather than through text.
 * Local units: head centre at (0,0), head ≈ 300 wide; chin at y≈196.
 */
export type Expr = {
  pain?: number; // knit brows, grimace, forehead lines
  squeeze?: number; // eyes squeezed shut (pain pulse)
  open?: number; // lid openness 0..1
  smile?: number;
  surprise?: number;
  concern?: number;
  mouthOpen?: number;
  gazeX?: number;
  gazeY?: number;
  blink?: number; // used by the Dt Sidi rig; the generic head ignores it
};

export type Light = {
  night: number; // 1 = moonlight from the left, 0 = warm morning sun from the right
  phone?: number; // cool phone glow from below
  sweat?: number;
};

const SKIN = "#c68b67";
const SKIN_HI = "#e2ae8a";
const SKIN_LO = "#8f5a42";
const HAIR = "#191311";
const LIP = "#a45e4f";

const FACE: Pt[] = [
  [-128, -98], [-140, -32], [-137, 30], [-126, 86], [-102, 140], [-64, 178], [-24, 196], [24, 196], [64, 178], [102, 140],
  [126, 86], [137, 30], [140, -32], [128, -98], [96, -152], [40, -174], [-40, -174], [-96, -152],
];
const HAIR_PTS: Pt[] = [
  [-146, -44], [-160, -112], [-136, -186], [-80, -230], [0, -244], [80, -230], [136, -186], [160, -112], [146, -44],
  [136, -70], [128, -112], [98, -132], [46, -124], [-6, -136], [-58, -122], [-108, -130], [-130, -104], [-138, -72],
];
const EAR = (s: number): Pt[] => [
  [s * 134, -44], [s * 152, -56], [s * 163, -34], [s * 162, 4], [s * 154, 36], [s * 140, 50], [s * 132, 30],
];

const Eye: React.FC<{ s: number; e: Required<Expr>; night: number; pid: string }> = ({ s, e, night, pid }) => {
  const ex = s * 60;
  const ey = -18;
  const w = 31;
  const open = clamp01(e.open * (1 - e.squeeze) + 0.3 * e.surprise);
  const hu = 15 * open;
  const hl = 8 * (1 - 0.45 * e.smile) * (1 - 0.3 * e.squeeze);
  const inner: Pt = [ex - s * w, ey + 1];
  const outer: Pt = [ex + s * w, ey - 3 + 2 * e.squeeze];
  const up = `M${inner[0]} ${inner[1]} C${ex - s * w * 0.45} ${ey - hu * 1.32} ${ex + s * w * 0.5} ${ey - hu * 1.3} ${outer[0]} ${outer[1]}`;
  const lo = `C${ex + s * w * 0.45} ${ey + hl * 1.15} ${ex - s * w * 0.5} ${ey + hl * 1.2} ${inner[0]} ${inner[1]}`;
  const id = `${pid}eye${s > 0 ? "R" : "L"}`;
  const ix = ex + e.gazeX * 9;
  const iy = ey - 1 + e.gazeY * 5;
  const lash = mix("#1a1210", "#0c0f18", night);
  return (
    <g>
      {open > 0.06 ? (
        <>
          <clipPath id={id}>
            <path d={`${up} ${lo} Z`} />
          </clipPath>
          <path d={`${up} ${lo} Z`} fill={mix("#efe7df", "#b9c3d6", night * 0.6)} />
          <g clipPath={`url(#${id})`}>
            <circle cx={ix} cy={iy} r={12.5} fill="#4a2c1d" />
            <circle cx={ix} cy={iy} r={12.5} fill="none" stroke="#24140d" strokeWidth={2} />
            <circle cx={ix} cy={iy} r={5.4} fill="#0d0806" />
            <circle cx={ix - 4} cy={iy - 4} r={2.6} fill="#fff" opacity={0.9} />
            {/* upper-lid shadow on the eyeball */}
            <path d={`${up} L${outer[0]} ${ey - hu * 0.2} L${inner[0]} ${ey - hu * 0.2} Z`} fill="#000" opacity={0.18} />
          </g>
          <path d={up} fill="none" stroke={lash} strokeWidth={3.6} strokeLinecap="round" />
          <path d={`M${outer[0]} ${outer[1]} q${s * 6} ${-4} ${s * 9} ${-6}`} fill="none" stroke={lash} strokeWidth={2.2} strokeLinecap="round" />
          {/* lid crease */}
          <path
            d={`M${inner[0] + s * 4} ${ey - hu * 1.25 - 6} C${ex - s * 12} ${ey - hu * 1.6 - 12} ${ex + s * 16} ${ey - hu * 1.55 - 12} ${outer[0] + s * 2} ${outer[1] - 9}`}
            fill="none"
            stroke={SKIN_LO}
            strokeWidth={2.2}
            opacity={0.55}
          />
          <path d={`M${outer[0]} ${outer[1]} ${lo}`} fill="none" stroke={SKIN_LO} strokeWidth={1.6} opacity={0.6} />
        </>
      ) : (
        // closed lid: relaxed curve, or a tight squeezed fold
        <path
          d={`M${inner[0]} ${inner[1]} C${ex - s * 12} ${ey + 8 - 14 * e.squeeze} ${ex + s * 14} ${ey + 8 - 14 * e.squeeze} ${outer[0]} ${outer[1]}`}
          fill="none"
          stroke={lash}
          strokeWidth={3.6}
          strokeLinecap="round"
        />
      )}
      {/* crow's feet when squeezing or smiling broadly */}
      {[0, 1, 2].map((i) => (
        <path
          key={i}
          d={`M${ex + s * (w + 6)} ${ey - 6 + i * 8} q${s * 10} ${-2 + i * 2} ${s * 17} ${-4 + i * 5}`}
          fill="none"
          stroke={SKIN_LO}
          strokeWidth={1.8}
          strokeLinecap="round"
          opacity={0.7 * Math.max(e.squeeze, 0.6 * e.smile)}
        />
      ))}
      {/* under-eye: tiredness at night */}
      <path d={`M${ex - 24} ${ey + 14} Q${ex} ${ey + 24} ${ex + 24} ${ey + 14}`} fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.18 + 0.25 * night} />
    </g>
  );
};

const Brow: React.FC<{ s: number; e: Required<Expr> }> = ({ s, e }) => {
  const iy = -58 - 11 * e.pain - 8 * e.concern - 12 * e.surprise - 3 * e.smile;
  const ix = 24 - 7 * e.pain - 5 * e.concern;
  const py = -72 + 1 * e.pain - 13 * e.surprise - 3 * e.smile;
  const oy = -61 + 7 * e.pain + 3 * e.concern - 9 * e.surprise;
  const top = `M${s * ix} ${iy} C${s * 45} ${py - 6} ${s * 75} ${py - 4} ${s * 98} ${oy}`;
  const bot = `C${s * 74} ${py + 8} ${s * 46} ${py + 9} ${s * ix} ${iy + 11}`;
  return <path d={`${top} ${bot} Z`} fill={HAIR} />;
};

const Mouth: React.FC<{ e: Required<Expr>; pid: string }> = ({ e, pid }) => {
  const cx = 43 + 11 * e.smile + 11 * e.pain - 4 * e.mouthOpen;
  const cy = 110 - 15 * e.smile + 6 * e.concern + 5 * e.pain;
  const up = 104 - 2 * e.smile + 1 * e.pain;
  const gap = 2 + 7 * e.pain + 20 * e.mouthOpen + 5 * e.smile;
  const lo = up + gap;
  const opening = `M${-cx} ${cy} C${-cx * 0.5} ${up + 1} ${cx * 0.5} ${up + 1} ${cx} ${cy} C${cx * 0.5} ${lo + 3} ${-cx * 0.5} ${lo + 3} ${-cx} ${cy} Z`;
  const upperLip = `M${-cx} ${cy} C${-cx * 0.6} ${up - 4} ${-20} ${95} ${-10} ${97} Q0 ${101} 10 ${97} C20 ${95} ${cx * 0.6} ${up - 4} ${cx} ${cy} C${cx * 0.5} ${up + 1} ${-cx * 0.5} ${up + 1} ${-cx} ${cy} Z`;
  const lowerLip = `M${cx} ${cy} C${cx * 0.5} ${lo + 3} ${-cx * 0.5} ${lo + 3} ${-cx} ${cy} C${-cx * 0.6} ${lo + 17} ${cx * 0.6} ${lo + 17} ${cx} ${cy} Z`;
  return (
    <g>
      <clipPath id={`${pid}mouth`}>
        <path d={opening} />
      </clipPath>
      <path d={opening} fill="#3a1511" />
      <g clipPath={`url(#${pid}mouth)`}>
        {/* upper teeth, and lower teeth when clenched in pain */}
        <rect x={-cx} y={up - 2} width={cx * 2} height={9 + 3 * e.smile} rx={3} fill="#f1ebe2" opacity={clamp01((gap - 3) / 4)} />
        <rect x={-cx} y={lo - 8} width={cx * 2} height={8} rx={3} fill="#e4ddd2" opacity={clamp01(e.pain * 1.5)} />
        {[-24, -8, 8, 24].map((x) => (
          <line key={x} x1={x} y1={up - 2} x2={x} y2={up + 8} stroke="#cfc6b8" strokeWidth={1} />
        ))}
      </g>
      <path d={upperLip} fill={LIP} />
      <path d={lowerLip} fill={mix(LIP, "#b87363", 0.5)} />
      <path d={`M${-cx * 0.4} ${lo + 8} Q0 ${lo + 12} ${cx * 0.4} ${lo + 8}`} fill="none" stroke="#fff" strokeOpacity={0.18} strokeWidth={3} strokeLinecap="round" />
      {/* corners */}
      <circle cx={-cx} cy={cy} r={2.2} fill={SKIN_LO} opacity={0.8} />
      <circle cx={cx} cy={cy} r={2.2} fill={SKIN_LO} opacity={0.8} />
    </g>
  );
};

export const Head: React.FC<{ expr: Expr; light: Light; id?: string }> = ({ expr, light, id = "h" }) => {
  const e: Required<Expr> = {
    pain: 0,
    squeeze: 0,
    open: 0.9,
    smile: 0,
    surprise: 0,
    concern: 0,
    mouthOpen: 0,
    gazeX: 0,
    gazeY: 0,
    blink: 0,
    ...expr,
  };
  const n = light.night;
  const face = smoothPath(FACE);
  const fold = 0.35 + 0.5 * Math.max(e.smile, e.pain);
  return (
    <g>
      <defs>
        <radialGradient id={`${id}skin`} cx="0.45" cy="0.42" r="0.62">
          <stop offset="0%" stopColor={SKIN_HI} />
          <stop offset="55%" stopColor={SKIN} />
          <stop offset="100%" stopColor={SKIN_LO} />
        </radialGradient>
        <linearGradient id={`${id}moon`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#9fc3ff" stopOpacity={0.55} />
          <stop offset="22%" stopColor="#6f8fc8" stopOpacity={0.12} />
          <stop offset="60%" stopColor="#0a1430" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#050a1c" stopOpacity={0.78} />
        </linearGradient>
        <linearGradient id={`${id}sun`} x1="0" y1="0" x2="1" y2="0.3">
          <stop offset="0%" stopColor="#ffd29a" stopOpacity={0.55} />
          <stop offset="35%" stopColor="#ffb37a" stopOpacity={0.12} />
          <stop offset="100%" stopColor="#3a1d10" stopOpacity={0.3} />
        </linearGradient>
        <radialGradient id={`${id}phone`} cx="0.5" cy="1" r="0.8">
          <stop offset="0%" stopColor="#bfe0ff" stopOpacity={0.45} />
          <stop offset="100%" stopColor="#bfe0ff" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={`${id}hair`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3b2a23" />
          <stop offset="60%" stopColor={HAIR} />
        </linearGradient>
        <filter id={`${id}blur`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={9} />
        </filter>
        <clipPath id={`${id}clip`}>
          <path d={face} />
          <path d={smoothPath(EAR(-1))} />
          <path d={smoothPath(EAR(1))} />
          <path d="M-62 140 L62 140 L74 300 L-74 300 Z" />
        </clipPath>
      </defs>

      {/* neck */}
      <path d="M-60 120 C-58 190 -64 240 -78 300 L78 300 C64 240 58 190 60 120 Z" fill={SKIN} />
      <path d="M-60 150 C-20 205 20 205 60 150 L62 196 C20 236 -20 236 -62 196 Z" fill={SKIN_LO} opacity={0.55} />
      {/* ears */}
      {[-1, 1].map((s) => (
        <g key={s}>
          <path d={smoothPath(EAR(s))} fill={SKIN} />
          <path d={`M${s * 142} ${-30} C${s * 154} ${-36} ${s * 156} ${10} ${s * 144} ${30}`} fill="none" stroke={SKIN_LO} strokeWidth={4} opacity={0.6} />
        </g>
      ))}
      {/* face */}
      <path d={face} fill={`url(#${id}skin)`} />
      {/* soft facial modelling: sockets, cheekbones, temples, cheeks (blurred, no visible edges) */}
      <g filter={`url(#${id}blur)`}>
        <ellipse cx={-60} cy={-20} rx={44} ry={26} fill={SKIN_LO} opacity={0.28 + 0.12 * n} />
        <ellipse cx={60} cy={-20} rx={44} ry={26} fill={SKIN_LO} opacity={0.28 + 0.12 * n} />
        <ellipse cx={-112} cy={50} rx={30} ry={56} fill={SKIN_LO} opacity={0.3} />
        <ellipse cx={112} cy={50} rx={30} ry={56} fill={SKIN_LO} opacity={0.3} />
        <ellipse cx={-118} cy={-70} rx={22} ry={34} fill={SKIN_LO} opacity={0.25} />
        <ellipse cx={118} cy={-70} rx={22} ry={34} fill={SKIN_LO} opacity={0.25} />
        <ellipse cx={-68} cy={58} rx={28} ry={16} fill="#d47a66" opacity={0.12 + 0.12 * e.smile} />
        <ellipse cx={68} cy={58} rx={28} ry={16} fill="#d47a66" opacity={0.12 + 0.12 * e.smile} />
        <ellipse cx={0} cy={-118} rx={70} ry={30} fill={SKIN_HI} opacity={0.28} />
        <path d="M-6 -24 L-14 40" stroke={SKIN_HI} strokeWidth={10} opacity={0.35} />
        <ellipse cx={0} cy={138} rx={44} ry={10} fill={SKIN_LO} opacity={0.35} />
      </g>
      {/* stubble shadow along jaw and upper lip */}
      <path
        d="M-128 70 C-118 130 -70 192 0 200 C70 192 118 130 128 70 C112 120 74 160 36 168 C20 150 -20 150 -36 168 C-74 160 -112 120 -128 70 Z"
        fill="#3d2820"
        opacity={0.34}
      />
      <path d="M-40 90 C-20 82 20 82 40 90 L36 98 C14 92 -14 92 -36 98 Z" fill="#3d2820" opacity={0.3} />
      {/* forehead lines and the knit between the brows (pain / concern) */}
      {[0, 1].map((i) => (
        <path key={i} d={`M${-50 + i * 6} ${-108 + i * 14} Q0 ${-116 + i * 14 - 6 * e.surprise} ${50 - i * 6} ${-108 + i * 14}`} fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.5 * Math.max(e.pain, e.surprise, e.concern * 0.6)} />
      ))}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 9} ${-74} q${s * 3} ${10} ${s * 1} ${20}`} fill="none" stroke={SKIN_LO} strokeWidth={2.4} opacity={0.7 * Math.max(e.pain, 0.5 * e.concern)} />
      ))}
      <Brow s={-1} e={e} />
      <Brow s={1} e={e} />
      <Eye s={-1} e={e} night={n} pid={id} />
      <Eye s={1} e={e} night={n} pid={id} />
      {/* nose */}
      <path d="M-6 -16 C-10 10 -16 30 -22 46" fill="none" stroke={SKIN_LO} strokeWidth={5} opacity={0.35} strokeLinecap="round" />
      <ellipse cx={2} cy={40} rx={17} ry={13} fill={SKIN_HI} opacity={0.45} />
      <path d="M-28 54 C-26 42 -16 44 -12 56 M28 54 C26 42 16 44 12 56" fill="none" stroke={SKIN_LO} strokeWidth={2.4} opacity={0.4} strokeLinecap="round" />
      <ellipse cx={-11} cy={61} rx={5.5} ry={3} transform="rotate(18 -11 61)" fill="#4a2519" opacity={0.6} />
      <ellipse cx={11} cy={61} rx={5.5} ry={3} transform="rotate(-18 11 61)" fill="#4a2519" opacity={0.6} />
      <ellipse cx={0} cy={56} rx={16} ry={6} fill={SKIN_LO} opacity={0.25} />
      <path d="M-8 64 C-4 76 4 76 8 64" fill="none" stroke={SKIN_LO} strokeWidth={2} opacity={0.4} />
      {/* nasolabial folds */}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 30} ${56} C${s * 46} ${76} ${s * 52} ${96} ${s * (50 + 6 * e.smile)} ${116 - 8 * e.smile}`} fill="none" stroke={SKIN_LO} strokeWidth={2.6} opacity={fold * 0.6} strokeLinecap="round" />
      ))}
      <Mouth e={e} pid={id} />
      {/* chin highlight */}
      <ellipse cx={0} cy={168} rx={26} ry={12} fill={SKIN_HI} opacity={0.18} />

      {/* lighting, clipped to skin */}
      <g clipPath={`url(#${id}clip)`}>
        <rect x={-180} y={-260} width={360} height={580} fill={`url(#${id}moon)`} opacity={n} />
        <rect x={-180} y={-260} width={360} height={580} fill={`url(#${id}sun)`} opacity={1 - n} />
        <rect x={-180} y={-260} width={360} height={580} fill={`url(#${id}phone)`} opacity={light.phone ?? 0} />
      </g>

      {/* rim light on the lit side (left: window/moon) */}
      <path d="M-128 -98 C-142 -30 -140 40 -126 86 C-116 118 -100 142 -84 158" fill="none" stroke={n > 0.5 ? "#a9c8ff" : "#ffe1b8"} strokeWidth={4} opacity={0.55} strokeLinecap="round" filter={`url(#${id}blur)`} />
      {/* hair over the forehead */}
      <path d={smoothPath(HAIR_PTS)} fill={`url(#${id}hair)`} />
      {[-110, -80, -50, -20, 10, 40, 70, 100].map((x, i) => (
        <path key={i} d={`M${x} ${-128 + (i % 2) * 6} C${x + 6} ${-170} ${x + 14} ${-200 + Math.abs(x) * 0.2} ${x + 22} ${-222 + Math.abs(x) * 0.35}`} fill="none" stroke={n > 0.5 ? "#4a5a80" : "#5a4436"} strokeWidth={2} opacity={0.18 + 0.08 * (i % 3)} strokeLinecap="round" />
      ))}
      <path d="M-120 -170 C-80 -214 -20 -226 30 -222" fill="none" stroke={n > 0.5 ? "#7f9fd6" : "#8a6a55"} strokeWidth={5} opacity={0.35} strokeLinecap="round" />
      {/* sweat beads */}
      {[[-104, -96], [-118, -60], [112, -88]].map(([x, y], i) => (
        <g key={i} opacity={light.sweat ?? 0}>
          <path d={`M${x} ${y - 9} C${x + 6} ${y} ${x + 6} ${y + 7} ${x} ${y + 7} C${x - 6} ${y + 7} ${x - 6} ${y} ${x} ${y - 9} Z`} fill="#cfe1ff" opacity={0.55} />
          <circle cx={x - 1.5} cy={y + 1} r={1.8} fill="#fff" />
        </g>
      ))}
    </g>
  );
};

/** A right hand seen from the back, fingers together and slightly curved. Origin at the wrist. */
const HAND_PTS: Pt[] = [
  [-36, 0], [-42, -60], [-58, -84], [-74, -108], [-76, -124], [-64, -124], [-48, -106], [-38, -116], [-34, -160], [-30, -188],
  [-22, -196], [-14, -190], [-10, -204], [-1, -212], [9, -206], [12, -198], [19, -202], [28, -196], [31, -186], [38, -176],
  [46, -168], [50, -156], [46, -120], [44, -70], [38, 0],
];
export const Hand: React.FC<{ night: number; press?: number }> = ({ night, press = 0 }) => {
  const c = mix(SKIN, "#5b6b8f", night * 0.45);
  const lo = mix(SKIN_LO, "#2a3450", night * 0.5);
  const hi = mix(SKIN_HI, "#8ea6d6", night * 0.4);
  return (
    <g transform={`scale(${1 - 0.03 * press} ${1 - 0.05 * press})`}>
      <path d={smoothPath(HAND_PTS)} fill={c} />
      {/* finger separations */}
      {[[-14, -112, -16, -186], [10, -114, 10, -196], [32, -112, 34, -180]].map(([x1, y1, x2, y2], i) => (
        <path key={i} d={`M${x1} ${y1} Q${x1 + 2} ${(y1 + y2) / 2} ${x2} ${y2}`} fill="none" stroke={lo} strokeWidth={2.4} opacity={0.6} strokeLinecap="round" />
      ))}
      {/* knuckles + tendons */}
      <path d="M-32 -112 Q4 -122 44 -112" fill="none" stroke={lo} strokeWidth={2} opacity={0.35} />
      <path d="M-20 -20 L-24 -100 M2 -20 L0 -104 M22 -20 L26 -100" stroke={hi} strokeWidth={3} opacity={0.25} />
      {/* thumb shading + side shadow */}
      <path d="M-42 -60 C-56 -84 -70 -104 -74 -120" fill="none" stroke={lo} strokeWidth={3} opacity={0.45} />
      <path d="M38 0 C44 -70 46 -120 50 -156 L40 -160 C36 -120 32 -60 26 0 Z" fill={lo} opacity={0.35} />
      {/* nails */}
      {[[-24, -186], [0, -202], [21, -192], [40, -164]].map(([x, y], i) => (
        <ellipse key={i} cx={x} cy={y + 6} rx={6} ry={8} fill={hi} opacity={0.45} />
      ))}
    </g>
  );
};

/** Long pajama/shirt sleeve between two points (shoulder side → wrist), with a cuff. */
export const Sleeve: React.FC<{ from: Pt; to: Pt; w0: number; w1: number; color: string }> = ({ from, to, w0, w1, color }) => {
  const a = Math.atan2(to[1] - from[1], to[0] - from[0]) + Math.PI / 2;
  const [cx, cy] = [Math.cos(a), Math.sin(a)];
  const p = (q: Pt, w: number, s: number): string => `${q[0] + cx * w * s} ${q[1] + cy * w * s}`;
  return (
    <g>
      <path d={`M${p(from, w0, -1)} L${p(to, w1, -1)} L${p(to, w1, 1)} L${p(from, w0, 1)} Z`} fill={color} />
      <path d={`M${p(from, w0 * 0.6, 1)} L${p(to, w1 * 0.6, 1)}`} stroke="#000" strokeOpacity={0.22} strokeWidth={w1 * 0.5} strokeLinecap="round" />
      <path d={`M${p(to, w1 + 2, -1)} L${p(to, w1 + 2, 1)}`} stroke={mix(color, "#000", 0.35)} strokeWidth={14} />
    </g>
  );
};

/** Torso in a T-shirt (local origin at the base of the neck). */
export const Torso: React.FC<{ night: number; id?: string }> = ({ night, id = "t" }) => {
  const shirt = mix("#3e4a5c", "#1c2333", night);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}shirt`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={mix(shirt, "#6a7890", 0.35)} />
          <stop offset="100%" stopColor={mix(shirt, "#05070c", 0.5)} />
        </linearGradient>
      </defs>
      <path d="M-80 0 C-170 10 -250 40 -280 110 L-300 640 L300 640 L280 110 C250 40 170 10 80 0 C50 40 -50 40 -80 0 Z" fill={`url(#${id}shirt)`} />
      <path d="M-80 0 C-50 44 50 44 80 0" fill="none" stroke={mix(shirt, "#000", 0.4)} strokeWidth={10} />
      <path d="M-200 90 C-190 200 -200 300 -210 420" fill="none" stroke="#000" strokeOpacity={0.18} strokeWidth={6} />
      <path d="M200 90 C190 200 200 300 210 420" fill="none" stroke="#000" strokeOpacity={0.18} strokeWidth={6} />
    </g>
  );
};

export { lerp };
