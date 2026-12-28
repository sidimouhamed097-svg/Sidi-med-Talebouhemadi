import React from "react";
import { smoothPath } from "../../episodes/ep01/geometry";
import type { Pt } from "../../episodes/ep01/geometry";
import { DTSIDI, clamp01, mix, rng } from "./palette";
import type { Expr, Light, Pose } from "./types";

/**
 * Dt Sidi: personalised, semi-realistic animated head, drawn in code (no photo pixels).
 *
 * RENDERING: "sculpted light", not flat vector fills.
 * - Face and neck: drawn first as a greyscale height map (forehead dome, brow ridge, eye sockets,
 *   cheekbones, a long straight nose with a rounded tip, the lip volumes, the chin). SVG lighting
 *   filters (feDiffuseLighting + feSpecularLighting) then light this map with a real light
 *   direction and colour, so shading, soft shadows and the specular sheen follow the scene's
 *   light: cool moonlight, warm morning sun or a phone glow.
 * - Hair, beard and brows: lit procedural textures (turbulence height fields), with stray hairs
 *   on the edges, so they read as coily hair rather than flat shapes.
 * - Skin: pore grain, subsurface warmth on the ears, nose and cheeks, and colour zoning (the
 *   lip tint and the beard-shadow area).
 *
 * LIKENESS (from the owner's two portraits; keep identical in every episode):
 * - a long oval face, a high forehead and a narrower chin;
 * - warm light-medium brown skin;
 * - short, dense, black coily hair with a straight hairline and softly rounded temples;
 * - dark, medium-thick brows, almost straight, sitting on the frame;
 * - thin dark metal panto glasses (the later portrait; silver-gold is optional), with a straight top
 *   bridge and nose pads;
 * - dark brown, slightly hooded almond eyes;
 * - a long straight nose with a rounded tip;
 * - a dense black beard, trimmed along the jaw and full on the chin, with clean cheeks and a
 *   moustache joining the chin;
 * - full lips with a rosy lower lip;
 * - orthodontic braces when the teeth show;
 * - visible ears.
 *
 * EXPRESSIONS are deliberately restrained, with an asymmetric ache on his left (screen right),
 * the side his hand presses.
 */

const { SKIN_HI } = DTSIDI;

const FACE: Pt[] = [
  [-120, -128], [-130, -60], [-131, 0], [-127, 58], [-116, 110], [-96, 156], [-66, 194], [-32, 220], [0, 228], [32, 220],
  [66, 194], [96, 156], [116, 110], [127, 58], [131, 0], [130, -60], [120, -128], [94, -178], [44, -204], [-44, -204],
  [-94, -178],
];
const EAR = (s: number): Pt[] => [
  [s * 126, -42], [s * 146, -58], [s * 161, -42], [s * 161, -4], [s * 153, 30], [s * 138, 46], [s * 126, 28],
];
const BEARD: Pt[] = [
  [-132, -30], [-132, 16], [-129, 62], [-119, 112], [-99, 158], [-68, 197], [-33, 223], [0, 232], [33, 223], [68, 197],
  [99, 158], [119, 112], [129, 62], [132, 16], [132, -30], [123, -30], [118, 12], [108, 50], [92, 84], [74, 108], [62, 122],
  [56, 136], [44, 142], [22, 139], [0, 141], [-22, 139], [-44, 142], [-56, 136], [-62, 122], [-74, 108], [-92, 84],
  [-108, 50], [-118, 12], [-123, -30],
];
const MOUSTACHE: Pt[] = [
  [-64, 124], [-52, 106], [-36, 99], [-16, 96], [0, 99], [16, 96], [36, 99], [52, 106], [64, 124], [55, 126],
  [42, 113], [24, 108], [0, 109], [-24, 108], [-42, 113], [-55, 126],
];
const CHIN_CORE: Pt[] = [[-70, 150], [-40, 146], [0, 148], [40, 146], [70, 150], [96, 150], [100, 164], [68, 200], [30, 224], [0, 232], [-30, 224], [-68, 200], [-100, 164], [-96, 150]];
const HAIR_PTS: Pt[] = (() => {
  const r = rng(42);
  const out: Pt[] = [[-136, -36]];
  const n = 34;
  for (let i = 0; i <= n; i++) {
    const a = Math.PI * (1.04 + (0.92 * i) / n);
    const bump = 1 + 0.016 * Math.sin(i * 2.7) + 0.012 * (r() - 0.5);
    out.push([Math.cos(a) * 144 * bump, -96 + Math.sin(a) * 158 * bump]);
  }
  out.push([136, -36], [125, -44], [124, -100], [114, -140], [86, -164], [42, -174], [0, -176], [-42, -174], [-86, -164],
    [-114, -140], [-124, -100], [-125, -44]);
  return out;
})();
// tiny coils that break the hair silhouette and the hairline
const FUZZ: [number, number, number][] = (() => {
  const r = rng(23);
  const out: [number, number, number][] = [];
  for (let i = 1; i < HAIR_PTS.length - 1; i++) {
    const [x0, y0] = HAIR_PTS[i];
    const [x1, y1] = HAIR_PTS[i + 1];
    const seg = Math.hypot(x1 - x0, y1 - y0);
    for (let k = 0; k < seg / 3.2; k++) {
      const t = r();
      out.push([x0 + (x1 - x0) * t + (r() - 0.5) * 5, y0 + (y1 - y0) * t + (r() - 0.5) * 5, 1 + r() * 2]);
    }
  }
  return out;
})();
// stray beard hairs on the outer edge (soft, natural silhouette)
const BEARD_EDGE = (() => {
  const r = rng(11);
  const out: { x: number; y: number; dx: number; dy: number; o: number }[] = [];
  for (let i = 0; i < 15; i++) {
    const [x0, y0] = BEARD[i];
    const [x1, y1] = BEARD[i + 1];
    for (let k = 0; k < 26; k++) {
      const t = r();
      const x = x0 + (x1 - x0) * t;
      const y = y0 + (y1 - y0) * t;
      const ang = Math.atan2(y, x) + (r() - 0.5) * 1.2;
      const len = 2 + r() * 4;
      out.push({ x, y, dx: Math.cos(ang) * len, dy: Math.sin(ang) * len + 1.5, o: 0.35 + r() * 0.5 });
    }
  }
  return out;
})();
const BROW_HAIRS = (() => {
  const r = rng(5);
  return Array.from({ length: 70 }, () => ({ t: r(), off: (r() - 0.5) * 0.9, len: 5 + r() * 6, o: 0.35 + r() * 0.5 }));
})();

