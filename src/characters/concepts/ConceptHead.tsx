import React from "react";
import { mix, rng } from "../dtsidi/palette";

/**
 * Dt Sidi character — concept round 2 (three art directions, one shared rig).
 *
 * The owner rejected the "sculpted light" rig (noise-lit height map): too harsh, too much muscle,
 * uncanny. This rig starts over with a feature-animation approach:
 * - volume comes from large, very soft painted light and shadow shapes (blurred), never from noise;
 * - restrained features: no wrinkles, soft nasolabial hint only when smiling;
 * - stylised but adult proportions taken from the owner's photos: long oval face, short dense curly
 *   hair with a neat squared hairline, thin straight brows, broad soft nose, full lips, short neat
 *   beard along the jaw joined by a thin moustache, thin dark rounded-square glasses, braces;
 * - skin re-sampled lighter and warmer than the rejected rig (light-medium warm brown).
 *
 * The three concepts only differ by the `ConceptStyle` numbers and colours below.
 */

export type ConceptStyle = {
  key: "A" | "B" | "C";
  // proportions (head units: face ≈ 270 wide, forehead top −215, chin ≈ 210)
  cheekW: number;
  jawW: number;
  jawY: number;
  chinY: number;
  chinW: number;
  topY: number;
  eyeY: number;
  eyeX: number;
  eyeW: number;
  eyeH: number;
  iris: number;
  browY: number;
  browT: number;
  noseY: number;
  noseW: number;
  mouthY: number;
  mouthW: number;
  lipUp: number;
  lipLo: number;
  hairlineY: number;
  hairVol: number;
  curlR: number;
  curlN: number;
  curlOp: number;
  // look
  skin: string;
  skinHi: string;
  skinLo: string;
  blush: string;
  rim: string;
  rimOp: number;
  hair: string;
  hairHi: string;
  beardOp: number;
  lip: string;
  lipHi: string;
  irisCol: string;
  soft: number; // blur scale of the painted shading
  contrast: number; // strength of the shadow side
  frame: string;
  frameW: number;
  lensW: number;
  lensH: number;
  lensR: number;
  edgeFuzz: number; // displacement of hair/beard silhouettes
  lash: number; // upper lash-line weight
};

export type ConceptExpr = { smile?: number; pain?: number; blink?: number; gazeX?: number; gazeY?: number };

const fP = (x: number, y: number) => `${x.toFixed(1)} ${y.toFixed(1)}`;

const facePath = (s: ConceptStyle) => {
  const { cheekW: c, jawW: j, jawY, chinY, chinW, topY } = s;
  return `M 0 ${topY} C ${fP(c * 0.62, topY)}, ${fP(c, topY + 45)}, ${fP(c, topY + 125)}
    C ${fP(c + 2, -10)}, ${fP(j + 8, jawY - 50)}, ${fP(j, jawY)}
    C ${fP(j - 16, jawY + 62)}, ${fP(chinW + 30, chinY)}, ${fP(0, chinY)}
    C ${fP(-chinW - 30, chinY)}, ${fP(-j + 16, jawY + 62)}, ${fP(-j, jawY)}
    C ${fP(-j - 8, jawY - 50)}, ${fP(-c - 2, -10)}, ${fP(-c, topY + 125)}
    C ${fP(-c, topY + 45)}, ${fP(-c * 0.62, topY)}, 0 ${topY} Z`;
};

const hairPath = (s: ConceptStyle) => {
  const c = s.cheekW;
  const { topY, hairVol: v, hairlineY: h, eyeY } = s;
  return `M ${fP(-(c + 6), eyeY - 12)} C ${fP(-(c + 10), topY - 10)}, ${fP(-c * 0.62, topY - v)}, ${fP(0, topY - v)}
    C ${fP(c * 0.62, topY - v)}, ${fP(c + 10, topY - 10)}, ${fP(c + 6, eyeY - 12)}
    L ${fP(c + 1, eyeY + 22)} L ${fP(c - 9, eyeY + 22)} L ${fP(c - 11, h + 48)}
    C ${fP(c - 30, h + 6)}, ${fP(c * 0.45, h - 6)}, ${fP(0, h - 3)}
    C ${fP(-c * 0.45, h - 6)}, ${fP(-(c - 30), h + 6)}, ${fP(-(c - 11), h + 48)}
    L ${fP(-(c - 9), eyeY + 22)} L ${fP(-(c + 1), eyeY + 22)} Z`;
};

