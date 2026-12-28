import React from "react";
import { random } from "remotion";
import {
  BONE,
  DENTIN,
  floorPoint,
  GUM_L,
  GUM_R,
  INFECTED,
  LESION,
  OUTER,
  pointInPoly,
  Pt,
  PULP,
  smoothPath,
  TERTIARY,
  VIEW_H,
  VIEW_W,
} from "./geometry";
import { ToothState } from "./timeline";

/* ------------------------ precomputed static geometry ------------------------ */

const P_OUTER = smoothPath(OUTER);
const P_DENTIN = smoothPath(DENTIN);
const P_PULP = smoothPath(PULP);
const P_LESION = smoothPath(LESION);
const P_INFECTED = smoothPath(INFECTED);
const P_BONE = smoothPath(BONE, 0.6);
const P_GUM_L = smoothPath(GUM_L);
const P_GUM_R = smoothPath(GUM_R);
const P_TERTIARY = smoothPath(TERTIARY);

const polyLen = (pts: Pt[]) => {
  let L = 0;
  for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return L;
};
const samplePoly = (pts: Pt[], u: number): Pt => {
  const target = polyLen(pts) * u;
  let acc = 0;
  for (let i = 1; i < pts.length; i++) {
    const seg = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (acc + seg >= target) {
      const k = (target - acc) / seg;
      return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k];
    }
    acc += seg;
  }
  return pts[pts.length - 1];
};

/** Dentinal tubules: S-shaped lines running from the DEJ / root surface to the pulp. */
const tubules = (() => {
  const pairs: [Pt[], Pt[], number][] = [
    [DENTIN.slice(5, 19), PULP.slice(5, 18), 64], // crown
    [DENTIN.slice(0, 5).reverse(), PULP.slice(0, 5).reverse(), 20], // mesial root, outer wall
    [DENTIN.slice(18, 23), PULP.slice(16, 21), 20], // distal root, outer wall
  ];
  let d = "";
  for (const [a, b, n] of pairs) {
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n;
      const p = samplePoly(a, u);
      const q = samplePoly(b, u);
      const dx = q[0] - p[0];
      const dy = q[1] - p[1];
      const L = Math.hypot(dx, dy) || 1;
      const nx = -dy / L;
      const ny = dx / L;
      const s = 10 + random(`tub${i}${n}`) * 6;
      d += `M${p[0].toFixed(1)},${p[1].toFixed(1)}C${(p[0] + dx * 0.33 + nx * s).toFixed(1)},${(p[1] + dy * 0.33 + ny * s).toFixed(1)} ${(p[0] + dx * 0.66 - nx * s).toFixed(1)},${(p[1] + dy * 0.66 - ny * s).toFixed(1)} ${q[0].toFixed(1)},${q[1].toFixed(1)}`;
    }
  }
  return d;
})();

/** Enamel rods: fine lines radiating from the DEJ towards the surface. */
const enamelRods = (() => {
  let d = "";
  const c: Pt = [500, 620];
  for (let i = 0; i < 150; i++) {
    const a = Math.PI * (1.02 + (i / 149) * 0.96);
    const r0 = 150 + random(`er${i}`) * 30;
    d += `M${(c[0] + Math.cos(a) * r0).toFixed(1)},${(c[1] + Math.sin(a) * r0).toFixed(1)}L${(c[0] + Math.cos(a) * 520).toFixed(1)},${(c[1] + Math.sin(a) * 520).toFixed(1)}`;
  }
  return d;
})();

/** Marrow spaces of the alveolar bone. */
const marrow = Array.from({ length: 46 }, (_, i) => {
  const x = 40 + random(`mx${i}`) * 920;
  const y = 800 + random(`my${i}`) * 680;
  return { x, y, rx: 8 + random(`mr${i}`) * 22, ry: 6 + random(`ms${i}`) * 14, a: random(`ma${i}`) * 180 };
}).filter((m) => !pointInPoly([m.x, m.y], OUTER));

/** Pulp blood vessels (centre of each canal + chamber loops). */
const VESSELS = [
  "M350,1385 C350,1150 354,960 372,830 C388,730 430,690 470,684 C490,681 510,681 530,684 C570,690 612,730 628,830 C646,960 650,1150 650,1385",
  "M410,600 C420,650 450,668 480,664",
  "M590,600 C580,650 550,668 520,664",
  "M418,470 C440,505 470,512 500,508 C530,512 560,505 582,470",
];