type E = Required<Expr>;
export type LightRig = { az: number; el: number; color: string; ambient: number; spec: number; night: number };

/** Map the scene light to an SVG lighting rig (direction, colour, ambient). */
export const lightRig = (light: Light): LightRig => {
  const n = clamp01(light.night);
  const right = light.key === "right";
  return {
    az: right ? 315 - 30 * n : 225 + 30 * n,
    el: 38 - 4 * n,
    color: mix("#fff1e0", "#dbe3f6", n),
    // moonlight is a soft wrap light: lift the ambient so his skin tone stays recognisable at night
    ambient: 0.34 + 0.2 * n,
    spec: 0.55 - 0.2 * n,
    night: n,
  };
};

/* ---------------------------------------------------------------- lit filters */
export const SkinFilter: React.FC<{ id: string; rig: LightRig; albedo: string; surface: number }> = ({ id, rig, albedo, surface }) => (
  <filter id={id} filterUnits="userSpaceOnUse" x={-220} y={-330} width={440} height={680} colorInterpolationFilters="sRGB">
    <feColorMatrix in="SourceGraphic" type="luminanceToAlpha" result="h0" />
    <feGaussianBlur in="h0" stdDeviation={3.2} result="hs" />
    <feTurbulence type="fractalNoise" baseFrequency="1.9" numOctaves={1} seed={9} result="pn" />
    <feColorMatrix in="pn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.017 0 0 0 0" result="pores" />
    <feComposite in="hs" in2="pores" operator="arithmetic" k1={0} k2={1} k3={1} k4={-0.0085} result="h1" />
    <feGaussianBlur in="h1" stdDeviation={0.45} result="h" />
    <feDiffuseLighting in="h" surfaceScale={surface} diffuseConstant={1} lightingColor={rig.color} result="diff">
      <feDistantLight azimuth={rig.az} elevation={rig.el} />
    </feDiffuseLighting>
    <feSpecularLighting in="h" surfaceScale={surface} specularConstant={rig.spec} specularExponent={22} lightingColor={mix(rig.color, "#ffffff", 0.5)} result="spec">
      <feDistantLight azimuth={rig.az} elevation={rig.el + 14} />
    </feSpecularLighting>
    <feFlood floodColor={albedo} result="alb" />
    <feComposite in="alb" in2="diff" operator="arithmetic" k1={1.04} k2={rig.ambient} k3={0} k4={0} result="shaded" />
    <feComposite in="spec" in2="shaded" operator="arithmetic" k1={0} k2={0.32} k3={1} k4={0} result="sheen" />
    <feComposite in="sheen" in2="SourceAlpha" operator="in" />
  </filter>
);

/** Lit coily-hair texture: turbulence height field, clipped by the drawn shape's (blurred) alpha. */
const HairFilter: React.FC<{ id: string; rig: LightRig; albedo: string; freq: string; seed: number; relief: number; edge: number; sheen: number }> = ({
  id,
  rig,
  albedo,
  freq,
  seed,
  relief,
  edge,
  sheen,
}) => (
  <filter id={id} filterUnits="userSpaceOnUse" x={-220} y={-330} width={440} height={680} colorInterpolationFilters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency={freq} numOctaves={3} seed={seed} result="n" />
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.4 0 0 0 -0.2" result="h" />
    <feDiffuseLighting in="h" surfaceScale={relief} diffuseConstant={1} lightingColor={rig.color} result="diff">
      <feDistantLight azimuth={rig.az} elevation={rig.el + 8} />
    </feDiffuseLighting>
    <feSpecularLighting in="h" surfaceScale={relief} specularConstant={sheen} specularExponent={12} lightingColor={mix(rig.color, "#ffffff", 0.4)} result="spec">
      <feDistantLight azimuth={rig.az} elevation={rig.el + 20} />
    </feSpecularLighting>
    <feFlood floodColor={albedo} result="alb" />
    <feComposite in="alb" in2="diff" operator="arithmetic" k1={0.9} k2={0.28} k3={0} k4={0} result="shaded" />
    <feComposite in="spec" in2="shaded" operator="arithmetic" k1={0} k2={0.5} k3={1} k4={0} result="lit" />
    <feGaussianBlur in="SourceAlpha" stdDeviation={edge} result="mask" />
    <feComposite in="lit" in2="mask" operator="in" />
  </filter>
);