/** Beard region: everything below the cheek line, minus the mouth. Clipped to an inflated face. */
const beardPath = (s: ConceptStyle, cl: [number, number], cr: [number, number], loY: number) => {
  const c = s.cheekW;
  const top = s.eyeY + 26;
  const my = s.mouthY;
  const n = s.noseY;
  return `M ${fP(-(c + 50), top)} L ${fP(-(c - 6), top)}
    C ${fP(-(c - 10), n - 10)}, ${fP(-(c - 22), my - 4)}, ${fP(-(c - 44), my + 10)}
    C ${fP(cl[0] - 28, cl[1] + 4)}, ${fP(cl[0] - 10, cl[1] - 4)}, ${fP(cl[0] - 2, cl[1] + 6)}
    C ${fP(cl[0] + 2, cl[1] + 14)}, ${fP(cl[0] * 0.6, loY + 10)}, ${fP(cl[0] * 0.35, loY + 11)}
    Q ${fP(0, loY + 16)} ${fP(cr[0] * 0.35, loY + 11)}
    C ${fP(cr[0] * 0.6, loY + 10)}, ${fP(cr[0] - 2, cr[1] + 14)}, ${fP(cr[0] + 2, cr[1] + 6)}
    C ${fP(cr[0] + 10, cr[1] - 4)}, ${fP(cr[0] + 28, cr[1] + 4)}, ${fP(c - 44, my + 10)}
    C ${fP(c - 22, my - 4)}, ${fP(c - 10, n - 10)}, ${fP(c - 6, top)}
    L ${fP(c + 50, top)} L ${fP(c + 50, 420)} L ${fP(-(c + 50), 420)} Z`;
};

const rrect = (cx: number, cy: number, w: number, h: number, r: number) =>
  `M ${fP(cx - w + r, cy - h)} H ${(cx + w - r).toFixed(1)} Q ${fP(cx + w, cy - h)} ${fP(cx + w, cy - h + r)}
   V ${(cy + h - r * 1.2).toFixed(1)} Q ${fP(cx + w, cy + h)} ${fP(cx + w - r * 1.3, cy + h)}
   H ${(cx - w + r * 1.3).toFixed(1)} Q ${fP(cx - w, cy + h)} ${fP(cx - w, cy + h - r * 1.2)}
   V ${(cy - h + r).toFixed(1)} Q ${fP(cx - w, cy - h)} ${fP(cx - w + r, cy - h)} Z`;

