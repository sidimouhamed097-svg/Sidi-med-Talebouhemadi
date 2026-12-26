import React from "react";
import { smoothPath } from "../../studio";
import type { Pt } from "../../studio";
import { C } from "./palette";

/**
 * Bucco-lingual section of a root-treated lower molar (through the mesial root), drawn as a
 * clinical illustration for the biomechanics beats. Buccal is on the left.
 * Scale: crown height (cusp tip → CEJ) ≈ 7.5 mm ≈ 330 px, so 1 mm ≈ 44 px.
 *
 * Modes:
 *  - "weak": MOD + access cavity restored with a direct filling; thin cusp walls; under an
 *    opposing cusp the walls flex outward (wedging), stress concentrates at the cusp bases and
 *    a crack can start there and run down the root.
 *  - "crowned": same tooth prepared (2 mm ferrule of sound dentin) and covered by a ceramic crown;
 *    the load is spread over the whole tooth and into the bone.
 */

const MM = 44;
const CX = 540;
const CEJ = 790;
const BONE = 880; // alveolar crest ≈ 2 mm below the CEJ

/** Outer contour (clockwise from the buccal cusp tip). */
const OUTER: Pt[] = [
  [352, 452], [318, 500], [300, 570], [304, 660], [322, 735], [338, CEJ], [348, 900], [366, 1030], [392, 1160], [430, 1280], [476, 1366],
  [520, 1392], [560, 1392], [604, 1366], [650, 1280], [688, 1160], [714, 1030], [732, 900], [742, CEJ], [758, 735], [776, 660], [780, 570], [762, 500], [728, 452],
  [700, 440], [680, 452], [660, 478], // lingual cusp inner slope (is cut by the cavity)
  [420, 478], [400, 452], [380, 440],
];
/** Enamel cap: outer crown contour (stroked & clipped inside the tooth). */
const ENAMEL: Pt[] = [[338, CEJ], [322, 735], [304, 660], [300, 570], [318, 500], [352, 452], [380, 440], [400, 452], [420, 478], [660, 478], [680, 452], [700, 440], [728, 452], [762, 500], [780, 570], [776, 660], [758, 735], [742, CEJ]];
/** Cavity (MOD + access, down to the chamber floor), filled with a direct restoration. */
const FILL: Pt[] = [[402, 470], [412, 560], [422, 650], [446, 712], [500, 732], [580, 732], [634, 712], [658, 650], [668, 560], [678, 470], [610, 496], [540, 504], [470, 496]];
/** Canals (gutta-percha), buccal and lingual canal of the mesial root. */
const CANAL_B: Pt[] = [[488, 724], [492, 860], [500, 1020], [512, 1200], [526, 1366]];
const CANAL_L: Pt[] = [[592, 724], [588, 860], [580, 1020], [568, 1200], [554, 1366]];
/** Fracture path: from the lingual cusp base (cavity floor corner) obliquely down the root. */
const CRACK: Pt[] = [[652, 690], [668, 760], [684, 840], [694, 940], [700, 1050], [702, 1150], [700, 1240]];

/* -------- crowned mode -------- */
const FINISH = CEJ - 8; // finish line just above the CEJ
const FERRULE_TOP = FINISH - 2 * MM; // 2 mm of sound dentin above the finish line
const PREP: Pt[] = [[341, FINISH], [350, FERRULE_TOP], [362, 600], [384, 532], [430, 516], [650, 516], [696, 532], [718, 600], [730, FERRULE_TOP], [739, FINISH]];
const CORE: Pt[] = [[392, FERRULE_TOP + 4], [384, 532], [430, 516], [650, 516], [696, 532], [688, FERRULE_TOP + 4], [634, 712], [580, 732], [500, 732], [446, 712]];