/* ---------------------------------------------------------------- eyes */
const Eye: React.FC<{ s: number; e: E; night: number; pid: string; dx: number; ache: number }> = ({ s, e, night, pid, dx, ache }) => {
  const ex = s * 56 + dx;
  const ey = -14;
  const w = 26;
  // restrained: pain narrows the eye (more on the aching side), it does not slam shut
  const sq = clamp01(e.squeeze * (s > 0 ? 1 : 0.8) + 0.25 * ache);
  const open = clamp01((e.open * (1 - 0.78 * sq) + 0.28 * e.surprise) * (1 - e.blink));
  const hu = 12.5 * open;
  const hl = 6.5 * (1 - 0.5 * e.smile) * (1 - 0.35 * sq);
  const inner: Pt = [ex - s * w, ey + 1.5];
  const outer: Pt = [ex + s * w, ey - 1.5 + 1.5 * sq];
  const up = `M${inner[0]} ${inner[1]} C${ex - s * w * 0.4} ${ey - hu * 1.3} ${ex + s * w * 0.55} ${ey - hu * 1.22} ${outer[0]} ${outer[1]}`;
  const lo = `C${ex + s * w * 0.45} ${ey + hl * 1.1} ${ex - s * w * 0.5} ${ey + hl * 1.2} ${inner[0]} ${inner[1]}`;
  const id = `${pid}eye${s > 0 ? "R" : "L"}`;
  const ix = ex + e.gazeX * 8;
  const iy = ey - 0.5 + e.gazeY * 4 - 1.5 * e.surprise;
  const lash = mix("#100a08", "#090b13", night);
  return (
    <g>
      <path d={`M${inner[0] - s * 2} ${ey - 5} C${ex - s * 10} ${ey - 20 - 4 * open} ${ex + s * 16} ${ey - 20 - 4 * open} ${outer[0] + s * 4} ${outer[1] - 5}`} fill="none" stroke="#5a3424" strokeWidth={2.2} opacity={0.38} />
      {open > 0.05 ? (
        <>
          <clipPath id={id}>
            <path d={`${up} ${lo} Z`} />
          </clipPath>
          <radialGradient id={`${id}ball`} cx="0.5" cy="0.62" r="0.72">
            <stop offset="0%" stopColor={mix("#efe6de", "#c3cbe0", night * 0.6)} />
            <stop offset="70%" stopColor={mix("#d9c9bc", "#9aa5c0", night * 0.6)} />
            <stop offset="100%" stopColor={mix("#a88d7e", "#5f6884", night * 0.6)} />
          </radialGradient>
          <radialGradient id={`${id}iris`} cx="0.45" cy="0.4" r="0.6">
            <stop offset="0%" stopColor="#7a4b31" />
            <stop offset="55%" stopColor="#4a2c1c" />
            <stop offset="90%" stopColor="#24140c" />
            <stop offset="100%" stopColor="#0f0806" />
          </radialGradient>
          <path d={`${up} ${lo} Z`} fill={`url(#${id}ball)`} />
          <g clipPath={`url(#${id})`}>
            <circle cx={ix} cy={iy} r={11} fill={`url(#${id}iris)`} />
            {Array.from({ length: 18 }, (_, k) => {
              const a = (k / 18) * Math.PI * 2;
              return <line key={k} x1={ix + Math.cos(a) * 5.5} y1={iy + Math.sin(a) * 5.5} x2={ix + Math.cos(a) * 10} y2={iy + Math.sin(a) * 10} stroke="#9a6a48" strokeWidth={0.7} opacity={0.35} />;
            })}
            <circle cx={ix} cy={iy} r={4.6} fill="#050302" />
            <ellipse cx={ix - 3.8} cy={iy - 3.6} rx={2.4} ry={2} fill="#fff" opacity={0.9} />
            <ellipse cx={ix + 3.6} cy={iy + 3.2} rx={1.4} ry={0.9} fill="#fff" opacity={0.35} />
            <path d={`${up} L${outer[0]} ${ey - hu * 0.05 + 3} L${inner[0]} ${ey - hu * 0.05 + 3} Z`} fill="#1c0e08" opacity={0.3} />
          </g>
          <path d={up} fill="none" stroke={lash} strokeWidth={3} strokeLinecap="round" />
          <path d={`M${ex + s * w * 0.3} ${ey - hu * 1.05} C${ex + s * w * 0.7} ${ey - hu * 0.95} ${outer[0]} ${outer[1] - 1} ${outer[0] + s * 4} ${outer[1] - 3}`} fill="none" stroke={lash} strokeWidth={2} strokeLinecap="round" />
          <path d={`M${outer[0]} ${outer[1]} ${lo}`} fill="none" stroke="#7a4434" strokeWidth={1.3} opacity={0.6} />
          <path d={`M${outer[0] - s * 4} ${outer[1] + 2} ${lo}`} fill="none" stroke="#d99a8c" strokeWidth={1} opacity={0.35} />
          <ellipse cx={inner[0] + s * 2.5} cy={inner[1]} rx={2.6} ry={2} fill="#c9766c" opacity={0.65} />
        </>
      ) : (
        <path
          d={`M${inner[0]} ${inner[1]} C${ex - s * 11} ${ey + 6 - 8 * sq} ${ex + s * 12} ${ey + 6 - 8 * sq} ${outer[0]} ${outer[1]}`}
          fill="none"
          stroke={lash}
          strokeWidth={2.8}
          strokeLinecap="round"
        />
      )}
      {[0, 1].map((i) => (
        <path
          key={i}
          d={`M${ex + s * (w + 6)} ${ey - 2 + i * 7} q${s * 8} ${-1 + i * 2} ${s * 13} ${-2 + i * 4}`}
          fill="none"
          stroke="#6a3c2a"
          strokeWidth={1.2}
          strokeLinecap="round"
          opacity={0.45 * Math.max(sq, 0.7 * e.smile)}
        />
      ))}
    </g>
  );
};

