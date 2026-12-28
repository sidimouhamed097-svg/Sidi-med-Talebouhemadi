/**
 * Ep06 master 3D timeline «الألم المُحال»: the Blender scene state at every instant of the narration.
 * One source of truth for scripts/ep06/make-shots.ts → shots.json → Blender/Cycles plates
 * (scripts/ep06/render.py) and for DentalEp06.tsx, which projects the same cameras to pin its HUD.
 *
 * Story: the patient feels the treated 36 (lower-left first molar, root-canal filled), but the
 * source is the inflamed pulp of 26 (upper-left first molar). Afferents of V2 (maxillary) and V3
 * (mandibular) converge on the same second-order neurons of the trigeminal nucleus, so the brain can
 * misattribute the pain. The pain never "travels" from one tooth to another: the source glows in its
 * pulp (3D), the perceived site is drawn only as a hollow ring (HUD).
 *
 * Shot plan (visual diversity): porcelain face → dive through skin and skull → section of the treated
 * 36 in its bone → pull back → section reveal of the inflamed 26 → glass skull with the trigeminal
 * pathways → intraoral map → convergence in the brainstem → face, "the patient points here" →
 * illustrative radiograph → clinical examination (mirror, cold test, percussion) → finale.
 */
import { blendCam, Cam, lerp, lerp3, orbit, ss } from "../../studio/cinema3d";
import { A, V } from "./anchors06";
import { B, OUTRO_START } from "./transcript";

export type { Cam };
export { ss };

type Instr = { tip: V; dir: V; frost?: number } | null;
export type State = {
  cam: Cam;
  light: number; // studio-rig scale (large subjects: face, skull)
  open: number; // jaw opening (units, lower arch drops)
  head: number; // porcelain head opacity
  headGlass: number; // see-through head (0…1 opacity)
  skull: number;
  skullGlass: number; // 1: see-through skull
  gum: number;
  bone: number;
  secU: number; // section of the upper arch (26)
  secL: number; // section of the lower arch (36)
  ghost26: number;
  ghost36: number;
  gp: number;
  pulpGlow: number;
  gold26: number;
  nerves: number;
  gang: number;
  brain: number;
  sig_v2: [number, number];
  sig_v3: [number, number];
  sig_root: [number, number];
  xray: number;
  side: "left" | "all";
  mirror: Instr;
  pliers: Instr;
  mmirror: Instr;
};

/** scene boundaries (s) */
export const SC = {
  dive: 1.05, // «تخيّل»: through the skin
  treated: 2.95, // the treated 36 in section
  why: 4.85, // «ليش»
  source: 8.52, // «مصدر الألم»: the 26 opens
  nerves: 9.6, // «الجهاز العصبي»
  teeth: 12.65, // «وممكن يكون الالتهاب»
  title: 17.45, // «وهي الظاهرة»
  points: 20.1, // «لهيك قبل ما نبدأ»
  xray: 23.55, // «ولا على الصورة»
  exam: 25.5, // «نفحص الأسنان»
  final: 31.35, // «لأن أهم خطوة»
  end: OUTRO_START + 0.5,
};
/** hard cuts (light-wipe dips); the dive, the pull-back and the push-ins are continuous camera moves */
export const CUTS = [SC.treated, SC.source, SC.nerves, SC.teeth, SC.title, SC.points, SC.xray, SC.exam, SC.final];

const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const pulse = (t: number, hz = 1.1) => 0.62 + 0.38 * Math.sin(2 * Math.PI * hz * t);
const MID: V = [0.05, -0.05, -0.05];
const NERVE_C: V = [-1.4, 1.6, -2.0];
const CONV: V = lerp3(A.gang, A.brain, 0.35) as V;

const base = (cam: Cam): State => ({
  cam,
  light: 1,
  open: 0,
  head: 0,
  headGlass: 0,
  skull: 0,
  skullGlass: 0,
  gum: 1,
  bone: 0,
  secU: 0,
  secL: 0,
  ghost26: 0,
  ghost36: 0,
  gp: 0,
  pulpGlow: 0,
  gold26: 0,
  nerves: 0,
  gang: 0,
  brain: 0,
  sig_v2: [-1, 0],
  sig_v3: [-1, 0],
  sig_root: [-1, 0],
  xray: 0,
  side: "left",
  mirror: null,
  pliers: null,
  mmirror: null,
});