/* ---------------------------------------------------------------- helpers */
const open = (pts: Pt[]) => {
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    const c1: Pt = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2: Pt = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0]},${p2[1]}`;
  }
  return d;
};
const poly = (pts: Pt[]) => "M" + pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" L") + " Z";

/** Partial polyline by arc length fraction. */
const partial = (pts: Pt[], f: number): Pt[] => {
  if (f >= 1) return pts;
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let left = Math.max(0, f) * total;
  const out: Pt[] = [pts[0]];
  for (let i = 0; i < seg.length; i++) {
    if (left >= seg[i]) {
      out.push(pts[i + 1]);
      left -= seg[i];
    } else {
      const k = left / seg[i];
      out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]);
      break;
    }
  }
  return out;
};

/** Cusp flexure: crown points above the cavity floor are pushed out bucco-lingually. */
const flexPts = (pts: Pt[], flex: number): Pt[] =>
  pts.map(([x, y]) => {
    const h = Math.min(1, Math.max(0, (720 - y) / 270)); // 0 at the cavity floor, 1 at the cusp tips
    const s = x < CX ? -1 : 1;
    return [x + s * flex * h * h * 14, y + flex * h * 2];
  });

export type SectionProps = {
  mode: "weak" | "crowned";
  /** 0..1 compression by the opposing cusp */
  press: number;
  /** 0..1 stress map visibility */
  stress: number;
  /** 0..1 crack length */
  crack: number;
  /** 0..1 separation of the lingual fragment */
  split: number;
  /** 0..1 highlight on the root-canal fillings */
  gpGlow: number;
  /** 0..1 force-distribution arrows (crowned) */
  spread: number;
  /** 0..1 ferrule highlight (crowned) */
  ferrule: number;
  /** 0..1 overall reveal (draw-on) */
  reveal: number;
  t: number;
};

export const Section2D: React.FC<SectionProps> = ({ mode, press, stress, crack, split, gpGlow, spread, ferrule, reveal, t }) => {
  const weak = mode === "weak";
  const flex = weak ? press * (1 - split) : press * 0.12;
  const outer = flexPts(OUTER, flex);
  const enamel = flexPts(ENAMEL, flex);
  const fill = flexPts(FILL, flex);
  const crackPts = partial(CRACK, crack);
  // fragment clip regions (left of the crack / right of it), crack extended to the frame edges
  const ext: Pt[] = [[CRACK[0][0] + 6, 0], ...CRACK, [CRACK[CRACK.length - 1][0] - 4, 1920]];
  const leftClip = poly([[0, 0], ...ext, [0, 1920]]);
  const rightClip = poly([[1080, 0], ...ext, [1080, 1920]]);
  const opp = weak ? 466 - 40 * (1 - press) : 506 - 40 * (1 - press); // opposing cusp tip y
  const sx = split * 26;
  const sr = split * 5;

  const tooth = (
    <g>
      <path d={smoothPath(outer)} fill="url(#dentin)" />
      <path d={open(enamel)} fill="none" stroke="url(#enamel)" strokeWidth={30} clipPath="url(#toothClip)" strokeLinejoin="round" />
      {weak ? <path d={smoothPath(fill, 0.6)} fill="url(#resin)" stroke="rgba(160,225,215,0.55)" strokeWidth={2} /> : null}
      {[CANAL_B, CANAL_L].map((c, i) => (
        <path key={i} d={open(c)} fill="none" stroke={C.gp} strokeWidth={13} strokeLinecap="round" opacity={0.92} />
      ))}
      {gpGlow > 0 ? (
        [CANAL_B, CANAL_L].map((c, i) => (
          <path key={i} d={open(c)} fill="none" stroke="#ffd08a" strokeWidth={22} strokeLinecap="round" opacity={0.45 * gpGlow * (0.75 + 0.25 * Math.sin(t * 6))} filter="url(#soft)" />
        ))
      ) : null}
      <path d={smoothPath(outer)} fill="none" stroke="rgba(255,248,235,0.55)" strokeWidth={2} />
    </g>
  );

  const crowned = (
    <g>
      <path d={smoothPath(OUTER)} fill="url(#dentin)" />
      <path d={poly(CORE)} fill="url(#core)" opacity={0.95} />
      {[CANAL_B, CANAL_L].map((c, i) => (
        <path key={i} d={open(c)} fill="none" stroke={C.gp} strokeWidth={13} strokeLinecap="round" opacity={0.92} />
      ))}
      {/* ceramic crown: outer crown contour minus the preparation */}
      <path
        d={open(ENAMEL.map(([x, y]) => [x, Math.min(y, FINISH)] as Pt)).replace(/^M/, "M") + " L" + [...PREP].reverse().map((p) => `${p[0]},${p[1]}`).join(" L") + " Z"}
        fill="url(#ceramic)"
        stroke="rgba(255,255,255,0.75)"
        strokeWidth={2}
        fillRule="evenodd"
      />
      <path d={smoothPath(OUTER)} fill="none" stroke="rgba(255,248,235,0.45)" strokeWidth={2} />
      {/* ferrule band */}
      {ferrule > 0 ? (
        <g opacity={ferrule}>
          {[[341, 350], [739, 730]].map(([xa, xb], i) => (
            <path key={i} d={`M${xa - (i ? -4 : 4)},${FINISH} L${xb - (i ? -4 : 4)},${FERRULE_TOP}`} stroke={C.teal} strokeWidth={9} strokeLinecap="round" opacity={0.9} />
          ))}
          <path d={`M300,${FERRULE_TOP} L282,${FERRULE_TOP} L282,${FINISH} L300,${FINISH}`} fill="none" stroke={C.teal} strokeWidth={2.5} />
        </g>
      ) : null}
    </g>
  );

  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="dentin" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ead1a6" />
          <stop offset="0.45" stopColor="#dfc092" />
          <stop offset="1" stopColor="#cdb084" />
        </linearGradient>
        <linearGradient id="enamel" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#fbf7ee" />
          <stop offset="1" stopColor="#ece2cf" />
        </linearGradient>
        <linearGradient id="resin" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#d6ebe7" />
          <stop offset="1" stopColor="#a9cfc9" />
        </linearGradient>
        <linearGradient id="core" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#c9dcdc" />
          <stop offset="1" stopColor="#9fbcbd" />
        </linearGradient>
        <linearGradient id="ceramic" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="0.5" stopColor="#f5f0e6" />
          <stop offset="1" stopColor="#e4dccd" />
        </linearGradient>
        <linearGradient id="enamelUp" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ece2cf" stopOpacity={0} />
          <stop offset="0.45" stopColor="#ece2cf" stopOpacity={0.85} />
          <stop offset="1" stopColor="#fbf7ee" />
        </linearGradient>
        <radialGradient id="hot">
          <stop offset="0" stopColor={C.hot} stopOpacity={0.95} />
          <stop offset="0.4" stopColor={C.amber} stopOpacity={0.55} />
          <stop offset="1" stopColor={C.amber} stopOpacity={0} />
        </radialGradient>
        <radialGradient id="calm">
          <stop offset="0" stopColor={C.teal} stopOpacity={0.55} />
          <stop offset="1" stopColor={C.teal} stopOpacity={0} />
        </radialGradient>
        <linearGradient id="bone" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3a4a63" stopOpacity={0.95} />
          <stop offset="1" stopColor="#1b2740" stopOpacity={0.9} />
        </linearGradient>
        <pattern id="trab" width="34" height="30" patternUnits="userSpaceOnUse">
          <circle cx="8" cy="9" r="5" fill="rgba(10,18,34,0.55)" />
          <circle cx="25" cy="22" r="6.5" fill="rgba(10,18,34,0.5)" />
          <circle cx="27" cy="5" r="3" fill="rgba(10,18,34,0.45)" />
        </pattern>
        <filter id="soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="8" />
        </filter>
        <radialGradient id="tissueFade" cx="540" cy="1010" r="470" gradientUnits="userSpaceOnUse" gradientTransform="translate(540 1010) scale(1 1.05) translate(-540 -1010)">
          <stop offset="0.6" stopColor="#fff" />
          <stop offset="1" stopColor="#000" />
        </radialGradient>
        <mask id="tissueMask">
          <rect x={0} y={0} width={1080} height={1920} fill="url(#tissueFade)" />
        </mask>
        <clipPath id="toothClip">
          <path d={smoothPath(outer)} />
        </clipPath>
        <clipPath id="revealClip">
          <rect x={0} y={0} width={1080} height={300 + 1200 * reveal} />
        </clipPath>
        <clipPath id="leftPart">
          <path d={leftClip} />
        </clipPath>
        <clipPath id="rightPart">
          <path d={rightClip} />
        </clipPath>
      </defs>

      <g clipPath="url(#revealClip)">
        {/* bone and gingiva (supporting tissues), faded at the edges */}
        <g mask="url(#tissueMask)">
          <path d={`M110,${BONE + 14} C240,${BONE - 2} 300,${BONE - 10} 352,${BONE - 4} L728,${BONE - 4} C780,${BONE - 10} 840,${BONE - 2} 970,${BONE + 14} L970,1480 L110,1480 Z`} fill="url(#bone)" />
          <path d={`M110,${BONE + 14} C240,${BONE - 2} 300,${BONE - 10} 352,${BONE - 4} L728,${BONE - 4} C780,${BONE - 10} 840,${BONE - 2} 970,${BONE + 14} L970,1480 L110,1480 Z`} fill="url(#trab)" />
          <path d={`M110,${CEJ + 40} C240,${CEJ + 8} 300,${CEJ - 6} 344,${CEJ - 4} L736,${CEJ - 4} C780,${CEJ - 6} 840,${CEJ + 8} 970,${CEJ + 40} L970,${BONE + 14} C840,${BONE - 2} 780,${BONE - 10} 728,${BONE - 4} L352,${BONE - 4} C300,${BONE - 10} 240,${BONE - 2} 110,${BONE + 14} Z`} fill="#9a6670" opacity={0.6} />
        </g>
        {/* periodontal ligament space */}
        <path d={smoothPath(OUTER)} fill="none" stroke="#0a1426" strokeWidth={12} />
        {weak ? (
          <>
            <g clipPath="url(#leftPart)">{tooth}</g>
            <g clipPath="url(#rightPart)" transform={`translate(${sx},${split * 6}) rotate(${sr} 700 1240)`}>
              {tooth}
            </g>
          </>
        ) : (
          crowned
        )}

        {/* stress map */}
        {stress > 0.001 ? (
          weak ? (
            <g opacity={stress} style={{ mixBlendMode: "screen" }}>
              <ellipse cx={428 - flex * 4} cy={700} rx={70} ry={90} fill="url(#hot)" opacity={0.4 + 0.6 * press} />
              <ellipse cx={652 + flex * 4} cy={700} rx={70} ry={90} fill="url(#hot)" opacity={0.4 + 0.6 * press} />
              <ellipse cx={540} cy={510} rx={120} ry={46} fill="url(#hot)" opacity={0.25 + 0.5 * press} />
            </g>
          ) : (
            <g opacity={stress} style={{ mixBlendMode: "screen" }}>
              <ellipse cx={540} cy={600} rx={280} ry={150} fill="url(#calm)" opacity={0.08 + 0.1 * press} />
              <ellipse cx={540} cy={1060} rx={260} ry={360} fill="url(#calm)" opacity={0.15 + 0.2 * press} />
            </g>
          )
        ) : null}

        {/* crack */}
        {crack > 0.001 ? (
          <g>
            <path d={open(crackPts)} fill="none" stroke={C.hot} strokeWidth={10} strokeLinecap="round" opacity={0.35} filter="url(#soft)" />
            <path d={open(crackPts)} fill="none" stroke="#1a0f0c" strokeWidth={4.5} strokeLinecap="round" transform={`translate(${sx * 0.5},0)`} />
            <path d={open(crackPts)} fill="none" stroke={C.hot} strokeWidth={2} strokeLinecap="round" />
          </g>
        ) : null}

        {/* force-distribution arrows (crowned) */}
        {spread > 0.001
          ? [-170, -85, 0, 85, 170].map((dx, i) => {
              const k = Math.min(1, Math.max(0, spread * 1.4 - i * 0.08));
              const y0 = 560;
              const y1 = 560 + 520 * k;
              const x0 = CX + dx * 0.9;
              const x1 = CX + dx * 0.55;
              return (
                <g key={i} opacity={k * 0.9}>
                  <line x1={x0} y1={y0} x2={x0 + (x1 - x0) * k} y2={y1} stroke={C.teal} strokeWidth={3} strokeDasharray="10 9" strokeDashoffset={-t * 40} />
                  <path d={`M${x0 + (x1 - x0) * k - 9},${y1 - 14} L${x0 + (x1 - x0) * k},${y1 + 2} L${x0 + (x1 - x0) * k + 9},${y1 - 14}`} fill="none" stroke={C.teal} strokeWidth={3} />
                </g>
              );
            })
          : null}
      </g>

      {/* opposing cusp (upper molar) */}
      <g opacity={Math.min(1, reveal * 1.5)}>
        <path d={`M408,${opp - 130} C430,${opp - 70} 500,${opp - 10} 540,${opp} C580,${opp - 10} 650,${opp - 70} 672,${opp - 130} Z`} fill="url(#enamelUp)" />
        <path d={`M408,${opp - 130} C430,${opp - 70} 500,${opp - 10} 540,${opp} C580,${opp - 10} 650,${opp - 70} 672,${opp - 130}`} fill="none" stroke="rgba(255,255,255,0.6)" strokeWidth={2} />
      </g>
      {/* wedging arrows */}
      {weak && press > 0.02 && split < 0.5 ? (
        <g opacity={press * (1 - split * 2) * Math.min(1, stress * 2)}>
          {[-1, 1].map((s) => (
            <g key={s}>
              <line x1={CX + s * 270} y1={540} x2={CX + s * (300 + 28 * press)} y2={540} stroke={C.amber} strokeWidth={4} />
              <path d={`M${CX + s * (300 + 28 * press) - s * 14},528 L${CX + s * (314 + 28 * press)},540 L${CX + s * (300 + 28 * press) - s * 14},552`} fill={C.amber} />
            </g>
          ))}
        </g>
      ) : null}
    </svg>
  );
};

/** Anchor points (for labels) in the 1080×1920 frame. */
export const SECTION_ANCHORS = {
  cuspL: [700, 470] as Pt,
  cuspB: [370, 470] as Pt,
  cuspBaseL: [652, 690] as Pt,
  fill: [540, 600] as Pt,
  crackRoot: [700, 1120] as Pt,
  canal: [588, 1000] as Pt,
  bone: [840, 1120] as Pt,
  ferrule: [282, FINISH - MM] as Pt,
  crown: [560, 520] as Pt,
};