export const ConceptHead: React.FC<{ s: ConceptStyle; expr?: ConceptExpr; id: string; tilt?: number }> = ({ s, expr = {}, id, tilt = 0 }) => {
  const smile = expr.smile ?? 0;
  const pain = expr.pain ?? 0;
  const blink = expr.blink ?? 0;
  const gx = expr.gazeX ?? 0;
  const gy = expr.gazeY ?? 0;
  const u = (k: string) => `${id}-${k}`;
  const face = facePath(s);
  const sf = s.soft;

  // mouth
  const my = s.mouthY;
  const mw = s.mouthW;
  const cl: [number, number] = [-mw - 6 * smile - 2 * pain, my - 11 * smile + 3 * pain];
  const cr: [number, number] = [mw + 6 * smile + 3 * pain, my - 11 * smile + 7 * pain];
  const gap = 2 + 15 * smile + 6 * pain;
  const upMid = my - gap * 0.18 - 1.5 * smile;
  const loMid = my + gap * 0.95;
  const mouthOpen = `M ${fP(...cl)} C ${fP(-mw * 0.45, upMid)}, ${fP(mw * 0.45, upMid)}, ${fP(...cr)}
    C ${fP(mw * 0.45, loMid)}, ${fP(-mw * 0.45, loMid)}, ${fP(...cl)} Z`;
  const lu = s.lipUp;
  const upperLip = `M ${fP(...cl)} C ${fP(-mw * 0.62, my - lu * 0.72 - 3 * smile)}, ${fP(-14, my - lu - 2)}, ${fP(0, my - lu + 2.5)}
    C ${fP(14, my - lu - 2)}, ${fP(mw * 0.62, my - lu * 0.72 - 3 * smile)}, ${fP(...cr)}
    C ${fP(mw * 0.45, upMid)}, ${fP(-mw * 0.45, upMid)}, ${fP(...cl)} Z`;
  const loBot = loMid + s.lipLo;
  const lowerLip = `M ${fP(...cr)} C ${fP(mw * 0.6, loBot + 2)}, ${fP(-mw * 0.6, loBot + 2)}, ${fP(...cl)}
    C ${fP(-mw * 0.45, loMid)}, ${fP(mw * 0.45, loMid)}, ${fP(...cr)} Z`;

  // eyes
  const eye = (sx: number) => {
    const cx = sx * s.eyeX;
    const side = sx > 0 ? 1 : 0; // screen-right side takes a little more of the ache
    const open = Math.max(0.06, 1 - blink) * (1 - (0.3 + 0.12 * side) * pain) * (1 - 0.1 * smile);
    const upY = s.eyeY - s.eyeH * open;
    const loY = s.eyeY + s.eyeH * 0.5 * (1 - 0.5 * smile - 0.25 * pain) * Math.max(0.35, 1 - blink * 0.4);
    const L = [cx - sx * s.eyeW, s.eyeY + 3] as const;
    const R = [cx + sx * s.eyeW, s.eyeY - 1] as const;
    const upC1 = [cx - sx * s.eyeW * 0.5, s.eyeY - (s.eyeY - upY) / 0.75] as const;
    const upC2 = [cx + sx * s.eyeW * 0.42, s.eyeY - (s.eyeY - upY) / 0.75 - 2] as const;
    const loC1 = [cx + sx * s.eyeW * 0.45, loY + (loY - s.eyeY) * 0.35] as const;
    const loC2 = [cx - sx * s.eyeW * 0.5, loY + (loY - s.eyeY) * 0.35] as const;
    const shape = `M ${fP(...L)} C ${fP(...upC1)}, ${fP(...upC2)}, ${fP(...R)} C ${fP(...loC1)}, ${fP(...loC2)}, ${fP(...L)} Z`;
    const upper = `M ${fP(...L)} C ${fP(...upC1)}, ${fP(...upC2)}, ${fP(...R)}`;
    const lower = `M ${fP(...R)} C ${fP(...loC1)}, ${fP(...loC2)}, ${fP(...L)}`;
    const ix = cx + gx * s.eyeW * 0.35;
    const iy = s.eyeY + 1 + gy * 4;
    const k = `e${sx > 0 ? "r" : "l"}`;
    return (
      <g key={k}>
        <clipPath id={u(k)}>
          <path d={shape} />
        </clipPath>
        <path d={shape} fill="#f2ebe4" />
        <g clipPath={`url(#${u(k)})`}>
          <circle cx={ix} cy={iy} r={s.iris} fill={`url(#${u("iris")})`} />
          <circle cx={ix} cy={iy} r={s.iris * 0.46} fill="#100a08" />
          <circle cx={ix - s.iris * 0.34} cy={iy - s.iris * 0.38} r={s.iris * 0.26} fill="#fff" opacity={0.95} />
          <circle cx={ix + s.iris * 0.4} cy={iy + s.iris * 0.3} r={s.iris * 0.1} fill="#fff" opacity={0.7} />
          {/* upper-lid shadow falling on the eyeball */}
          <path d={upper} stroke="#4a2a20" strokeWidth={s.eyeH * 0.9} fill="none" opacity={0.45} filter={`url(#${u("b3")})`} />
        </g>
        {/* lash line: heavier toward the outer corner */}
        <path d={upper} stroke="#1c120e" strokeWidth={s.lash} fill="none" strokeLinecap="round" />
        <path d={`M ${fP(upC2[0], upC2[1] + (s.eyeY - upC2[1]) * 0.25)} Q ${fP(R[0] + sx * 2, R[1] - 3)} ${fP(R[0] + sx * 6, R[1] - 5)}`} stroke="#1c120e" strokeWidth={s.lash * 0.9} fill="none" strokeLinecap="round" />
        <path d={lower} stroke={s.skinLo} strokeWidth={1.6} fill="none" opacity={0.45} />
        {/* lid crease */}
        <path
          d={`M ${fP(cx - sx * s.eyeW * 0.8, s.eyeY - s.eyeH * 0.9)} Q ${fP(cx, upY - s.eyeH * 0.85 - 3)} ${fP(cx + sx * s.eyeW * 0.85, s.eyeY - s.eyeH * 0.7)}`}
          stroke={s.skinLo}
          strokeWidth={2}
          fill="none"
          opacity={0.38 * (1 - blink * 0.6)}
          filter={`url(#${u("b1")})`}
        />
      </g>
    );
  };

  const brow = (sx: number) => {
    const cx = sx * s.eyeX;
    const inUp = 7 * pain + 3 * smile;
    const y = s.browY - 2 * smile;
    const i = [cx - sx * s.eyeW * 1.0 + sx * 3 * pain, y + 4 - inUp] as const;
    const pk = [cx + sx * s.eyeW * 0.35, y - 4 - 1.5 * smile + 2 * pain] as const;
    const o = [cx + sx * s.eyeW * 1.15, y + 5 + pain] as const;
    const t = s.browT;
    const d = `M ${fP(i[0], i[1] - t * 0.5)} Q ${fP(pk[0], pk[1] - t * 0.7)} ${fP(o[0], o[1])}
      Q ${fP(pk[0], pk[1] + t * 0.45)} ${fP(i[0], i[1] + t * 0.55)} Z`;
    return <path key={`b${sx}`} d={d} fill={s.hair} filter={`url(#${u("fuzzS")})`} />;
  };

  // deterministic curls
  const curls = React.useMemo(() => {
    const r = rng(s.key.charCodeAt(0) * 97);
    const out: { x: number; y: number; r: number }[] = [];
    for (let k = 0; k < s.curlN; k++) {
      const a = r() * Math.PI * 2;
      const rr = Math.sqrt(r());
      out.push({ x: Math.cos(a) * rr * (s.cheekW + 20), y: s.topY - s.hairVol * 0.2 + Math.sin(a) * rr * 120 - 20, r: s.curlR * (0.7 + 0.6 * r()) });
    }
    return out;
  }, [s.key, s.curlN, s.curlR, s.cheekW, s.topY, s.hairVol]);

  const nW = s.noseW;
  const nY = s.noseY;
  const lens = (sx: number) => rrect(sx * s.eyeX, s.eyeY + 3, s.lensW, s.lensH, s.lensR);
  const bridgeY = s.eyeY - s.lensH * 0.45;
  const lx = s.eyeX - s.lensW;

  return (
    <g transform={`rotate(${tilt} 0 200)`}>
      <defs>
        <filter id={u("b1")} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={1.2 * sf} /></filter>
        <filter id={u("b3")} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={3 * sf} /></filter>
        <filter id={u("b8")} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={8 * sf} /></filter>
        <filter id={u("b16")} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={16 * sf} /></filter>
        <filter id={u("b28")} x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation={28 * sf} /></filter>
        <filter id={u("fuzz")} x="-20%" y="-20%" width="140%" height="140%">
          <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves={2} seed={4} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale={s.edgeFuzz} xChannelSelector="R" yChannelSelector="G" result="d" />
          <feGaussianBlur in="d" stdDeviation={1.1} />
        </filter>
        <filter id={u("fuzzS")} x="-20%" y="-50%" width="140%" height="200%">
          <feTurbulence type="fractalNoise" baseFrequency="0.35 0.12" numOctaves={1} seed={2} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale={s.edgeFuzz * 0.4} xChannelSelector="R" yChannelSelector="G" result="d" />
          <feGaussianBlur in="d" stdDeviation={0.7} />
        </filter>
        <radialGradient id={u("skin")} gradientUnits="userSpaceOnUse" cx={-45} cy={-70} r={300}>
          <stop offset="0" stopColor={s.skinHi} />
          <stop offset="0.42" stopColor={s.skin} />
          <stop offset="0.82" stopColor={mix(s.skin, s.skinLo, 0.55)} />
          <stop offset="1" stopColor={s.skinLo} />
        </radialGradient>
        <radialGradient id={u("iris")}>
          <stop offset="0" stopColor={mix(s.irisCol, "#c9925a", 0.5)} />
          <stop offset="0.7" stopColor={s.irisCol} />
          <stop offset="1" stopColor="#1a0f0a" />
        </radialGradient>
        <linearGradient id={u("rimG")} x1="0" x2="1" y1="0" y2="0">
          <stop offset="0.55" stopColor={s.rim} stopOpacity={0} />
          <stop offset="1" stopColor={s.rim} stopOpacity={1} />
        </linearGradient>
        <linearGradient id={u("hairG")} gradientUnits="userSpaceOnUse" x1={-120} y1={s.topY - 60} x2={120} y2={s.eyeY}>
          <stop offset="0" stopColor={mix(s.hair, s.hairHi, 0.55)} />
          <stop offset="1" stopColor={s.hair} />
        </linearGradient>
        <radialGradient id={u("curl")} cx="0.35" cy="0.3" r="0.75">
          <stop offset="0" stopColor={s.hairHi} />
          <stop offset="0.6" stopColor={mix(s.hair, s.hairHi, 0.3)} />
          <stop offset="1" stopColor={s.hair} stopOpacity={0} />
        </radialGradient>
        <linearGradient id={u("beardG")} gradientUnits="userSpaceOnUse" x1={-130} y1={0} x2={130} y2={200}>
          <stop offset="0" stopColor={mix(s.hair, s.hairHi, 0.22)} />
          <stop offset="1" stopColor={s.hair} />
        </linearGradient>
        <linearGradient id={u("neck")} x1="0" x2="1">
          <stop offset="0" stopColor={mix(s.skin, s.skinLo, 0.35)} />
          <stop offset="0.6" stopColor={mix(s.skin, s.skinLo, 0.55)} />
          <stop offset="1" stopColor={s.skinLo} />
        </linearGradient>
        <clipPath id={u("face")}>
          <path d={face} />
        </clipPath>
        <clipPath id={u("faceX")}>
          <path d={face} transform="translate(0 5) scale(1.045)" />
        </clipPath>
        <clipPath id={u("hair")}>
          <path d={hairPath(s)} />
        </clipPath>
      </defs>

      {/* neck */}
      <clipPath id={u("neckC")}>
        <path d={`M -84 120 C -86 180, -88 220, -96 280 L 96 280 C 88 220, 86 180, 84 120 Z`} />
      </clipPath>
      <path d={`M -84 120 C -86 180, -88 220, -96 280 L 96 280 C 88 220, 86 180, 84 120 Z`} fill={`url(#${u("neck")})`} />
      <ellipse cx={8} cy={s.chinY + 8} rx={95} ry={30} fill={s.skinLo} opacity={0.8} filter={`url(#${u("b8")})`} clipPath={`url(#${u("neckC")})`} />

      {/* ears */}
      {[-1, 1].map((sx) => (
        <g key={`ear${sx}`}>
          <ellipse cx={sx * (s.cheekW + 4)} cy={s.eyeY + 22} rx={19} ry={39} fill={sx < 0 ? s.skin : mix(s.skin, s.skinLo, 0.35)} />
          <path d={`M ${fP(sx * (s.cheekW + 12), s.eyeY - 4)} Q ${fP(sx * (s.cheekW + 20), s.eyeY + 22)} ${fP(sx * (s.cheekW + 8), s.eyeY + 48)}`} stroke={s.skinLo} strokeWidth={5} fill="none" opacity={0.55} filter={`url(#${u("b1")})`} />
          <ellipse cx={sx * (s.cheekW + 8)} cy={s.eyeY + 22} rx={9} ry={22} fill={s.blush} opacity={0.25} filter={`url(#${u("b3")})`} />
        </g>
      ))}

      {/* face: painted volume */}
      <path d={face} fill={`url(#${u("skin")})`} />
      <g clipPath={`url(#${u("face")})`}>
        {/* shadow side (key light from upper left) */}
        <ellipse cx={s.cheekW * 0.95} cy={20} rx={70} ry={230} fill={s.skinLo} opacity={0.42 * s.contrast} filter={`url(#${u("b28")})`} />
        {/* forehead and cheekbone light */}
        <ellipse cx={-30} cy={s.topY + 100} rx={80} ry={42} fill={s.skinHi} opacity={0.45} filter={`url(#${u("b16")})`} />
        <ellipse cx={-s.eyeX - 6} cy={s.eyeY + 52 - 4 * smile} rx={42} ry={24} fill={s.skinHi} opacity={0.4 + 0.15 * smile} filter={`url(#${u("b16")})`} />
        <ellipse cx={s.eyeX + 6} cy={s.eyeY + 52 - 4 * smile} rx={36} ry={20} fill={s.skinHi} opacity={0.15 + 0.1 * smile} filter={`url(#${u("b16")})`} />
        {/* eye sockets */}
        {[-1, 1].map((sx) => (
          <ellipse key={`so${sx}`} cx={sx * s.eyeX + sx * 4} cy={s.eyeY - 6} rx={s.eyeW * 1.45} ry={s.eyeH * 2.1} fill={s.skinLo} opacity={sx > 0 ? 0.3 : 0.22} filter={`url(#${u("b8")})`} />
        ))}
        {/* warmth */}
        {[-1, 1].map((sx) => (
          <ellipse key={`bl${sx}`} cx={sx * (s.eyeX + 8)} cy={s.eyeY + 62 - 5 * smile} rx={34} ry={20} fill={s.blush} opacity={0.2} filter={`url(#${u("b16")})`} />
        ))}
        <ellipse cx={0} cy={nY - 4} rx={nW * 0.9} ry={22} fill={s.blush} opacity={0.18} filter={`url(#${u("b8")})`} />
        {/* hairline occlusion */}
        <path d={hairPath(s)} fill="none" stroke={s.skinLo} strokeWidth={16} opacity={0.4} filter={`url(#${u("b8")})`} transform="translate(0 6)" />
        {/* smile: cheeks round up, gentle fold */}
        {[-1, 1].map((sx) => (
          <path
            key={`nl${sx}`}
            d={`M ${fP(sx * (nW + 8), nY + 6)} Q ${fP(sx * (mw + 26), my - 18)} ${fP(sx * (mw + 14 + 6 * smile), my + 8)}`}
            stroke={s.skinLo}
            strokeWidth={6}
            fill="none"
            opacity={0.06 + 0.16 * smile + 0.08 * pain}
            filter={`url(#${u("b3")})`}
          />
        ))}
        {/* nose */}
        <path d={`M ${fP(-6, s.eyeY + 6)} Q ${fP(-9, (s.eyeY + nY) / 2)} ${fP(-nW * 0.25, nY - 8)}`} stroke={s.skinHi} strokeWidth={9} fill="none" opacity={0.45} filter={`url(#${u("b3")})`} />
        <path d={`M ${fP(13, s.eyeY + 10)} Q ${fP(16, (s.eyeY + nY) / 2)} ${fP(nW * 0.7, nY - 2)}`} stroke={s.skinLo} strokeWidth={12} fill="none" opacity={0.35 * s.contrast + 0.1} filter={`url(#${u("b8")})`} />
        <ellipse cx={4} cy={nY + 22} rx={nW * 1.05} ry={9} fill={s.skinLo} opacity={0.45} filter={`url(#${u("b3")})`} />
        <circle cx={-2} cy={nY} r={nW * 0.56} fill={mix(s.skin, s.skinHi, 0.25)} filter={`url(#${u("b3")})`} />
        <ellipse cx={-7} cy={nY - 6} rx={nW * 0.22} ry={nW * 0.14} fill="#fff" opacity={0.28} filter={`url(#${u("b3")})`} />
        {[-1, 1].map((sx) => (
          <g key={`al${sx}`}>
            <path
              d={`M ${fP(sx * nW * 0.62, nY - 12)} C ${fP(sx * (nW + 6), nY - 10)}, ${fP(sx * (nW + 6), nY + 12)}, ${fP(sx * nW * 0.55, nY + 15)}`}
              stroke={s.skinLo}
              strokeWidth={3.2}
              fill="none"
              opacity={sx > 0 ? 0.7 : 0.55}
              filter={`url(#${u("b1")})`}
            />
            <ellipse cx={sx * nW * 0.4} cy={nY + 13} rx={7.5} ry={3.6} fill="#4a2a20" opacity={0.85} transform={`rotate(${sx * 12} ${sx * nW * 0.4} ${nY + 13})`} filter={`url(#${u("b1")})`} />
          </g>
        ))}
        {/* under-lip and chin shadow */}
        <ellipse cx={4} cy={loBot + 8} rx={mw * 0.75} ry={7} fill={s.skinLo} opacity={0.4} filter={`url(#${u("b3")})`} />
        {/* glasses shadow on the skin */}
        <g transform="translate(5 10)" opacity={0.2} filter={`url(#${u("b3")})`}>
          <path d={lens(-1)} fill="none" stroke="#3a2018" strokeWidth={s.frameW + 2} />
          <path d={lens(1)} fill="none" stroke="#3a2018" strokeWidth={s.frameW + 2} />
        </g>
        {/* rim light */}
        <path d={face} fill="none" stroke={`url(#${u("rimG")})`} strokeWidth={14} opacity={s.rimOp} filter={`url(#${u("b8")})`} />
      </g>

      {/* mouth */}
      <path d={mouthOpen} fill="#3a1716" />
      <clipPath id={u("mouth")}>
        <path d={mouthOpen} />
      </clipPath>
      <g clipPath={`url(#${u("mouth")})`}>
        <path d={`M ${fP(-mw, upMid - 4)} L ${fP(mw, upMid - 4)} L ${fP(mw * 0.8, upMid + 9 + 2 * smile)} Q 0 ${upMid + 12 + 3 * smile} ${fP(-mw * 0.8, upMid + 9 + 2 * smile)} Z`} fill="#f1ebe3" />
        {[-3, -2, -1, 0, 1, 2, 3].map((k) => (
          <g key={`t${k}`}>
            <path d={`M ${fP(k * 11 + 5.5, upMid - 2)} L ${fP(k * 11 + 5.5, upMid + 10)}`} stroke="#cdbfb2" strokeWidth={0.9} opacity={0.7} />
            <rect x={k * 11 - 3} y={upMid + 3.5} width={6} height={4.2} rx={1} fill="#b7bcc4" />
          </g>
        ))}
        <path d={`M ${fP(-mw, upMid + 5.6)} Q 0 ${upMid + 7.4} ${fP(mw, upMid + 5.6)}`} stroke="#d9dde3" strokeWidth={1} fill="none" />
        <ellipse cx={0} cy={loMid + 3} rx={mw * 0.6} ry={6} fill="#8d3b3d" opacity={0.7} />
      </g>
      <path d={upperLip} fill={s.lip} />
      <path d={lowerLip} fill={s.lipHi} />
      <g clipPath={`url(#${u("mouth")})`}>
        <path d={mouthOpen} fill="none" stroke="#2a0f0f" strokeWidth={3} opacity={0.5} filter={`url(#${u("b1")})`} />
      </g>
      <ellipse cx={-8} cy={(loMid + loBot) / 2 + 1} rx={mw * 0.32} ry={3.5} fill="#fff" opacity={0.22} filter={`url(#${u("b3")})`} />
      <path d={`M ${fP(cl[0] + 2, cl[1])} C ${fP(-mw * 0.45, upMid)}, ${fP(mw * 0.45, upMid)}, ${fP(cr[0] - 2, cr[1])}`} stroke="#5a2a28" strokeWidth={1.6} fill="none" opacity={0.6} />

      {/* beard + moustache */}
      <g clipPath={`url(#${u("faceX")})`}>
        <path d={beardPath(s, cl, cr, loBot)} fill={s.hair} opacity={0.35} filter={`url(#${u("b8")})`} transform="translate(0 -6)" />
        <g filter={`url(#${u("fuzz")})`} opacity={s.beardOp}>
          <path d={beardPath(s, cl, cr, loBot)} fill={`url(#${u("beardG")})`} />
          <path
            d={`M ${fP(cl[0] - 3, cl[1] + 3)} C ${fP(-mw + 6, my - lu - 14)}, ${fP(-18, my - lu - 18)}, ${fP(0, my - lu - 13)}
              C ${fP(18, my - lu - 18)}, ${fP(mw - 6, my - lu - 14)}, ${fP(cr[0] + 3, cr[1] + 3)}
              C ${fP(mw - 10, my - lu - 1)}, ${fP(16, my - lu - 5)}, ${fP(0, my - lu - 3)}
              C ${fP(-16, my - lu - 5)}, ${fP(-mw + 10, my - lu - 1)}, ${fP(cl[0] - 3, cl[1] + 3)} Z`}
            fill={s.hair}
            opacity={0.9}
          />
        </g>
        {/* soft light on the beard volume */}
        <ellipse cx={-60} cy={my + 40} rx={45} ry={55} fill={s.hairHi} opacity={0.18} filter={`url(#${u("b16")})`} />
        <ellipse cx={-10} cy={s.chinY - 10} rx={40} ry={18} fill={s.hairHi} opacity={0.16} filter={`url(#${u("b8")})`} />
      </g>

      {/* eyes and brows */}
      {eye(-1)}
      {eye(1)}
      {brow(-1)}
      {brow(1)}

      {/* hair */}
      <g filter={`url(#${u("fuzz")})`}>
        <path d={hairPath(s)} fill={`url(#${u("hairG")})`} />
      </g>
      <g clipPath={`url(#${u("hair")})`} opacity={s.curlOp}>
        {curls.map((c, k) => (
          <g key={k}>
            <circle cx={c.x} cy={c.y} r={c.r} fill={s.hair} opacity={0.55} />
            <path d={`M ${fP(c.x - c.r * 0.8, c.y)} A ${c.r * 0.8} ${c.r * 0.8} 0 0 1 ${fP(c.x + c.r * 0.5, c.y - c.r * 0.6)}`} stroke={s.hairHi} strokeWidth={Math.max(1.2, c.r * 0.28)} fill="none" strokeLinecap="round" opacity={0.75} />
          </g>
        ))}
      </g>
      <path d={hairPath(s)} fill="none" stroke={s.hairHi} strokeWidth={10} opacity={0.18} filter={`url(#${u("b8")})`} transform="translate(-4 -4)" clipPath={`url(#${u("hair")})`} />

      {/* glasses */}
      {[-1, 1].map((sx) => (
        <g key={`gl${sx}`}>
          <clipPath id={u(`lens${sx}`)}>
            <path d={lens(sx)} />
          </clipPath>
          <path d={lens(sx)} fill="#ffffff" opacity={0.05} />
          <g clipPath={`url(#${u(`lens${sx}`)})`}>
            <path d={`M ${fP(sx * s.eyeX - 60, s.eyeY + 40)} L ${fP(sx * s.eyeX - 20, s.eyeY - 60)} L ${fP(sx * s.eyeX + 2, s.eyeY - 60)} L ${fP(sx * s.eyeX - 38, s.eyeY + 40)} Z`} fill="#fff" opacity={0.13} filter={`url(#${u("b3")})`} />
          </g>
          <path d={lens(sx)} fill="none" stroke={s.frame} strokeWidth={s.frameW} />
          <path d={lens(sx)} fill="none" stroke="#fff" strokeWidth={1} opacity={0.18} transform="translate(-1 -1.4)" />
          <path d={`M ${fP(sx * (s.eyeX + s.lensW - 1), s.eyeY - s.lensH * 0.55)} L ${fP(sx * (s.cheekW + 4), s.eyeY - s.lensH * 0.45)}`} stroke={s.frame} strokeWidth={s.frameW * 0.9} strokeLinecap="round" />
          {/* nose pad */}
          <ellipse cx={sx * (lx - 6)} cy={s.eyeY + 8} rx={2.6} ry={4.4} fill="#cfd6dc" opacity={0.55} />
        </g>
      ))}
      <path d={`M ${fP(-lx + 1, bridgeY)} Q ${fP(0, bridgeY - 9)} ${fP(lx - 1, bridgeY)}`} stroke={s.frame} strokeWidth={s.frameW * 0.85} fill="none" />
    </g>
  );
};