/* ---------------------------------------------------------------- brows */
const Brow: React.FC<{ s: number; e: E; dx: number; ache: number; filter: string }> = ({ s, e, dx, ache, filter }) => {
  const a = s > 0 ? 1 : 0.75; // the aching side knits more
  const iy = -56 - 8 * e.pain * a - 6 * e.concern - 9 * e.surprise - 1.5 * e.smile;
  const ix = 20 - 6 * e.pain * a - 4 * e.concern - 2 * ache;
  const py = -66 + 1 * e.pain - 9 * e.surprise - 1.5 * e.smile;
  const oy = -58 + 4 * e.pain * a + 2 * e.concern - 6 * e.surprise;
  const X = (x: number) => s * x + dx;
  const top = `M${X(ix)} ${iy + 1} C${X(44)} ${py - 5} ${X(74)} ${py - 4} ${X(100)} ${oy}`;
  const bot = `C${X(76)} ${py + 6} ${X(46)} ${py + 7} ${X(ix)} ${iy + 12}`;
  const pt = (t: number): Pt => {
    const x = ix + (100 - ix) * t;
    const y = iy + (oy - iy) * t - Math.sin(Math.PI * t) * (iy - py + 4) + 6 * (1 - t);
    return [X(x), y];
  };
  return (
    <g>
      <path d={`${top} ${bot} Z`} fill="#fff" filter={filter} />
      {BROW_HAIRS.map((h, i) => {
        const [x, y] = pt(h.t);
        const up = h.t < 0.2 ? -4 : -2;
        return <line key={i} x1={x} y1={y + h.off * 9} x2={x + s * h.len} y2={y + h.off * 9 + up} stroke="#0b0706" strokeWidth={1.1} opacity={h.o} strokeLinecap="round" />;
      })}
    </g>
  );
};

/* ---------------------------------------------------------------- glasses */
const lensPts = (cx: number, cy: number): Pt[] => {
  const pts: Pt[] = [];
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * Math.PI * 2;
    const c = Math.cos(a);
    const sn = Math.sin(a);
    const n = sn < 0 ? 2.9 : 2.05;
    const x = Math.sign(c) * Math.abs(c) ** (2 / (sn < 0 ? 2.7 : 2.1)) * 52;
    const y = Math.sign(sn) * Math.abs(sn) ** (2 / n) * (sn < 0 ? 37 : 41);
    pts.push([cx + x, cy + y]);
  }
  return pts;
};
const Glasses: React.FC<{ dx: number; rig: LightRig; pid: string; nod: number; frame: "dark" | "silver" }> = ({ dx, rig, pid, nod, frame }) => {
  const n = rig.night;
  const cy = -10 + nod * 2;
  const L = lensPts(-61 + dx, cy);
  const R = lensPts(61 + dx, cy);
  const metal = frame === "dark" ? mix("#2b2628", "#3c465e", n * 0.6) : mix("#d9cdb8", "#9fb3d6", n * 0.7);
  const metalHi = frame === "dark" ? mix("#8a8486", "#8fa3cc", n * 0.6) : mix("#fff6e6", "#d6e2ff", n * 0.7);
  const metalLo = frame === "dark" ? "#070607" : mix("#8b7f6c", "#46516e", n * 0.7);
  const lit = rig.az > 270 ? 1 : -1;
  return (
    <g>
      <defs>
        <linearGradient id={`${pid}glare`} x1={lit < 0 ? "0" : "1"} y1="0" x2={lit < 0 ? "1" : "0"} y2="1">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.26 + 0.1 * n} />
          <stop offset="28%" stopColor="#ffffff" stopOpacity={0.03} />
          <stop offset="72%" stopColor={n > 0.5 ? "#9fc0ff" : "#ffe2c0"} stopOpacity={0.02} />
          <stop offset="100%" stopColor={n > 0.5 ? "#9fc0ff" : "#ffe2c0"} stopOpacity={0.12} />
        </linearGradient>
        <filter id={`${pid}gsh`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={2.6} />
        </filter>
      </defs>
      <g transform={`translate(${-lit * 4} 8)`} filter={`url(#${pid}gsh)`} opacity={0.32}>
        <path d={smoothPath(L)} fill="none" stroke="#1d0d07" strokeWidth={3.6} />
        <path d={smoothPath(R)} fill="none" stroke="#1d0d07" strokeWidth={3.6} />
      </g>
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 111 + dx} ${cy - 22} L${s * 134} ${-26}`} stroke={metal} strokeWidth={3.2} strokeLinecap="round" />
      ))}
      {[L, R].map((p, i) => (
        <path key={i} d={smoothPath(p)} fill={`url(#${pid}glare)`} />
      ))}
      {[-61, 61].map((x) => (
        <path key={x} d={`M${x + dx + lit * 30} ${cy - 24} L${x + dx + lit * 10} ${cy - 32} M${x + dx + lit * 34} ${cy - 8} L${x + dx + lit * 4} ${cy - 28}`} stroke="#fff" strokeWidth={2.6} opacity={0.14 + 0.1 * n} strokeLinecap="round" />
      ))}
      {[L, R].map((p, i) => (
        <g key={i}>
          <path d={smoothPath(p)} fill="none" stroke={metalLo} strokeWidth={3.2} />
          <path d={smoothPath(p)} fill="none" stroke={metal} strokeWidth={2} />
          <path d={smoothPath(p.slice(lit < 0 ? 26 : 34, lit < 0 ? 36 : 44)).replace(/Z\s*$/, "")} fill="none" stroke={metalHi} strokeWidth={1} opacity={0.6} />
        </g>
      ))}
      <path d={`M${-12 + dx} ${cy - 33} L${12 + dx} ${cy - 33}`} fill="none" stroke={metalLo} strokeWidth={3.2} />
      <path d={`M${-12 + dx} ${cy - 33} L${12 + dx} ${cy - 33}`} fill="none" stroke={metal} strokeWidth={1.8} />
      {[-1, 1].map((s) => (
        <g key={`p${s}`}>
          <path d={`M${s * 12 + dx} ${cy - 30} Q${s * 14 + dx} ${cy - 10} ${s * 15 + dx} ${cy + 4}`} fill="none" stroke={metal} strokeWidth={1.3} opacity={0.75} />
          <ellipse cx={s * 15 + dx * 1.1} cy={cy + 8} rx={3.2} ry={5.5} fill="#e9e4dc" opacity={0.35} />
        </g>
      ))}
    </g>
  );
};

