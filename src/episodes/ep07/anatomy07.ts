/**
 * Ep07 anatomy, in the ep01 molar-section space (1000 × 1500, mesial on the left).
 * The tooth (OUTER, DENTIN, PULP, BONE, GUM_*) comes from the shared library; this file adds the MO (Class II)
 * composite and the secondary-caries keyframes at its gingival margin. All keyframes of one shape have the
 * same point count, so they morph with lerpPts.
 *
 * Scale: the crown is ≈ 600 px for ≈ 11 mm, so 1 px ≈ 18 µm. The marginal gap is drawn enlarged and labelled so.
 */
import type { Pt } from "../../studio";

/** Composite: occlusal part + mesial proximal box. It is drawn clipped by OUTER, so its outer side may overshoot. */
export const RESTO: Pt[] = [
  [150, 562], [150, 140], [497, 140], [497, 262], [492, 350], [460, 366], [400, 372], [345, 376],
  [326, 392], [318, 450], [316, 510], [316, 558], [290, 561], [250, 562],
];

/** The gingival margin where the gap opens: outer surface point and the inner end of the floor. */
export const MARGIN: Pt = [212, 561];
export const FLOOR_END: Pt = [318, 560];

/** Marginal gap between the composite's gingival floor and the tooth: closed → open (wedge, widest at the surface). */
export const GAP_CLOSED: Pt[] = [[192, 560], [240, 560], [285, 560], [320, 560], [285, 561], [240, 561], [192, 561]];
export const GAP_OPEN: Pt[] = [[192, 553], [240, 556], [285, 558.5], [320, 560], [285, 563], [240, 567], [192, 575]];

/** Secondary caries keyframes (14 points): none → early outer + wall lesion → spread in dentin. */
const ring = (c: Pt, r: number, n = 14): Pt[] =>
  Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2;
    return [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)] as Pt;
  });
export const LES_0: Pt[] = ring([214, 564], 2);
export const LES_1: Pt[] = [
  [188, 560], [250, 561], [318, 561], [321, 554], [324, 548], [328, 556], [328, 566],
  [318, 574], [296, 580], [268, 590], [246, 604], [228, 614], [206, 610], [188, 590],
];
export const LES_2: Pt[] = [
  [185, 558], [250, 560], [318, 558], [324, 500], [330, 452], [344, 470], [352, 540],
  [356, 600], [340, 640], [300, 660], [258, 650], [228, 630], [204, 612], [185, 588],
];

/** Where the pins point. */
export const LES_CENTER: Pt = [290, 590];
export const PULP_POINT: Pt = [430, 640];

/** Bacteria homes: in the gap and as a biofilm on the surface at the margin (rods r, cocci c). */
export type Bug = { home: Pt; from: Pt; kind: "r" | "c"; rot: number; delay: number };
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
export const BUGS: Bug[] = Array.from({ length: 18 }, (_, i) => {
  const inGap = i < 7;
  const home: Pt = inGap
    ? [200 + rnd(i) * 70, 560 + (rnd(i + 40) - 0.5) * (9 - (rnd(i) * 70) / 10)]
    : [168 + rnd(i) * 40, 536 + rnd(i + 70) * 52];
  return {
    home,
    from: [70 + rnd(i + 9) * 60, 470 + rnd(i + 21) * 190],
    kind: rnd(i + 5) > 0.45 ? "r" : "c",
    rot: rnd(i + 3) * 180,
    delay: rnd(i + 17) * 1.0,
  };
});