/** Navy clinic scrubs over a white tee: the same outfit for all concepts so faces compare fairly. */
export const ConceptBust: React.FC<{ s: ConceptStyle; id: string; breathe?: number }> = ({ s, id, breathe = 0 }) => (
  <g transform={`translate(0 ${-2 * breathe}) scale(${1 + 0.006 * breathe})`}>
    <defs>
      <linearGradient id={`${id}-scr`} x1="0" x2="1" y1="0" y2="1">
        <stop offset="0" stopColor="#33466b" />
        <stop offset="0.6" stopColor="#223152" />
        <stop offset="1" stopColor="#18223a" />
      </linearGradient>
      <filter id={`${id}-sb`} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={10 * s.soft} /></filter>
    </defs>
    <path d="M -340 560 C -330 400, -250 300, -104 266 L 104 266 C 250 300, 330 400, 340 560 Z" fill={`url(#${id}-scr)`} />
    <path d="M -104 266 L 0 372 L 104 266 Z" fill="#e8ecf1" />
    <path d="M -104 266 L 0 372 L 104 266 L 82 288 L 0 346 L -82 288 Z" fill="#1b2741" />
    <path d="M -70 268 Q 0 318 70 268" fill="none" stroke="#c9d0da" strokeWidth={8} />
    <ellipse cx={0} cy={300} rx={80} ry={16} fill="#000" opacity={0.25} filter={`url(#${id}-sb)`} />
    <path d="M -220 380 C -200 430, -205 500, -210 560" stroke="#121a2c" strokeWidth={3} fill="none" opacity={0.6} />
    <path d="M 220 380 C 200 430, 205 500, 210 560" stroke="#121a2c" strokeWidth={3} fill="none" opacity={0.6} />
    <path d="M -260 430 C -240 400, -190 370, -130 352" stroke="#5a6f96" strokeWidth={10} fill="none" opacity={0.25} filter={`url(#${id}-sb)`} />
  </g>
);