/* ---------------------------------------------------------------- mouth geometry */
const mouthGeom = (e: E, dx: number, ache: number) => {
  // ache pulls his left (screen-right) corner back and down; smile lifts both corners
  const cx = 40 + 15 * e.smile + 5 * e.pain - 3 * e.mouthOpen;
  const cyL = 122 - 16 * e.smile + 4 * e.concern + 2 * e.pain;
  const cyR = cyL + 4 * ache;
  const up = 116 - 2 * e.smile;
  const gap = 1.2 + 3 * e.pain + 20 * e.mouthOpen + 10 * e.smile;
  const lo = up + gap;
  const X = (x: number) => x + dx;
  const xR = cx + 3 * ache;
  const opening = `M${X(-cx)} ${cyL} C${X(-cx * 0.5)} ${up + 1} ${X(xR * 0.5)} ${up + 1} ${X(xR)} ${cyR} C${X(xR * 0.5)} ${lo + 3} ${X(-cx * 0.5)} ${lo + 3} ${X(-cx)} ${cyL} Z`;
  const upperLip = `M${X(-cx)} ${cyL} C${X(-cx * 0.66)} ${up - 7} ${X(-20)} ${up - 13} ${X(-9)} ${up - 11} Q${X(0)} ${up - 7} ${X(9)} ${up - 11} C${X(20)} ${up - 13} ${X(xR * 0.66)} ${up - 7} ${X(xR)} ${cyR} C${X(xR * 0.5)} ${up + 1} ${X(-cx * 0.5)} ${up + 1} ${X(-cx)} ${cyL} Z`;
  const lowerLip = `M${X(xR)} ${cyR} C${X(xR * 0.5)} ${lo + 3} ${X(-cx * 0.5)} ${lo + 3} ${X(-cx)} ${cyL} C${X(-cx * 0.7)} ${lo + 30} ${X(xR * 0.7)} ${lo + 30} ${X(xR)} ${cyR} Z`;
  return { cx, xR, cyL, cyR, up, gap, lo, X, opening, upperLip, lowerLip };
};

/* ---------------------------------------------------------------- head */
export type DtSidiHeadProps = {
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
};