/** the lower arch drops by `open`: move a lower-arch anchor with it */
export const low = (p: V, open: number): V => [p[0], p[1] - open, p[2]];

export const stateAt = (t: number): State | null => {
  if (t >= SC.end) return null;

  // 0 · hook (frame 0 in motion): a real skull, the left molars in their gingiva; the 26 is translucent
  // with its inflamed pulp glowing while the HUD ring marks the 36 where the pain is felt — the surprise
  // in one image. A continuous push-in leaves the skull behind and lands on the treated 36.
  if (t < SC.treated) {
    const k = ss(0, SC.treated, t);
    const kc = Math.pow(k, 1.35);
    const tg = lerp3([0.0, 0.9, -0.9], add(A.c36, [0.05, 0.3, 0.02]), kc);
    const cam = orbit(tg, lerp(34, 12, k), lerp(9, 6, k), lerp(23, 4.6, kc), lerp(30, 34, k), lerp(7, 2.2, k), lerp3(A.c26, tg, kc));
    const st = base(cam);
    st.light = lerp(1.7, 1.0, ss(0.8, SC.treated - 0.3, t));
    st.skull = 1 - ss(1.6, 2.4, t);
    st.gum = ss(1.7, 2.5, t); // the real skull's bone first, then the gingiva as we arrive
    st.side = "all";
    st.ghost26 = 1 - ss(SC.treated - 0.45, SC.treated - 0.1, t);
    st.pulpGlow = st.ghost26 * (0.75 + 0.25 * pulse(t, 0.9));
    return st;
  }

  // 1 · the treated 36 in section (gutta-percha in the canals, core in the chamber, inside its bone)
  if (t < SC.why) {
    const k = ss(SC.treated, SC.why, t);
    const cam = orbit(add(A.c36, [0.02, 0.12, 0.0]), -6 + 12 * k, 3, 4.3 - 0.5 * k, 34, 3.0);
    const st = base(cam);
    st.secL = 1;
    return st;
  }

  // 2 · «ليش؟» pull back to both first molars; «بتحس… مو بالضرورة» tilt up from 36 to 26
  if (t < SC.source) {
    const back = ss(SC.why, SC.why + 1.3, t);
    const up = ss(B.notNec - 0.4, SC.source, t);
    const tg = lerp3(lerp3(add(A.c36, [0.02, 0.12, 0]), MID, back), add(A.c26, [0, -0.1, 0]), up);
    const cam = orbit(tg, 6 - 4 * back, 3 + 2 * up, lerp(lerp(3.8, 7.2, back), 4.2, up), 34, 3.2);
    const st = base(cam);
    st.secL = 1;
    return st;
  }

  // 3 · «مصدر الألم»: the 26 opens in section — the inflamed pulp, the real source
  if (t < SC.nerves) {
    const k = ss(SC.source, SC.nerves, t);
    const cam = orbit(add(A.pulp26, [0, -0.15, 0]), 4 - 8 * k, -2, 3.4 - 0.5 * k, 32, 2.4);
    const st = base(cam);
    st.secU = 1;
    st.secL = 1;
    st.pulpGlow = 0.5 + 0.5 * pulse(t, 0.9);
    return st;
  }

  // 4 · the nervous system: see-through skull; V2 (from 26) and V3 (from 36) run to one ganglion
  if (t < SC.teeth) {
    const k = ss(SC.nerves, SC.teeth, t);
    const cam = orbit(NERVE_C, 64 - 14 * k, 9 + 3 * k, 24 - 2 * k, 34, 10, NERVE_C);
    const st = base(cam);
    st.light = 1.6;
    st.gum = 0;
    st.ghost26 = 1;
    st.pulpGlow = 0.8 * pulse(t, 0.9);
    st.nerves = ss(SC.nerves, SC.nerves + 0.5, t);
    const a2 = ss(B.nervous + 0.2, B.cant + 0.2, t);
    st.sig_v2 = [lerp(A.u26 - 0.04, 1.02, a2), a2 > 0 && a2 < 1 ? 1 : 0];
    const ar = ss(B.cant + 0.15, B.cant + 0.75, t);
    st.sig_root = [lerp(-0.05, 1.05, ar), ar > 0 && ar < 1 ? 1 : 0];
    st.gang = ss(B.cant - 0.15, B.cant + 0.2, t) * (1 - 0.5 * ss(B.cant + 0.4, B.cant + 0.9, t));
    st.brain = ss(B.cant + 0.6, B.cant + 0.9, t);
    return st;
  }

  // 5 · inflammation in one tooth (26, glowing pulp) → felt in another (27) → even the opposite jaw (36)
  if (t < SC.title) {
    const k = ss(SC.teeth, SC.title, t);
    const cam = orbit([0.15, 0.0, -0.1], 42 - 22 * k, 3 + 3 * k, 7.6 - 0.6 * k, 36, 3.6, A.c26);
    const st = base(cam);
    st.ghost26 = 1;
    st.pulpGlow = 0.35 + ss(B.inflam - 0.2, B.inflam + 0.4, t) * 0.65 * pulse(t, 0.9);
    return st;
  }

  // 6 · «الألم المُحال»: inside the brainstem — V2 and V3 fibres converge on the same neurons;
  // the signal from 26 arrives by V2, one shared pathway ascends, and the brain names the 36
  if (t < SC.points) {
    const k = ss(SC.title, SC.points, t);
    const cam = orbit(CONV, 30 + 22 * k, 12 - 4 * k, 9.5 + 4.5 * ss(B.referred + 0.4, SC.points, t), 36, 6, CONV);
    const st = base(cam);
    st.light = 1.6;
    st.gum = 0;
    st.ghost26 = 1;
    st.pulpGlow = 0.7 * pulse(t, 0.9);
    st.nerves = 1;
    const up = ss(SC.title + 0.05, B.referred - 0.1, t);
    st.sig_v2 = [lerp(0.55, 1.02, up), up > 0 && up < 1 ? 1 : 0];
    const asc = ss(B.referred, B.referred + 0.8, t);
    st.sig_root = [lerp(-0.05, 1.05, asc), asc > 0 && asc < 1 ? 1 : 0];
    st.gang = ss(B.referred - 0.3, B.referred, t);
    st.brain = ss(B.referred + 0.6, B.referred + 0.9, t);
    // the V3 fibres light where they converge (shared neurons), not as a signal travelling to 36
    st.sig_v3 = [0.98, 0.35 * ss(B.referred - 0.2, B.referred + 0.2, t)];
    return st;
  }

  // 7 · «المكان اللي يشير عليه المريض»: the whole face side (skull + gingiva) — where the patient points
  if (t < SC.xray) {
    const k = ss(SC.points, SC.xray, t);
    const tg = lerp3([0.2, 0.6, -0.4], add(A.c36, [0, 0.2, 0]), 0.35 * k);
    const cam = orbit(tg, 50 - 12 * k, 7, 24 - 3 * k, 32, 7, A.c36);
    const st = base(cam);
    st.light = 1.7;
    st.skull = 1;
    st.gum = 0;
    st.side = "all";
    return st;
  }

  // 8 · nor on the radiograph alone (illustrative periapical radiograph: 26 looks normal)
  if (t < SC.exam) {
    const k = ss(SC.xray, SC.exam, t);
    const cam = orbit(MID, 2 - 3 * k, 1, 9.2 - 0.4 * k, 24, 11);
    const st = base(cam);
    st.xray = 1;
    st.gum = 0;
    return st;
  }

  // 9 · examination: mouth mirror along the quadrant, cold test (pellet + refrigerant vapour) and
  // percussion (mirror handle) on 26; results read with the nature of the pain
  if (t < SC.final) {
    const open = 0.5;
    const k = ss(SC.exam, SC.final, t);
    const scan = ss(SC.exam, B.tests - 0.15, t);
    const tg = lerp3(add(A.c27, [0.0, 0.0, -0.2]), add(A.c25, [0.0, 0.0, 0.25]), scan);
    const tg2 = add(A.c26, [0.15, -0.45, 0.05]);
    const tc = ss(B.tests - 0.5, B.tests + 0.2, t);
    const cam = blendCam(orbit(tg, 34 - 10 * scan, -3, 5.6, 32, 2.6), orbit(tg2, 22 - 10 * k, -5, 5.0, 30, 2.4, A.c26), tc);
    const st = base(cam);
    st.open = open;
    // mouth mirror glides along the buccal side (27 → 25), facing the teeth
    const min_ = ss(SC.exam - 0.1, SC.exam + 0.4, t);
    const mout = ss(B.tests - 0.5, B.tests - 0.15, t);
    if (min_ > 0 && mout < 1) {
      const along = lerp3(A.c27, A.c25, scan);
      const tip = add(along, [1.15 + 1.5 * (1 - min_) + 1.5 * mout, -0.62, -0.55]);
      // face normal halfway between the camera and the teeth: the mirror shows the buccal surfaces
      const nrm = (v: number[]) => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; };
      const a1 = nrm([cam.pos[0] - tip[0], cam.pos[1] - tip[1], cam.pos[2] - tip[2]]);
      const a2 = nrm([along[0] - tip[0], along[1] - tip[1], along[2] - tip[2]]);
      st.mmirror = { tip, dir: nrm([a1[0] + a2[0], a1[1] + a2[1], a1[2] + a2[2]]) as V };
    }
    // cold test: the pellet reaches the buccal cervical third of 26 and rests; vapour from the refrigerant
    const cin = ss(B.tests - 0.2, B.tests + 0.45, t);
    const cout = ss(B.percussion - 0.35, B.percussion - 0.05, t);
    if (cin > 0 && cout < 1) {
      const tip: V = add(A.c26, [0.62 + 1.6 * (1 - cin) + 1.6 * cout, 0.1, 0.12]);
      st.pliers = { tip, dir: [1, 0.25, 0.55], frost: ss(B.tests - 0.1, B.tests + 0.4, t) * (1 - 0.6 * ss(B.pulp, B.percussion, t)) };
    }
    // percussion: three taps of the handle on the occlusal surface of 26
    const pin = ss(B.percussion - 0.2, B.percussion + 0.15, t);
    const pout = ss(B.link + 0.05, B.link + 0.45, t);
    if (pin > 0 && pout < 1) {
      const ph = Math.max(0, t - B.percussion - 0.15);
      const tap = ph < 1.0 ? Math.abs(Math.sin(Math.PI * ph * 3)) : 1;
      const lift = 0.12 * tap + 1.8 * (1 - pin) + 1.8 * pout;
      st.mirror = { tip: add(A.c26, [0.1, -0.88 - lift, 0.04]), dir: [0.45, -1, 0.35] };
    }
    // after the tests the 26 turns to glass: its pulp responds (lingering pain to cold, tender to percussion)
    st.ghost26 = t > B.link ? 1 : 0;
    st.pulpGlow = st.ghost26 ? 0.6 + 0.4 * pulse(t, 0.9) : 0;
    return st;
  }

  // 10 · finale: «أيّ سن فعلاً بحاجة للعلاج» — the 26 in gold, in its gingiva
  {
    const k = ss(SC.final, SC.end, t);
    const push = ss(B.most - 0.2, B.which + 0.4, t);
    const cam = blendCam(orbit(MID, 40 - 26 * k, 8, 7.6, 36, 3.6, A.c26), orbit(add(A.c26, [0.05, -0.1, 0]), 10, 2, 4.2, 30, 2.0, A.c26), push);
    const st = base(cam);
    st.gold26 = ss(B.key - 0.1, B.key + 0.6, t) * (0.6 + 0.4 * ss(B.which - 0.1, B.which + 0.3, t));
    return st;
  }
};

/** scene-cut dips (light wipe between plates) */
export const dipAt = (t: number) => Math.max(...CUTS.map((c) => Math.max(0, 1 - Math.abs(t - c) / 0.16)));