const BASE: Omit<ConceptStyle, "key"> = {
  cheekW: 136,
  jawW: 120,
  jawY: 95,
  chinY: 212,
  chinW: 48,
  topY: -215,
  eyeY: -32,
  eyeX: 57,
  eyeW: 27,
  eyeH: 12,
  iris: 12.5,
  browY: -74,
  browT: 7,
  noseY: 58,
  noseW: 29,
  mouthY: 122,
  mouthW: 42,
  lipUp: 11,
  lipLo: 13,
  hairlineY: -150,
  hairVol: 22,
  curlR: 7,
  curlN: 170,
  curlOp: 0.6,
  skin: "#c88d6c",
  skinHi: "#ebbb9c",
  skinLo: "#8f5b45",
  blush: "#d9776a",
  rim: "#9fd3ff",
  rimOp: 0.55,
  hair: "#150f0c",
  hairHi: "#4a372c",
  beardOp: 0.95,
  lip: "#a8615c",
  lipHi: "#cf8586",
  irisCol: "#4a2c1a",
  soft: 1,
  contrast: 0.8,
  frame: "#1f1817",
  frameW: 4.2,
  lensW: 45,
  lensH: 31,
  lensR: 22,
  edgeFuzz: 10,
  lash: 3.4,
};

/** A · Feature animation: big friendly eyes, rounder forms, warm key + cool rim. */
export const CONCEPT_A: ConceptStyle = {
  ...BASE,
  key: "A",
  cheekW: 142,
  jawW: 130,
  jawY: 88,
  chinY: 196,
  chinW: 64,
  topY: -208,
  eyeY: -26,
  eyeX: 59,
  eyeW: 33,
  eyeH: 17.5,
  iris: 17,
  curlOp: 0.45,
  browY: -76,
  noseW: 31,
  mouthW: 44,
  lipUp: 12,
  lipLo: 14,
  lensW: 48,
  lensH: 35,
  lensR: 26,
  soft: 1.15,
  contrast: 0.7,
};