/** Bacteria seeded inside the lesion. Kind 0 = cocci chain (S. mutans), 1 = rod (Lactobacillus). */
const BACTERIA = (() => {
  const out: { p: Pt; kind: number; a: number; seed: number; band: boolean }[] = [];
  let i = 0;
  let band = 0;
  while ((out.length < 16 || band < 11) && i < 8000) {
    const p: Pt = [360 + random(`bx${i}`) * 290, 240 + random(`by${i}`) * 255];
    i++;
    if (!pointInPoly(p, LESION) || p[1] < 262) continue;
    const inBand = !pointInPoly(p, INFECTED) && p[1] > 400;
    if (out.length >= 16 && !inBand) continue;
    if (inBand && band >= 11) continue;
    if (out.some((b) => Math.hypot(b.p[0] - p[0], b.p[1] - p[1]) < (p[1] > 400 ? 14 : 30))) continue;
    if (inBand) band++;
    out.push({ p, kind: random(`bk${i}`) > 0.55 ? 1 : 0, a: random(`ba${i}`) * 180, seed: i, band: inBand });
  }
  return out;
})();

/* ------------------------------- component ------------------------------- */

type Props = { s: ToothState; t: number };

export const Tooth: React.FC<Props> = ({ s, t }) => {
  const P_CAV = smoothPath(s.cavity, 0.9);
  const floor = floorPoint(s.cavity);
  const top = 222;
  const fillY = floor[1] - (floor[1] - top) * s.fill;
  const pulse = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 1.1);
  const pulpRed = Math.min(1, s.danger * 1.2 + s.exposure);
  const dangerPulse = pulpRed * (0.55 + 0.45 * pulse);
  const vitalPulse = s.vital * (0.6 + 0.4 * Math.sin(t * Math.PI * 2 * 1.15));

  return (
    <svg width={VIEW_W} height={VIEW_H} viewBox={`0 0 ${VIEW_W} ${VIEW_H}`} style={{ overflow: "visible" }}>
      <defs>
        <linearGradient id="enamelG" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="0.35" stopColor="#f3f1ea" />
          <stop offset="0.7" stopColor="#dfe3e6" />
          <stop offset="1" stopColor="#c4cbd2" />
        </linearGradient>
        <radialGradient id="dentinG" cx="0.42" cy="0.3" r="0.75">
          <stop offset="0" stopColor="#f7dc9a" />
          <stop offset="0.45" stopColor="#e9c072" />
          <stop offset="1" stopColor="#c8933f" />
        </radialGradient>
        <radialGradient id="pulpG" cx="0.5" cy="0.28" r="0.7">
          <stop offset="0" stopColor="#ff8a95" />
          <stop offset="0.45" stopColor="#e2475c" />
          <stop offset="1" stopColor="#8e1630" />
        </radialGradient>
        <radialGradient id="infectedG" cx="0.5" cy="0.2" r="0.8">
          <stop offset="0" stopColor="#1a0b04" />
          <stop offset="0.55" stopColor="#3b1d0b" />
          <stop offset="1" stopColor="#6a3812" />
        </radialGradient>
        <linearGradient id="affectedG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#9a5a1c" />
          <stop offset="1" stopColor="#c98a32" />
        </linearGradient>
        <linearGradient id="compositeG" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ebe1ca" />
          <stop offset="0.55" stopColor="#d8c9a8" />
          <stop offset="1" stopColor="#b9a47c" />
        </linearGradient>
        <linearGradient id="cavityG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#060b13" />
          <stop offset="1" stopColor="#152131" />
        </linearGradient>
        <radialGradient id="boneG" cx="0.5" cy="0.2" r="0.9">
          <stop offset="0" stopColor="#b3a185" />
          <stop offset="1" stopColor="#6e604e" />
        </radialGradient>
        <linearGradient id="gumG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f19aa7" />
          <stop offset="1" stopColor="#c8606f" />
        </linearGradient>
        <radialGradient id="bloodG" cx="0.5" cy="0.4" r="0.6">
          <stop offset="0" stopColor="#ff5a68" />
          <stop offset="0.6" stopColor="#d01f37" />
          <stop offset="1" stopColor="#7d0b1d" />
        </radialGradient>
        <radialGradient id="keyLight" cx="0.3" cy="0.12" r="0.7">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0.55" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </radialGradient>
        <filter id="grain" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" />
          <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.22  0 0 0 0 0.08  0 0 0 0.9 -0.35" />
        </filter>
        <filter id="soft" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="6" />
        </filter>
        <filter id="blur2">
          <feGaussianBlur stdDeviation="2" />
        </filter>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="14" result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="22" />
        </filter>
        <clipPath id="clipOuter">
          <path d={P_OUTER} />
        </clipPath>
        <clipPath id="clipDentin">
          <path d={P_DENTIN} />
        </clipPath>
        <clipPath id="clipPulp">
          <path d={P_PULP} />
        </clipPath>
        <clipPath id="clipCav">
          <path d={P_CAV} />
        </clipPath>
        <clipPath id="clipInfected">
          <path d={P_INFECTED} />
        </clipPath>
        <clipPath id="clipLesion">
          <path d={P_LESION} />
        </clipPath>
        <mask id="cavMask" maskUnits="userSpaceOnUse" x="0" y="0" width={VIEW_W} height={VIEW_H}>
          <rect width={VIEW_W} height={VIEW_H} fill="white" />
          <path d={P_CAV} fill="black" />
        </mask>
      </defs>

      {/* ---------------- supporting tissues ---------------- */}
      <g opacity={0.9}>
        <path d={P_BONE} fill="url(#boneG)" />
        <g opacity={0.16}>
          {marrow.map((m, i) => (
            <ellipse key={i} cx={m.x} cy={m.y} rx={m.rx} ry={m.ry} transform={`rotate(${m.a} ${m.x} ${m.y})`} fill="#5c4a38" />
          ))}
        </g>
        <path d={P_BONE} fill="none" stroke="#e9dcc2" strokeOpacity={0.5} strokeWidth={4} />
        {/* periodontal ligament space */}
        <path d={P_OUTER} fill="none" stroke="#3b2a22" strokeWidth={18} strokeOpacity={0.55} />
      </g>

      {/* soft contact shadow */}
      <path d={P_OUTER} fill="#000" opacity={0.28} filter="url(#shadow)" transform="translate(10 14)" />

      {/* ---------------- hard tissues (masked by the cavity) ---------------- */}
      <g mask="url(#cavMask)">
        {/* enamel */}
        <path d={P_OUTER} fill="url(#enamelG)" />
        <g clipPath="url(#clipOuter)">
          <path d={enamelRods} stroke="#9aa6b2" strokeWidth={1.1} strokeOpacity={0.22} fill="none" />
        </g>

        {/* dentin */}
        <path d={P_DENTIN} fill="url(#dentinG)" />
        <g clipPath="url(#clipDentin)">
          <rect width={VIEW_W} height={VIEW_H} filter="url(#grain)" opacity={0.35} />
          <path d={tubules} stroke="#9c6a2a" strokeWidth={1.6} strokeOpacity={0.38} fill="none" />
          {/* DEJ inner shadow */}
          <path d={P_DENTIN} fill="none" stroke="#7a4f1d" strokeWidth={10} strokeOpacity={0.25} filter="url(#blur2)" />
        </g>

        {/* carious lesion: affected (outer band) + infected (core) */}
        <g>
          <path d={P_LESION} fill="url(#affectedG)" opacity={0.95} />
          <g clipPath="url(#clipLesion)">
            <rect width={VIEW_W} height={VIEW_H} filter="url(#grain)" opacity={0.6} />
          </g>
          <path d={P_INFECTED} fill="url(#infectedG)" />
          <g clipPath="url(#clipInfected)">
            <rect width={VIEW_W} height={VIEW_H} filter="url(#grain)" opacity={0.9} style={{ mixBlendMode: "multiply" }} />
            <path d={tubules} stroke="#120600" strokeWidth={2.2} strokeOpacity={0.35} fill="none" />
          </g>
          <path d={P_LESION} fill="none" stroke="#5a3410" strokeOpacity={0.5} strokeWidth={3} filter="url(#blur2)" />
          {/* lesion contrast flash during the explanation */}
          <path d={P_LESION} fill="none" stroke="#ffb347" strokeWidth={4} opacity={s.lesionVis * 0.9} filter="url(#glow)" />
        </g>

        {/* highlight: thin affected layer intentionally left over the pulp */}
        <g clipPath="url(#clipLesion)" opacity={s.bandGlow}>
          <path d={P_INFECTED} fill="none" stroke="#ffd36b" strokeWidth={90} strokeOpacity={0.28} />
        </g>
      </g>

      {/* ---------------- cavity (empty space) ---------------- */}
      <path d={P_CAV} fill="url(#cavityG)" />
      <path d={P_CAV} fill="none" stroke="#f7e2b0" strokeOpacity={0.55} strokeWidth={2.5} />
      <g clipPath="url(#clipCav)">
        <path d={P_CAV} fill="none" stroke="#000" strokeOpacity={0.6} strokeWidth={16} filter="url(#blur2)" />
      </g>
      {/* cleaned periphery highlight (walls on hard dentin) */}
      <path
        d={P_CAV}
        fill="none"
        stroke="#5ff2c9"
        strokeWidth={5}
        opacity={s.periphGlow}
        strokeDasharray="2 0"
        filter="url(#glow)"
      />

      {/* ---------------- pulp ---------------- */}
      <g>
        <path d={P_PULP} fill="url(#pulpG)" />
        <g clipPath="url(#clipPulp)">
          {VESSELS.map((d, i) => (
            <path key={i} d={d} fill="none" stroke={i === 0 ? "#7a0d24" : "#a3203b"} strokeWidth={i === 0 ? 7 : 4} strokeOpacity={0.55} />
          ))}
          <path d={P_PULP} fill="none" stroke="#ffd0d6" strokeWidth={5} strokeOpacity={0.22} strokeDasharray="2 4" />
          <rect width={VIEW_W} height={VIEW_H} fill="#ff2340" opacity={dangerPulse * 0.35} />
          <rect width={VIEW_W} height={VIEW_H} fill="#ff9fb0" opacity={vitalPulse * 0.25} />
        </g>
        <path d={P_PULP} fill="none" stroke="#ff4d6a" strokeWidth={6} opacity={dangerPulse * 0.9} filter="url(#glow)" />
        <path d={P_PULP} fill="none" stroke="#ffc2cf" strokeWidth={5} opacity={vitalPulse * 0.7} filter="url(#glow)" />
      </g>

      {/* tertiary (reactionary) dentin forming on the pulp roof */}
      <g opacity={s.tertiary}>
        <path d={P_TERTIARY} fill="#f2e2b6" transform={`translate(0 ${(1 - s.tertiary) * 14})`} />
        <path d={P_TERTIARY} fill="none" stroke="#fff6d8" strokeWidth={2} transform={`translate(0 ${(1 - s.tertiary) * 14})`} />
      </g>

      {/* pulp exposure: bleeding into the over-prepared cavity */}
      {s.exposure > 0.01 ? (
        <g>
          <ellipse cx={500} cy={528} rx={10 + 44 * s.exposure} ry={6 + 26 * s.exposure} fill="url(#bloodG)" />
          <ellipse cx={500} cy={528} rx={20 + 70 * s.exposure} ry={14 + 40 * s.exposure} fill="none" stroke="#ff3b52" strokeWidth={4} opacity={0.8 * s.exposure} filter="url(#glow)" />
          <ellipse cx={490} cy={520} rx={10 * s.exposure} ry={5 * s.exposure} fill="#fff" opacity={0.5} />
        </g>
      ) : null}

      {/* ---------------- bacteria ---------------- */}
      {BACTERIA.map((b, i) => {
        if (pointInPoly(b.p, s.cavity)) return null; // removed with the excavated tissue
        const act = s.activity;
        const wob = Math.sin(t * (3 + (b.seed % 5)) + b.seed) * 3 * act;
        const x = b.p[0] + wob;
        const y = b.p[1] + Math.cos(t * 2.3 + b.seed) * 2 * act;
        const hue = act > 0.5 ? "#b44fc4" : "#4d4457";
        const scale = (0.6 + 0.2 * act) * (0.9 + 0.2 * random(`bs${b.seed}`));
        const op = b.band ? 0.55 + 0.45 * s.bacteriaFocus : 0.35 + 0.35 * act;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${b.a + wob * 4}) scale(${scale})`} opacity={op}>
            {b.kind === 1 ? (
              <>
                <rect x={-9} y={-3.2} width={18} height={6.4} rx={3.2} fill={hue} />
                <rect x={-7} y={-1.4} width={9} height={2} rx={1} fill="#fff" opacity={0.45} />
              </>
            ) : (
              [-7, 0, 7].map((dx) => (
                <g key={dx}>
                  <circle cx={dx} cy={0} r={3.6} fill={hue} />
                  <circle cx={dx - 1} cy={-1.2} r={1.2} fill="#fff" opacity={0.5} />
                </g>
              ))
            )}
            {act > 0.5 ? <circle r={13} fill={hue} opacity={0.12 * act} /> : <circle r={11} fill="none" stroke="#f1e3ff" strokeOpacity={0.35 * s.bacteriaFocus} strokeWidth={1.2} strokeDasharray="2 3" />}
          </g>
        );
      })}

      {/* ---------------- restoration ---------------- */}
      {s.liner > 0.01 ? (
        <g clipPath="url(#clipCav)">
          <rect x={0} y={floor[1] - 6 - 14 * s.liner} width={VIEW_W} height={40} fill="#f4efe2" opacity={s.liner} />
          <rect x={0} y={floor[1] - 6 - 14 * s.liner} width={VIEW_W} height={2} fill="#ffffff" opacity={0.7 * s.liner} />
        </g>
      ) : null}
      {s.fill > 0.001 ? (
        <g clipPath="url(#clipCav)">
          <rect x={0} y={fillY} width={VIEW_W} height={VIEW_H} fill="url(#compositeG)" />
          {/* meniscus of the flowing composite */}
          <ellipse cx={500} cy={fillY} rx={160} ry={6} fill="#ffffff" opacity={0.7 * (1 - s.fill * 0.6)} />
          <path d={P_CAV} fill="none" stroke="#000" strokeOpacity={0.12} strokeWidth={10} filter="url(#blur2)" />
          <rect x={0} y={fillY} width={VIEW_W} height={VIEW_H} fill="url(#keyLight)" opacity={0.25} />
          <path d="M420,250 C460,262 540,262 580,250" stroke="#fff" strokeWidth={6} strokeOpacity={0.35 * s.fill} fill="none" filter="url(#blur2)" />
          {/* incremental layers */}
          {[0.33, 0.66].map((k) => (
            <rect key={k} x={0} y={floor[1] - (floor[1] - top) * k} width={VIEW_W} height={1.5} fill="#cfc8b6" opacity={s.fill > k ? 0.5 : 0} />
          ))}
        </g>
      ) : null}
      {/* margin seal */}
      <path d={P_CAV} fill="none" stroke="#7ef0ff" strokeWidth={3} opacity={s.seal * 0.6} filter="url(#glow)" />
      {/* curing light wash */}
      <g clipPath="url(#clipCav)">
        <rect width={VIEW_W} height={VIEW_H} fill="#5ec8ff" opacity={s.cure * 0.28} />
      </g>
      <path d={P_CAV} fill="none" stroke="#8fdcff" strokeWidth={3} opacity={s.cure * 0.9} filter="url(#glow)" />

      {/* ---------------- nutrients (sugars) blocked by the seal ---------------- */}
      {s.nutrients > 0.01
        ? Array.from({ length: 10 }, (_, i) => {
            const period = 1.6;
            const ph = ((t + i * 0.37) % period) / period;
            const x = 430 + random(`nx${i}`) * 140;
            const yTop = 70;
            const hit = 224;
            const y = ph < 0.6 ? yTop + (hit - yTop) * (ph / 0.6) : hit - 40 * Math.sin(((ph - 0.6) / 0.4) * Math.PI) * 0.8;
            const op = s.nutrients * (ph < 0.6 ? 1 : 1 - (ph - 0.6) / 0.4);
            return (
              <g key={i} transform={`translate(${x} ${y}) rotate(${t * 60 + i * 30})`} opacity={op}>
                <polygon points="0,-7 6,-3.5 6,3.5 0,7 -6,3.5 -6,-3.5" fill="#ffe08a" stroke="#fff7d6" strokeWidth={1.2} />
              </g>
            );
          })
        : null}

      {/* ---------------- avoided root canal treatment (ghost files) ---------------- */}
      {s.rctGhost > 0.01 ? (
        <g opacity={s.rctGhost}>
          {[
            "M398,560 C384,760 356,1000 351,1378",
            "M602,560 C616,760 644,1000 649,1378",
          ].map((d, i) => (
            <g key={i}>
              <path d={d} fill="none" stroke="#9fe8ff" strokeWidth={9} strokeOpacity={0.35} />
              <path d={d} fill="none" stroke="#e6fbff" strokeWidth={3} strokeDasharray="10 7" />
            </g>
          ))}
        </g>
      ) : null}

      {/* key light & rim light on the whole tooth */}
      <path d={P_OUTER} fill="url(#keyLight)" style={{ mixBlendMode: "screen" }} />
      <path d={P_OUTER} fill="none" stroke="#ffffff" strokeWidth={3} strokeOpacity={0.6} />
      <path d={P_OUTER} fill="none" stroke="#8fd8ff" strokeWidth={10} strokeOpacity={0.18} filter="url(#blur2)" transform="translate(3 0)" />

      {/* golden rim light: the preserved, restored tooth */}
      {s.gold > 0.01 ? (
        <path d={P_OUTER} fill="none" stroke="#ffcf5a" strokeWidth={7} opacity={s.gold * (0.75 + 0.25 * Math.sin(t * 4))} filter="url(#glow)" />
      ) : null}

      {/* gingiva */}
      <path d={P_GUM_L} fill="url(#gumG)" opacity={0.92} />
      <path d={P_GUM_R} fill="url(#gumG)" opacity={0.92} />
    </svg>
  );
};

export const BACTERIA_BAND_COUNT = BACTERIA.filter((b) => b.band).length;
