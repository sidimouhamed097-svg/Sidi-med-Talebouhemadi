// Ep02 anatomy: a lower first molar (buccal view, mesial on the left) seated in a cut block of
// mandible. World units ≈ px at zoom 1. Proportions follow textbook sections: crown ≈ 1/3 of the
// tooth, two roots (mesial slightly curved), pulp chamber with two horns under the cusps, canals
// tapering to apical foramina, inferior alveolar canal beneath the apices.
import type { Pt } from "../../studio";

export const CROWN_OUTER: Pt[] = [
  [380, 690], [366, 600], [372, 520], [400, 472], [450, 442], [500, 466], [540, 480], [585, 463], [630, 440], [680, 468],
  [705, 520], [712, 600], [698, 690],
];
export const TOOTH: Pt[] = [
  ...CROWN_OUTER,
  [700, 800], [694, 920], [682, 1040], [668, 1130], [650, 1166], [628, 1150], [610, 1060], [598, 940], [588, 840],
  [565, 797], [545, 790], [525, 797], [505, 840], [492, 950], [478, 1070], [468, 1160], [446, 1186], [422, 1168],
  [400, 1060], [388, 930], [382, 800],
];
/** Dentino-enamel junction (crown part only, CEJ to CEJ). */
export const DEJ: Pt[] = [
  [388, 688], [386, 600], [394, 532], [420, 504], [455, 486], [500, 502], [540, 514], [582, 500], [628, 482], [664, 502],
  [690, 532], [694, 600], [692, 688],
];
export const ENAMEL: Pt[] = [...CROWN_OUTER, ...[...DEJ].reverse()];

// Canal centrelines (chamber floor → apex) and half-widths (top → apex).
export const CANAL_M: Pt[] = [[468, 712], [451, 820], [442, 950], [440, 1070], [446, 1180]];
export const CANAL_D: Pt[] = [[614, 712], [639, 830], [645, 950], [645, 1060], [648, 1160]];
export const APEX_M: Pt = [446, 1188];
export const APEX_D: Pt = [649, 1168];

const offsetLine = (c: Pt[], w0: number, w1: number, side: number): Pt[] =>
  c.map((p, i) => {
    const a = c[Math.min(i + 1, c.length - 1)];
    const b = c[Math.max(i - 1, 0)];
    const ang = Math.atan2(a[1] - b[1], a[0] - b[0]) + Math.PI / 2;
    const w = w0 + ((w1 - w0) * i) / (c.length - 1);
    return [p[0] + Math.cos(ang) * w * side, p[1] + Math.sin(ang) * w * side];
  });

const mL = offsetLine(CANAL_M, 13, 4, 1); // mesial canal, left wall (cos/sin side +1 → x-)
const mR = offsetLine(CANAL_M, 13, 4, -1);
const dL = offsetLine(CANAL_D, 13, 4, 1);
const dR = offsetLine(CANAL_D, 13, 4, -1);
const [mLeft, mRight] = mL[0][0] < mR[0][0] ? [mL, mR] : [mR, mL];
const [dLeft, dRight] = dL[0][0] < dR[0][0] ? [dL, dR] : [dR, dL];

/** Pulp space: chamber with two horns + both canals, as one closed outline. */
export const PULP: Pt[] = [
  mLeft[0], [460, 650], [462, 596], [472, 566], [486, 588], [512, 600], [540, 606], [568, 600], [596, 588], [610, 564],
  [620, 596], [624, 650], dRight[0],
  ...dRight.slice(1), [648, 1170], ...[...dLeft].reverse().slice(0, -1), dLeft[0],
  [596, 706], [540, 712], [486, 706],
  mRight[0], ...mRight.slice(1), [446, 1190], ...[...mLeft].reverse().slice(0, -1),
];

// Neurovascular bundle inside the pulp: nerve (yellow), artery (red), vein (blue).
export const NERVE_M: Pt[] = [[446, 1300], [446, 1188], [440, 1070], [442, 950], [451, 820], [470, 700], [478, 640], [472, 580]];
export const NERVE_D: Pt[] = [[650, 1300], [649, 1168], [645, 1060], [645, 950], [639, 830], [612, 700], [604, 640], [610, 578]];
export const PLEXUS: Pt[][] = [
  [[478, 650], [508, 626], [540, 634], [572, 624], [604, 646]],
  [[492, 690], [520, 666], [560, 672], [590, 690]],
];
export const shift = (pts: Pt[], dx: number, dy = 0): Pt[] => pts.map(([x, y]) => [x + dx, y + dy]);

// The block of mandible.
export const BLOCK = { l: 110, r: 970, top: 700, bottom: 1450, dx: 70, dy: -120 };
/** Inferior alveolar canal (nerve + vessels) running under the apices. */
export const IAN: Pt[] = [[110, 1330], [300, 1318], [450, 1300], [650, 1296], [820, 1306], [970, 1322]];
/** Gingiva hugging the neck of the tooth (front section). */
export const GUM: Pt[] = [
  [110, 700], [250, 690], [340, 676], [372, 660], [380, 700], [386, 740], [380, 760], [110, 770],
];
export const GUM_R: Pt[] = [
  [970, 700], [830, 690], [740, 676], [708, 660], [698, 700], [694, 740], [700, 760], [970, 770],
];

// Caries keyframes: occlusal fossa → through enamel → deep dentin → reaching the mesial pulp horn.
export const CARIES: Pt[][] = [
  [[520, 482], [540, 478], [560, 482], [556, 498], [540, 504], [524, 498]],
  [[506, 480], [540, 474], [576, 480], [580, 520], [560, 548], [520, 548], [500, 520]],
  [[498, 478], [540, 472], [584, 478], [588, 520], [566, 568], [520, 592], [482, 586], [470, 548], [486, 510]],
  [[494, 476], [540, 470], [588, 476], [592, 522], [570, 570], [520, 600], [474, 600], [458, 566], [470, 530]],
];

/** Lower second premolar (single root) for the radiograph neighbours, centred on x = 540. */
export const PREMOLAR: Pt[] = [
  [470, 690], [458, 600], [466, 520], [500, 470], [540, 452], [580, 470], [614, 520], [622, 600], [610, 690],
  [600, 820], [584, 960], [566, 1080], [546, 1150], [528, 1148], [512, 1080], [494, 960], [480, 820],
];
export const PREMOLAR_PULP: Pt[] = [
  [522, 700], [516, 600], [530, 548], [540, 540], [550, 548], [564, 600], [558, 700], [552, 860], [544, 1000], [540, 1140],
  [536, 1000], [528, 860],
];