/** B · Cinematic semi-stylised: truest proportions, longer face, cooler contrasty grade. */
export const CONCEPT_B: ConceptStyle = {
  ...BASE,
  key: "B",
  cheekW: 128,
  jawW: 110,
  jawY: 104,
  chinY: 230,
  chinW: 42,
  topY: -226,
  eyeY: -38,
  eyeX: 54,
  eyeW: 25,
  eyeH: 9.5,
  iris: 10,
  browY: -72,
  browT: 6.2,
  noseY: 60,
  noseW: 28,
  mouthY: 126,
  mouthW: 41,
  lipUp: 10,
  lipLo: 12,
  hairVol: 18,
  curlR: 5,
  curlN: 280,
  curlOp: 0.45,
  skin: "#c08668",
  skinHi: "#e3b293",
  skinLo: "#7f4f3c",
  rim: "#b9d8ff",
  rimOp: 0.8,
  contrast: 1.3,
  soft: 0.85,
  lensW: 44,
  lensH: 30,
  lensR: 20,
  frameW: 3.2,
  lash: 3,
};

/** C · Soft clay: matte, simplified, chunky curls, pastel daylight. */
export const CONCEPT_C: ConceptStyle = {
  ...BASE,
  key: "C",
  cheekW: 142,
  jawW: 130,
  jawY: 92,
  chinY: 200,
  chinW: 60,
  topY: -210,
  eyeY: -30,
  eyeW: 25,
  eyeH: 14,
  iris: 14,
  browT: 8.5,
  noseW: 33,
  mouthW: 40,
  lipUp: 10,
  lipLo: 13,
  hairVol: 28,
  curlR: 9,
  curlN: 110,
  curlOp: 0.7,
  skin: "#cd9473",
  skinHi: "#efc4a6",
  skinLo: "#9e6a52",
  blush: "#e0806f",
  rim: "#fff2dc",
  rimOp: 0.35,
  hair: "#1c1411",
  hairHi: "#5c4438",
  lip: "#b56d66",
  lipHi: "#d8928e",
  soft: 1.5,
  contrast: 0.55,
  frame: "#2a2120",
  frameW: 5.5,
  lensW: 46,
  lensH: 34,
  lensR: 28,
  edgeFuzz: 6,
  lash: 4,
};

export const CONCEPTS = [CONCEPT_A, CONCEPT_B, CONCEPT_C];
