/**
 * Molar cross-section geometry (mesio-distal section of a lower molar),
 * in a 1000 × 1500 SVG space. Every shape is a point list rendered as a smooth
 * closed Catmull-Rom curve, so shapes with the same point count can morph.
 */
export type Pt = [number, number];

export const VIEW_W = 1000;
export const VIEW_H = 1500;

/** Outer surface: enamel on the crown, cementum on the two roots. */
export const OUTER: Pt[] = [
  [332, 1402], [302, 1250], [272, 1000], [247, 800], [240, 662], [214, 560], [204, 440],
  [220, 322], [260, 226], [318, 180], [384, 192], [440, 228], [500, 246], [560, 228],
  [616, 192], [682, 180], [740, 226], [780, 322], [796, 440], [786, 560], [760, 662],
  [753, 800], [728, 1000], [698, 1250], [668, 1402], [640, 1416], [614, 1290], [582, 1080],
  [542, 932], [500, 892], [458, 932], [418, 1080], [386, 1290], [360, 1416],
];

/** Dentin body: crown bounded by the dentino-enamel junction (DEJ), roots as OUTER. */
export const DENTIN: Pt[] = [
  [332, 1402], [302, 1250], [272, 1000], [247, 800], [240, 662], [250, 560], [256, 452],
  [276, 344], [320, 274], [384, 268], [440, 298], [500, 316], [560, 298], [616, 268],
  [680, 274], [724, 344], [744, 452], [750, 560], [760, 662], [753, 800], [728, 1000],
  [698, 1250], [668, 1402], [640, 1416], [614, 1290], [582, 1080], [542, 932], [500, 892],
  [458, 932], [418, 1080], [386, 1290], [360, 1416],
];

/** Pulp chamber with mesial/distal pulp horns and two root canals. */
export const PULP: Pt[] = [
  [343, 1392], [341, 1200], [346, 1000], [360, 850], [378, 740], [384, 640], [388, 540],
  [398, 470], [414, 446], [432, 462], [462, 505], [500, 522], [538, 505], [568, 462],
  [586, 446], [602, 470], [612, 540], [616, 640], [622, 740], [640, 850], [654, 1000],
  [659, 1200], [657, 1392], [643, 1392], [641, 1200], [636, 1000], [620, 860], [596, 770],
  [560, 735], [500, 728], [440, 735], [404, 770], [380, 860], [364, 1000], [359, 1200], [357, 1392],
];

/** Point on the pulp roof directly under the lesion: the exposure site. */
export const PULP_ROOF: Pt = [500, 522];

/** Whole carious lesion (infected + affected dentin), opening in the central fissure. */
export const LESION: Pt[] = [
  [470, 236], [530, 236], [548, 288], [610, 318], [640, 336], [628, 372], [592, 412],
  [556, 456], [522, 488], [500, 494], [478, 488], [444, 456], [408, 412], [372, 372],
  [360, 336], [390, 318], [452, 288],
];

/** Infected (outer, soft, bacteria-laden) dentin; LESION minus this is affected dentin. */
export const INFECTED: Pt[] = [
  [472, 236], [528, 236], [545, 290], [598, 320], [618, 338], [602, 368], [566, 404],
  [532, 440], [500, 452], [468, 440], [434, 404], [398, 368], [382, 338], [402, 320], [455, 290],
];

/* ---- Cavity (removed tissue) keyframes: all 15 points, same order ---- */

/** Closed fissure: nothing removed yet. */
export const CAV_NONE: Pt[] = [
  [492, 240], [508, 240], [509, 246], [510, 252], [510, 256], [508, 260], [505, 263],
  [502, 265], [500, 266], [498, 265], [495, 263], [492, 260], [490, 256], [490, 252], [491, 246],
];

/** Access opening through enamel only. */
export const CAV_ACCESS: Pt[] = [
  [452, 232], [548, 232], [552, 262], [560, 290], [566, 312], [556, 330], [540, 342],
  [520, 350], [500, 352], [480, 350], [460, 342], [444, 330], [434, 312], [440, 290], [448, 262],
];

/**
 * Selective removal: periphery cleaned to hard dentin beyond the lesion margins,
 * pulpal floor stops on the thin layer of affected dentin (≈ LESION bottom − 42 px).
 */
export const CAV_SELECTIVE: Pt[] = [
  [446, 230], [554, 230], [574, 288], [634, 320], [650, 340], [614, 372], [568, 404],
  [532, 438], [500, 450], [468, 438], [432, 404], [386, 372], [350, 340], [366, 320], [426, 288],
];

/** Periphery cleaned to hard dentin, centre still being excavated. */
export const CAV_PERIPH: Pt[] = [
  [446, 230], [554, 230], [574, 288], [634, 320], [650, 340], [604, 360], [560, 376],
  [530, 386], [500, 390], [470, 386], [440, 376], [396, 360], [350, 340], [366, 320], [426, 288],
];

/** Non-selective (complete) removal: floor driven through the pulp roof. */
export const CAV_COMPLETE: Pt[] = [
  [446, 230], [554, 230], [574, 288], [634, 320], [650, 340], [622, 380], [584, 430],
  [550, 492], [500, 548], [450, 492], [416, 430], [378, 380], [350, 340], [366, 320], [426, 288],
];

/** Tertiary (reactionary) dentin laid down on the pulp roof under the sealed lesion. */
export const TERTIARY: Pt[] = [
  [452, 496], [478, 512], [500, 519], [522, 512], [548, 496], [544, 510], [522, 530],
  [500, 537], [478, 530], [456, 510],
];

/** Alveolar bone (behind the roots), and gingiva at the cervical third. */
export const BONE: Pt[] = [
  [10, 772], [140, 756], [236, 760], [764, 760], [860, 756], [990, 772], [990, 1500], [10, 1500],
];
export const GUM_L: Pt[] = [
  [20, 700], [150, 640], [222, 610], [246, 640], [243, 720], [236, 790], [170, 780], [20, 800],
];
export const GUM_R: Pt[] = [
  [980, 700], [850, 640], [778, 610], [754, 640], [757, 720], [764, 790], [830, 780], [980, 800],
];

/* ---------------------------- helpers ---------------------------- */

export const lerpPts = (a: Pt[], b: Pt[], t: number): Pt[] =>
  a.map((p, i) => [p[0] + (b[i][0] - p[0]) * t, p[1] + (b[i][1] - p[1]) * t]);

/** Smooth closed path through the points (Catmull-Rom → cubic Bézier). */
export const smoothPath = (pts: Pt[], tension = 1): string => {
  const n = pts.length;
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n];
    const p1 = pts[i];
    const p2 = pts[(i + 1) % n];
    const p3 = pts[(i + 2) % n];
    const k = tension / 6;
    const c1x = p1[0] + (p2[0] - p0[0]) * k;
    const c1y = p1[1] + (p2[1] - p0[1]) * k;
    const c2x = p2[0] - (p3[0] - p1[0]) * k;
    const c2y = p2[1] - (p3[1] - p1[1]) * k;
    d += `C${c1x.toFixed(1)},${c1y.toFixed(1)} ${c2x.toFixed(1)},${c2y.toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d + "Z";
};

export const pointInPoly = ([x, y]: Pt, poly: Pt[]): boolean => {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
};

/** Lowest (largest y) point of a shape near the centre line: the cavity floor. */
export const floorPoint = (pts: Pt[]): Pt => pts.reduce((m, p) => (p[1] > m[1] ? p : m), pts[0]);