export const DtSidiHead: React.FC<DtSidiHeadProps> = ({ expr, light, pose = {}, id = "ds", collar, frame = "dark", braces = true }) => {
  const e: E = { pain: 0, squeeze: 0, open: 0.8, blink: 0, smile: 0, surprise: 0, concern: 0, mouthOpen: 0, gazeX: 0, gazeY: 0, ...expr };
  const yaw = pose.yaw ?? 0;
  const tilt = pose.tilt ?? 0;
  const nod = pose.nod ?? 0;
  const rig = lightRig(light);
  const n = rig.night;
  const ache = e.pain;
  const dxE = yaw * 22;
  const dxN = yaw * 34;
  const dxM = yaw * 18;
  const ny = nod * 6;
  const face = smoothPath(FACE.map(([x, y]) => [x + yaw * 10 * (1 - Math.abs(x) / 140), y] as Pt));
  // the region around the mouth corners follows the smile (up and out) and the ache (down, his left)
  const corner = (x: number, y: number): Pt => {
    const near = Math.abs(x) > 30 && Math.abs(x) < 80 && y > 100 && y < 150 ? 1 : 0;
    const k = near * (1 - Math.abs(Math.abs(x) - 58) / 40);
    return [x + Math.sign(x) * 9 * e.smile * k, y - 14 * e.smile * k + (x > 0 ? 3 * ache * k : 0)];
  };
  const beardD = smoothPath(BEARD.map(([x0, y0]) => {
    const [x, y] = corner(x0, y0);
    return [x + dxM * (1 - Math.abs(x) / 150), y + (y > 140 ? e.mouthOpen * 14 * (y / 230) : 0)] as Pt;
  }));
  const mousD = smoothPath(MOUSTACHE.map(([x0, y0]) => {
    const [x, y] = corner(x0, y0);
    return [x + dxM, y] as Pt;
  }));
  const m = mouthGeom(e, dxM, ache);
  const cheekLift = 8 * e.smile + 5 * ache;
  const ears = [-1, 1].map((s) => ({ s, t: `translate(${s * 126 + yaw * 6} 0) scale(${1 - 0.45 * Math.max(0, s * yaw)} 1) translate(${-s * 126} 0)` }));
  const albedo = mix("#b47a63", SKIN_HI, 0.2);
  const fid = (k: string) => `${id}${k}`;
  const neck = "M-58 120 C-56 190 -62 240 -76 300 L76 300 C62 240 56 190 58 120 Z";
  return (
    <g transform={`rotate(${tilt} 0 220)`}>
      <defs>
        <SkinFilter id={fid("lit")} rig={rig} albedo={albedo} surface={34} />
        <HairFilter id={fid("hair")} rig={rig} albedo="#18110e" freq="0.16" seed={3} relief={3.5} edge={1.2} sheen={0.32} />
        <HairFilter id={fid("beard")} rig={rig} albedo="#110b09" freq="0.3 0.42" seed={8} relief={2.6} edge={2.4} sheen={0.22} />
        <HairFilter id={fid("brow")} rig={rig} albedo="#1a120e" freq="0.5 0.18" seed={2} relief={3} edge={1.4} sheen={0.25} />
        <radialGradient id={fid("dome")} cx="0.5" cy="0.44" r="0.56">
          <stop offset="0%" stopColor="#ffffff" />
          <stop offset="55%" stopColor="#c9c9c9" />
          <stop offset="85%" stopColor="#7a7a7a" />
          <stop offset="100%" stopColor="#4a4a4a" />
        </radialGradient>
        <linearGradient id={fid("neckH")} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#555" />
          <stop offset="30%" stopColor="#868686" />
          <stop offset="50%" stopColor="#929292" />
          <stop offset="70%" stopColor="#868686" />
          <stop offset="100%" stopColor="#555" />
        </linearGradient>
        <radialGradient id={fid("earH")} cx="0.5" cy="0.5" r="0.6">
          <stop offset="0%" stopColor="#6a6a6a" />
          <stop offset="100%" stopColor="#333" />
        </radialGradient>
        <filter id={fid("b3")} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={3} />
        </filter>
        <filter id={fid("b6")} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={6} />
        </filter>
        <filter id={fid("b12")} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={12} />
        </filter>
        <filter id={fid("grain")} filterUnits="userSpaceOnUse" x={-220} y={-330} width={440} height={680}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={4} />
          <feColorMatrix values="0 0 0 0 0.32  0 0 0 0 0.18  0 0 0 0 0.12  0 0 0 0.9 -0.38" />
        </filter>
        <radialGradient id={fid("phone")} cx="0.5" cy="1" r="0.8">
          <stop offset="0%" stopColor="#bfe0ff" stopOpacity={0.42} />
          <stop offset="100%" stopColor="#bfe0ff" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={fid("cast")} x1={rig.az > 270 ? "1" : "0"} y1="0" x2={rig.az > 270 ? "0" : "1"} y2="0.2">
          <stop offset="0%" stopColor={n > 0.5 ? "#7ea2ff" : "#ffcf98"} stopOpacity={0.16} />
          <stop offset="55%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor={n > 0.5 ? "#02040e" : "#2a1208"} stopOpacity={0.24 + 0.16 * n} />
        </linearGradient>
        <clipPath id={fid("skinClip")}>
          <path d={face} />
          {ears.map(({ s, t }) => (
            <path key={s} d={smoothPath(EAR(s))} transform={t} />
          ))}
          <path d={neck} />
        </clipPath>
        <clipPath id={fid("allClip")}>
          <path d={face} />
          {ears.map(({ s, t }) => (
            <path key={s} d={smoothPath(EAR(s))} transform={t} />
          ))}
          <path d={neck} />
          <path d={smoothPath(HAIR_PTS)} />
        </clipPath>
        <clipPath id={fid("mouth")}>
          <path d={m.opening} />
        </clipPath>
      </defs>

      {/* ============ SCULPTED SKIN: height map → lit ============ */}
      <g filter={`url(#${fid("lit")})`}>
        <path d={neck} fill={`url(#${fid("neckH")})`} />
        {ears.map(({ s, t }) => (
          <g key={s} transform={t}>
            <path d={smoothPath(EAR(s))} fill={`url(#${fid("earH")})`} />
            <path d={`M${s * 140} -32 C${s * 154} -40 ${s * 156} 8 ${s * 142} 30`} fill="none" stroke="#9a9a9a" strokeWidth={5} filter={`url(#${fid("b3")})`} />
            <ellipse cx={s * 142} cy={-6} rx={6} ry={14} fill="#111" opacity={0.7} filter={`url(#${fid("b3")})`} />
          </g>
        ))}
        <path d={face} fill={`url(#${fid("dome")})`} />
        <g transform={`translate(0 ${ny * 0.5})`}>
          <ellipse cx={dxE * 0.4} cy={-120} rx={78} ry={46} fill="#fff" opacity={0.35} filter={`url(#${fid("b12")})`} />
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 56 + dxE} cy={-46} rx={38} ry={10} fill="#fff" opacity={0.5} filter={`url(#${fid("b6")})`} />
          ))}
          {[-1, 1].map((s) => (
            <g key={s}>
              <ellipse cx={s * 56 + dxE} cy={-16} rx={34} ry={20} fill="#000" opacity={0.4} filter={`url(#${fid("b6")})`} />
              <ellipse cx={s * 56 + dxE} cy={-14} rx={22} ry={10} fill="#fff" opacity={0.3} filter={`url(#${fid("b3")})`} />
              <ellipse cx={s * 56 + dxE} cy={4 - cheekLift * (s > 0 ? 1 : 0.8)} rx={24} ry={5} fill="#fff" opacity={0.18 + 0.2 * e.smile} filter={`url(#${fid("b3")})`} />
            </g>
          ))}
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 118} cy={-70} rx={16} ry={34} fill="#000" opacity={0.25} filter={`url(#${fid("b12")})`} />
          ))}
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 72 + dxE} cy={30 - cheekLift * (s > 0 ? 1 : 0.7)} rx={30} ry={20} fill="#fff" opacity={0.32 + 0.2 * e.smile} filter={`url(#${fid("b12")})`} />
          ))}
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 96} cy={86} rx={16} ry={30} fill="#000" opacity={0.18} filter={`url(#${fid("b12")})`} />
          ))}
        </g>
        <g transform={`translate(0 ${ny * 0.8})`}>
          <path d={`M${dxN * 0.35} -30 L${dxN * 0.75} 36`} stroke="#fff" strokeWidth={17} strokeLinecap="round" opacity={0.75} filter={`url(#${fid("b6")})`} />
          <path d={`M${dxN * 0.35} -24 L${dxN * 0.75} 30`} stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.5} filter={`url(#${fid("b3")})`} />
          <ellipse cx={dxN} cy={46} rx={17} ry={14} fill="#fff" filter={`url(#${fid("b3")})`} />
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 20 + dxN} cy={53} rx={10} ry={9} fill="#ddd" filter={`url(#${fid("b3")})`} />
          ))}
          <ellipse cx={dxN} cy={64} rx={20} ry={5} fill="#000" opacity={0.6} filter={`url(#${fid("b3")})`} />
          {[-1, 1].map((s) => (
            <path key={s} d={`M${s * 6 + dxN * 0.8} 70 L${s * 8 + dxM} 100`} stroke="#fff" strokeWidth={4} opacity={0.4} filter={`url(#${fid("b3")})`} />
          ))}
        </g>
        {[-1, 1].map((s) => (
          <path
            key={s}
            d={`M${s * 30 + dxM} 58 C${s * 46 + dxM} 76 ${s * 52 + dxM} 96 ${s * (50 + 8 * e.smile) + dxM} ${116 - 8 * e.smile}`}
            fill="none"
            stroke="#000"
            strokeWidth={5}
            opacity={0.08 + 0.26 * Math.max(e.smile, s > 0 ? ache : 0.5 * ache)}
            filter={`url(#${fid("b3")})`}
          />
        ))}
        <path d={m.upperLip} fill="#e8e8e8" filter={`url(#${fid("b3")})`} />
        <path d={m.lowerLip} fill="#f4f4f4" filter={`url(#${fid("b3")})`} />
        <path d={m.opening} fill="#000" filter={`url(#${fid("b3")})`} />
        <ellipse cx={dxM} cy={m.lo + 32} rx={28} ry={6} fill="#000" opacity={0.45} filter={`url(#${fid("b6")})`} />
        <ellipse cx={dxM * 0.8} cy={192 + e.mouthOpen * 10} rx={36} ry={22} fill="#fff" opacity={0.55} filter={`url(#${fid("b12")})`} />
        <path d="M-90 170 C-40 238 40 238 90 170" fill="none" stroke="#000" strokeWidth={18} opacity={0.4} filter={`url(#${fid("b6")})`} />
      </g>

      {/* ============ SKIN COLOUR ZONES (multiply over the lit form) ============ */}
      <g clipPath={`url(#${fid("skinClip")})`} style={{ mixBlendMode: "multiply" }}>
        <g filter={`url(#${fid("b12")})`}>
          {[-1, 1].map((s) => (
            <ellipse key={s} cx={s * 72 + dxE} cy={44 - cheekLift} rx={30} ry={18} fill="#e7a08c" opacity={0.5 + 0.2 * e.smile} />
          ))}
          <ellipse cx={dxN} cy={44} rx={20} ry={16} fill="#e49786" opacity={0.6} />
          {[-1, 1].map((s) => (
            <ellipse key={`e${s}`} cx={s * 146} cy={-6} rx={16} ry={40} fill="#e0907c" opacity={0.6} />
          ))}
          {[-1, 1].map((s) => (
            <ellipse key={`u${s}`} cx={s * 56 + dxE} cy={-16} rx={30} ry={18} fill="#a77a68" opacity={0.45 + 0.25 * n} />
          ))}
          <path d={beardD} fill="#a99189" opacity={0.35} />
        </g>
        <path d={m.upperLip} fill={DTSIDI.LIP_UP} opacity={0.85} filter={`url(#${fid("b3")})`} />
        <path d={m.lowerLip} fill={DTSIDI.LIP_LO} opacity={0.8} filter={`url(#${fid("b3")})`} />
      </g>
      <g clipPath={`url(#${fid("skinClip")})`} opacity={0.32}>
        <rect x={-200} y={-300} width={400} height={620} filter={`url(#${fid("grain")})`} />
      </g>
      <path d={`M${m.X(-m.cx * 0.45)} ${m.lo + 12} Q${m.X(0)} ${m.lo + 17} ${m.X(m.xR * 0.45)} ${m.lo + 12}`} fill="none" stroke="#fff" strokeOpacity={0.24} strokeWidth={3.5} strokeLinecap="round" filter={`url(#${fid("b3")})`} />

      {/* ============ MOUTH INTERIOR (teeth, braces) ============ */}
      {m.gap > 2.4 ? (
        <g>
          <path d={m.opening} fill="#2a0d0a" />
          <g clipPath={`url(#${fid("mouth")})`}>
            <rect x={m.X(-m.cx)} y={m.up - 2} width={m.cx + m.xR} height={10 + 5 * e.smile} rx={3} fill="#efe8de" opacity={clamp01((m.gap - 3) / 4)} />
            <rect x={m.X(-m.cx)} y={m.up + 8 + 5 * e.smile} width={m.cx + m.xR} height={5} fill="#000" opacity={0.25} />
            <rect x={m.X(-m.cx)} y={m.lo - 8} width={m.cx + m.xR} height={8} rx={3} fill="#ddd5c9" opacity={clamp01(e.pain * 1.2 + e.mouthOpen)} />
            {[-30, -15, 0, 15, 30].map((x) => (
              <line key={x} x1={m.X(x - 7.5)} y1={m.up - 2} x2={m.X(x - 7.5)} y2={m.up + 9} stroke="#cbbfae" strokeWidth={1} opacity={0.8} />
            ))}
            {braces ? (
              <g opacity={clamp01((m.gap - 3) / 4)}>
                <line x1={m.X(-m.cx)} y1={m.up + 3.5} x2={m.X(m.xR)} y2={m.up + 3.5} stroke="#c9ced6" strokeWidth={1.2} />
                {[-30, -15, 0, 15, 30].map((x) => (
                  <g key={x}>
                    <rect x={m.X(x) - 3.2} y={m.up + 1} width={6.4} height={5.4} rx={1.2} fill="#9aa2ad" />
                    <rect x={m.X(x) - 2} y={m.up + 1.5} width={2.4} height={1.6} fill="#fff" opacity={0.85} />
                  </g>
                ))}
              </g>
            ) : null}
            <rect x={m.X(-m.cx)} y={m.up - 4} width={12} height={30} fill="#000" opacity={0.35} />
            <rect x={m.X(m.xR - 12)} y={m.up - 4} width={12} height={30} fill="#000" opacity={0.35} />
          </g>
        </g>
      ) : (
        <path d={`M${m.X(-m.cx)} ${m.cyL} C${m.X(-m.cx * 0.5)} ${m.up + 1.5} ${m.X(m.xR * 0.5)} ${m.up + 1.5} ${m.X(m.xR)} ${m.cyR}`} fill="none" stroke="#3a1510" strokeWidth={1.8} opacity={0.85} />
      )}

      {/* ============ EYES ============ */}
      <g transform={`translate(0 ${ny})`}>
        <Eye s={-1} e={e} night={n} pid={id} dx={dxE} ache={0} />
        <Eye s={1} e={e} night={n} pid={id} dx={dxE} ache={ache} />
      </g>
      <g filter={`url(#${fid("b3")})`}>
        {[-1, 1].map((s) => (
          <path key={s} d={`M${s * 8 + dxE} -72 q${s * 3} 10 ${s * 1} 18`} fill="none" stroke="#5a3020" strokeWidth={2.4} opacity={0.6 * Math.max(e.pain, 0.5 * e.concern)} />
        ))}
        {[0, 1].map((i) => (
          <path key={i} d={`M${-44 + i * 6 + dxE} ${-106 + i * 12} Q${dxE} ${-112 + i * 12 - 5 * e.surprise} ${44 - i * 6 + dxE} ${-106 + i * 12}`} fill="none" stroke="#5a3020" strokeWidth={2} opacity={0.35 * Math.max(e.pain, e.surprise, 0.6 * e.concern)} />
        ))}
      </g>

      {/* ============ BEARD (lit texture) + stray hairs ============ */}
      {/* solid dark base (soft edge) so the beard reads black and dense */}
      <g filter={`url(#${fid("b3")})`}>
        <path d={beardD} fill="#0d0907" opacity={0.45} />
        <path d={mousD} fill="#0d0907" opacity={0.8} />
      </g>
      {/* density: lighter on the cheeks, full on the chin/jaw and the moustache */}
      <g filter={`url(#${fid("beard")})`}>
        <path d={beardD} fill="#fff" fillOpacity={0.55} />
        <path d={smoothPath(CHIN_CORE.map(([x, y]) => [x + dxM, y + e.mouthOpen * 14 * (y / 230)] as Pt))} fill="#fff" fillOpacity={0.7} />
        <path d={mousD} fill="#fff" fillOpacity={0.85} />
      </g>
      {BEARD_EDGE.map((h, i) => (
        <line key={i} x1={h.x + dxM * (1 - Math.abs(h.x) / 150)} y1={h.y} x2={h.x + dxM * (1 - Math.abs(h.x) / 150) + h.dx} y2={h.y + h.dy} stroke="#0d0807" strokeWidth={1.1} opacity={h.o} strokeLinecap="round" />
      ))}

      {/* ============ BROWS ============ */}
      <g transform={`translate(0 ${ny})`}>
        <Brow s={-1} e={e} dx={dxE} ache={0} filter={`url(#${fid("brow")})`} />
        <Brow s={1} e={e} dx={dxE} ache={ache} filter={`url(#${fid("brow")})`} />
      </g>

      {/* ============ GLASSES ============ */}
      <Glasses dx={dxE} rig={rig} pid={id} nod={nod} frame={frame} />

      {/* ============ HAIR (lit coils) ============ */}
      <g transform={`translate(${yaw * 8} 0)`}>
        <path d="M-124 -100 L-114 -140 L-86 -164 L-42 -174 L0 -176 L42 -174 L86 -164 L114 -140 L124 -100" fill="none" stroke="#2a140a" strokeWidth={10} opacity={0.35} filter={`url(#${fid("b6")})`} transform="translate(0 8)" />
        <g filter={`url(#${fid("hair")})`}>
          <path d={smoothPath(HAIR_PTS)} fill="#fff" />
          {FUZZ.map((f, i) => (
            <circle key={i} cx={f[0]} cy={f[1]} r={f[2]} fill="#fff" />
          ))}
        </g>
      </g>

      {/* ============ LIGHT: colour cast, phone glow, rim ============ */}
      <g clipPath={`url(#${fid("allClip")})`}>
        <rect x={-190} y={-290} width={380} height={610} fill={`url(#${fid("cast")})`} />
        <rect x={-190} y={-290} width={380} height={610} fill={`url(#${fid("phone")})`} opacity={(light.phone ?? 0) * 0.5} />
      </g>
      <path
        d={rig.az > 270 ? "M122 -112 C136 -40 134 30 124 80 C114 118 100 142 82 160" : "M-122 -112 C-136 -40 -134 30 -124 80 C-114 118 -100 142 -82 160"}
        fill="none"
        stroke={n > 0.5 ? "#a9c8ff" : "#ffe1b8"}
        strokeWidth={3}
        opacity={0.45}
        strokeLinecap="round"
        filter={`url(#${fid("b6")})`}
      />
      {collar ? (
        <g>
          <path d="M-72 236 C-30 254 30 254 72 236 L84 300 L-84 300 Z" fill={collar} />
          <path d="M-72 236 C-30 254 30 254 72 236" fill="none" stroke="#000" strokeOpacity={0.3} strokeWidth={5} />
          {Array.from({ length: 13 }, (_, i) => -66 + i * 11).map((x) => (
            <line key={x} x1={x} y1={240} x2={x * 1.15} y2={298} stroke="#000" strokeOpacity={0.12} strokeWidth={2} />
          ))}
        </g>
      ) : null}
      {[[-100, -100], [-114, -62], [108, -92], [-40, -150]].map(([x, y], i) => (
        <g key={i} opacity={light.sweat ?? 0}>
          <ellipse cx={x + 1.5} cy={y + 3} rx={4.5} ry={6} fill="#2a1208" opacity={0.25} />
          <path d={`M${x} ${y - 8} C${x + 5} ${y} ${x + 5} ${y + 6} ${x} ${y + 6} C${x - 5} ${y + 6} ${x - 5} ${y} ${x} ${y - 8} Z`} fill="#dbe8ff" opacity={0.5} />
          <circle cx={x - 1.4} cy={y + 0.5} r={1.5} fill="#fff" />
        </g>
      ))}
    </g>
  );
};
