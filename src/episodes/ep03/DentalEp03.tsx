import React from "react";
import { AbsoluteFill, Audio, Easing, Sequence, staticFile, useCurrentFrame } from "remotion";
import { arabic, arabicDisplay, DtSidiOutro, kf, ramp, sans, Subtitles, window01 } from "../../studio";
import { C } from "./palette";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";
import { Cam3, CeramicMat, Geo, GhostMat, lerpCam, project3, Stage3D, TissueMat } from "./Stage3D";
import { CUT_Z, G } from "./tooth3d";
import { Section2D, SECTION_ANCHORS as SA } from "./Section2D";
import { Brand03, Callout, Chapter, Heading, LangCtx, Pill, SubtitlesLine } from "./Hud03";
import { Lang, STR, TR_LINES } from "./strings";

type Str = (typeof STR)[Lang];

/**
 * Ep03 «ليش التلبيسة بعد علاج العصب؟» — premium scientific documentary.
 * A single procedural 3D lower molar (specimen on a dark navy set) + clinical 2D sections for the
 * biomechanics. Every visual change is anchored to a spoken word (see transcript.ts → B).
 * Sources: AAE Colleagues for Excellence 2004 (cuspal coverage, ferrule ≥ 2 mm); Reeh, Messer &
 * Douglas 1989 (relative stiffness loss: access 5 %, occlusal 20 %, MOD 63 %, in vitro);
 * Aquilino & Caplan 2002; Juloski et al. 2012.
 */

const FPS = 30;
export const EP03_FRAMES = Math.round(41.0 * FPS); // voice is 40.6 s: never trimmed
const out = Easing.bezier(0.22, 1, 0.36, 1);

/* ---------------------------------------------------------------- cameras (model units) */
const CAM_A: Cam3 = { pos: [0, 2.6, 14.6], look: [0, -0.42, 0], fov: 20 };
const CAM_B: Cam3 = { pos: [0, 1.6, 13.4], look: [0, -0.4, 0], fov: 20 };
const CAM_SECT: Cam3 = { pos: [0, 0.2, 13.0], look: [0, -0.38, 0], fov: 20 };
const CAM_SECT2: Cam3 = { pos: [0, 0.5, 11.8], look: [0, -0.42, 0], fov: 20 };
const CAM_LOST_A: Cam3 = { pos: [1.2, 7.8, 9.0], look: [0, 0.05, 0], fov: 20 };
const CAM_LOST_B: Cam3 = { pos: [0.8, 7.2, 8.2], look: [0, 0.0, 0], fov: 20 };
const CAM_CROWN_A: Cam3 = { pos: [1.8, 4.0, 15.2], look: [0, -0.2, 0], fov: 20 };
const CAM_CROWN_B: Cam3 = { pos: [1.2, 3.0, 13.2], look: [0, -0.25, 0], fov: 20 };
const CAM_CMP: Cam3 = { pos: [0, 7.4, 20.6], look: [0, -0.3, 0], fov: 20 };
const CMP_X = [1.42, 0, -1.42]; // right→left reads first in Arabic: direct, onlay, crown

type View = { cam: Cam3; node: React.ReactNode; rotY: number };

const view3D = (t: number): View | null => {
  // ---------------- S1–S3a: intact → section → caries
  if (t < B.lost) {
    const toSect = ramp(t, B.answer, 6.2);
    const cam = t < B.answer ? lerpCam(CAM_A, CAM_B, ramp(t, 0, B.answer)) : t < 6.25 ? lerpCam(CAM_B, CAM_SECT, toSect) : lerpCam(CAM_SECT, CAM_SECT2, ramp(t, 6.3, 9.7));
    const spin = -0.75 + 0.1 * Math.min(t, B.answer);
    const rotY = t < B.answer ? spin : spin * (1 - ramp(t, B.answer, 5.95));
    const intactOp = 1 - ramp(t, 5.6, 6.15);
    const showSect = t > 5.55;
    const ghost = window01(t, B.crownWord, 4.6, 0.45, 0.5);
    let base = G.section();
    let overlay: { g: ReturnType<typeof G.section>; k: number } | null = null;
    if (t >= 7.81 && t < 8.3) overlay = { g: G.sectionCaries(1), k: ramp(t, 7.81, 8.3) };
    else if (t >= 8.3 && t < 8.6) base = G.sectionCaries(1);
    else if (t >= 8.6 && t < 9.1) {
      base = G.sectionCaries(1);
      overlay = { g: G.sectionCaries(2), k: ramp(t, 8.6, 9.1) };
    } else if (t >= 9.1) base = G.sectionCaries(2);
    return {
      cam,
      rotY,
      node: (
        <group rotation={[0, rotY, 0]}>
          {showSect ? (
            <Geo g={base}>
              <TissueMat />
            </Geo>
          ) : null}
          {overlay ? (
            <Geo g={overlay.g}>
              <TissueMat opacity={overlay.k} over />
            </Geo>
          ) : null}
          {intactOp > 0.001 ? (
            <Geo g={G.intact()}>
              <TissueMat opacity={intactOp} />
            </Geo>
          ) : null}
          {ghost > 0.001 ? (
            <Geo g={G.crown()} position={[0, 0.16 + 0.03 * Math.sin(t * 2.2), 0]} scale={1.02}>
              <GhostMat opacity={0.32 * ghost} />
            </Geo>
          ) : null}
        </group>
      ),
    };
  }
  // ---------------- S3b: what was lost (MOD + access), ghost of the missing structure
  if (t < 12.9) {
    const cam = lerpCam(CAM_LOST_A, CAM_LOST_B, ramp(t, B.lost, 12.6));
    const rotY = -0.3 + 0.08 * (t - B.lost);
    const ghost = kf(t, [[B.lost, 0.8], [10.0, 0.8], [10.9, 0.22]]) + 0.06 * Math.sin(t * 5) * ramp(t, 10.9, 11.3);
    return {
      cam,
      rotY,
      node: (
        <group rotation={[0, rotY, 0]}>
          <Geo g={G.lost()}>
            <TissueMat />
          </Geo>
          <Geo g={G.lostVolume()}>
            <GhostMat opacity={ghost} />
          </Geo>
        </group>
      ),
    };
  }
  // ---------------- S6a: preparation + ceramic crown seating
  if (t >= 22.2 && t < 25.5) {
    const cam = lerpCam(CAM_CROWN_A, CAM_CROWN_B, ramp(t, 22.2, 25.4));
    const rotY = 0.62 - 0.16 * (t - 22.2);
    const drop = kf(t, [[22.5, 0.8], [B.crown, 0.65], [23.95, 0]], Easing.inOut(Easing.cubic));
    const op = ramp(t, 22.5, 23.0);
    return {
      cam,
      rotY,
      node: (
        <group rotation={[0, rotY, 0]}>
          <Geo g={G.prep()}>
            <TissueMat />
          </Geo>
          {op > 0.001 ? (
            <Geo g={G.crown()} position={[0, drop, 0]}>
              <CeramicMat opacity={op < 1 ? op : 1} />
            </Geo>
          ) : null}
        </group>
      ),
    };
  }
  // ---------------- S8: restorative options by remaining structure
  if (t >= 32.9 && t < 37.6) {
    const k = (i: number) => ramp(t, 33.3 + i * 0.3, 33.9 + i * 0.3, out);
    const rotY = 0.5 + 0.07 * (t - 32.9);
    return {
      cam: lerpCam(CAM_CMP, { ...CAM_CMP, pos: [0, 7.0, 19.6] }, ramp(t, 33, 37)),
      rotY,
      node: (
        <>
          <group position={[CMP_X[0], -0.35 * (1 - k(0)), 0]} rotation={[0, rotY, 0]} scale={k(0) > 0.001 ? 1 : 0.0001}>
            <Geo g={G.direct()}>
              <TissueMat opacity={k(0) < 1 ? Math.max(0.01, k(0)) : 1} />
            </Geo>
          </group>
          <group position={[CMP_X[1], -0.35 * (1 - k(1)), 0]} rotation={[0, rotY, 0]} scale={k(1) > 0.001 ? 1 : 0.0001}>
            <Geo g={G.onlayBase()}>
              <TissueMat opacity={k(1) < 1 ? Math.max(0.01, k(1)) : 1} />
            </Geo>
            <Geo g={G.onlay()}>
              <CeramicMat tint="#9fd8ce" opacity={k(1) < 1 ? Math.max(0.01, k(1)) : 1} />
            </Geo>
          </group>
          <group position={[CMP_X[2], -0.35 * (1 - k(2)), 0]} rotation={[0, rotY, 0]} scale={k(2) > 0.001 ? 1 : 0.0001}>
            <Geo g={G.prepSmall()}>
              <TissueMat opacity={k(2) < 1 ? Math.max(0.01, k(2)) : 1} />
            </Geo>
            <Geo g={G.crownTeal()}>
              <CeramicMat tint="#9fd8ce" opacity={k(2) < 1 ? Math.max(0.01, k(2)) : 1} />
            </Geo>
          </group>
        </>
      ),
    };
  }
  return null;
};

/** Opacity of the 3D layer (cross-fades with the 2D sections and typography). */
const op3D = (t: number) => {
  if (t < 12.9) return 1 - ramp(t, 12.25, 12.75);
  if (t < 25.5) return Math.min(ramp(t, 22.35, 22.8), 1 - ramp(t, 24.95, 25.35));
  return Math.min(ramp(t, 32.9, 33.3), 1 - ramp(t, B.follow, B.follow + 0.5));
};

/* ---------------------------------------------------------------- loading cycles */
const chew = (t: number, from: number, to: number, period = 0.62) => {
  if (t < from) return 0;
  const p = 0.5 - 0.5 * Math.cos((2 * Math.PI * (t - from)) / period);
  return p * (1 - ramp(t, to - 0.3, to));
};

/* ---------------------------------------------------------------- backdrop */
const Backdrop: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 60% at 50% 42%, ${C.navy2} 0%, ${C.navy} 62%, #040912 100%)` }} />
    {/* lab grid, barely there */}
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 0.05 }}>
      {Array.from({ length: 13 }, (_, i) => (
        <line key={`v${i}`} x1={i * 90} y1={0} x2={i * 90} y2={1920} stroke="#9fc7d6" strokeWidth={1} />
      ))}
      {Array.from({ length: 22 }, (_, i) => (
        <line key={`h${i}`} x1={0} y1={i * 90} x2={1080} y2={i * 90} stroke="#9fc7d6" strokeWidth={1} />
      ))}
    </svg>
    {/* slow teal key light drifting behind the specimen */}
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${48 + 6 * Math.sin(t * 0.25)}% ${40 + 3 * Math.cos(t * 0.2)}%, rgba(95,201,188,0.10) 0%, rgba(95,201,188,0) 38%)`,
      }}
    />
  </AbsoluteFill>
);

/* ---------------------------------------------------------------- stiffness chart (Reeh et al. 1989) */
const StiffnessChart: React.FC<{ t: number; L: Str; tr: boolean }> = ({ t, L, tr }) => {
  const from = 10.9;
  const to = 12.55;
  if (t < from || t > to) return null;
  const v = window01(t, from, to, 0.35, 0.3);
  const rows: [string, number][] = [
    [L.chartRows[0], 5],
    [L.chartRows[1], 20],
    [L.chartRows[2], 63],
  ];
  return (
    <div style={{ position: "absolute", top: 250, left: 90, width: 900, opacity: v, direction: tr ? "ltr" : "rtl" }}>
      <div style={{ fontFamily: tr ? sans : arabic, fontWeight: 600, fontSize: tr ? 32 : 34, color: C.ivory }}>{L.chartTitle}</div>
      <div style={{ fontFamily: sans, fontSize: 16, letterSpacing: 3, color: C.teal, marginTop: 4, direction: "ltr", textAlign: tr ? "left" : "right" }}>
        RELATIVE STIFFNESS LOSS · IN VITRO · REEH ET AL., J ENDOD 1989
      </div>
      {rows.map(([lab, val], i) => {
        const k = ramp(t, 11.15 + i * 0.22, 11.75 + i * 0.22, out);
        const hot = i === 2;
        return (
          <div key={i} style={{ marginTop: i ? 16 : 24, display: "flex", alignItems: "center", gap: 18 }}>
            <div style={{ width: 380, fontFamily: tr ? sans : arabic, fontSize: tr ? 23 : 26, color: hot ? C.ivory : C.ivoryDim, fontWeight: hot ? 600 : 400 }}>{lab}</div>
            <div style={{ flex: 1, height: 16, borderRadius: 8, background: "rgba(243,236,223,0.08)", position: "relative", direction: "rtl" }}>
              <div style={{ position: "absolute", [tr ? "left" : "right"]: 0, top: 0, bottom: 0, width: `${val * k}%`, borderRadius: 8, background: hot ? C.amber : C.teal }} />
            </div>
            <div style={{ width: 80, fontFamily: sans, fontWeight: 600, fontSize: 28, color: hot ? C.amber : C.ivory, direction: "ltr", textAlign: tr ? "right" : "left" }}>
              {Math.round(val * k)}%
            </div>
          </div>
        );
      })}
    </div>
  );
};

/* ---------------------------------------------------------------- the question (S7) */
const Question: React.FC<{ t: number; L: Str; tr: boolean }> = ({ t, L, tr }) => {
  if (t < 26.8 || t > 31.7) return null;
  const v = window01(t, 26.85, 31.65, 0.4, 0.35);
  const l1 = ramp(t, B.but, B.but + 0.5, out);
  const l2 = ramp(t, B.needs, B.needs + 0.5, out);
  const dim = 1 - 0.65 * ramp(t, B.answer2, B.answer2 + 0.4);
  const no = ramp(t, B.no, B.no + 0.35, Easing.out(Easing.back(1.6)));
  return (
    <AbsoluteFill style={{ opacity: v }}>
      <div style={{ position: "absolute", top: 560, width: 1080, textAlign: "center", direction: tr ? "ltr" : "rtl", opacity: dim }}>
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 6, color: C.teal, opacity: l1 }}>THE CLINICAL QUESTION</div>
        <div style={{ marginTop: 26, fontFamily: tr ? sans : arabicDisplay, fontWeight: 700, fontSize: tr ? 58 : 64, lineHeight: 1.45, color: C.ivory, opacity: l1, transform: `translateY(${(1 - l1) * 20}px)` }}>
          {L.q1}
        </div>
        <div style={{ fontFamily: tr ? sans : arabicDisplay, fontWeight: 700, fontSize: tr ? 58 : 64, lineHeight: 1.45, color: C.ivory, opacity: l2, transform: `translateY(${(1 - l2) * 20}px)` }}>
          {L.q2}<span style={{ color: C.teal }}>{tr ? "?" : "؟"}</span>
        </div>
      </div>
      {no > 0.001 ? (
        <div style={{ position: "absolute", top: 930, width: 1080, textAlign: "center", opacity: Math.min(1, no) }}>
          <div style={{ fontFamily: tr ? sans : arabicDisplay, fontWeight: tr ? 700 : 800, fontSize: tr ? 170 : 220, lineHeight: 1.1, color: C.teal, transform: `scale(${0.85 + 0.15 * no})` }}>{L.no}</div>
          <div style={{ fontFamily: tr ? sans : arabic, fontWeight: 500, fontSize: 40, color: C.ivory, marginTop: 6, direction: tr ? "ltr" : "rtl" }}>{L.notAlways}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------------------------------------------------------------- decision factors (S8) */
const Factors: React.FC<{ t: number; L: Str; tr: boolean }> = ({ t, L, tr }) => {
  if (t < 31.4 || t > B.follow + 0.4) return null;
  const v = window01(t, 31.45, B.follow + 0.35, 0.35, 0.35);
  const chips: [number, string, number][] = [
    [B.location, L.chips[0], B.amount],
    [B.amount, L.chips[1], B.condition],
    [B.condition, L.chips[2], 99],
  ];
  return (
    <AbsoluteFill style={{ opacity: v }}>
      <div style={{ position: "absolute", top: 430, width: 1080, display: "flex", justifyContent: "center", gap: 16, direction: tr ? "ltr" : "rtl", flexWrap: "wrap", padding: "0 50px", boxSizing: "border-box" }}>
        {chips.map(([at, text, until], i) => {
          const k = ramp(t, at, at + 0.35, out);
          const active = t >= at && t < until ? 1 : 0;
          return (
            <div
              key={i}
              style={{
                opacity: k,
                transform: `translateY(${(1 - k) * 14}px)`,
                fontFamily: tr ? sans : arabic,
                fontWeight: 600,
                fontSize: tr ? 27 : 30,
                color: active ? C.navy : C.ivory,
                background: active ? C.teal : "rgba(243,236,223,0.06)",
                border: `1.5px solid ${active ? C.teal : "rgba(243,236,223,0.25)"}`,
                borderRadius: 999,
                padding: "8px 26px 12px",
              }}
            >
              <span style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, [tr ? "marginRight" : "marginLeft"]: 12, opacity: 0.8 }}>{i + 1}</span>
              {text}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------------------------------------------------------------- composition */
const SFX: [number, string, number, number?][] = [
  [B.answer + 0.05, "whoosh", 0.1],
  [B.see, "tick", 0.07],
  [B.see + 0.3, "tick", 0.06],
  [B.see + 0.6, "tick", 0.06],
  [B.lost - 0.15, "whoosh", 0.12],
  [11.2, "tick", 0.06],
  [12.25, "whoosh", 0.08],
  [B.fracture, "impact", 0.12],
  [B.extends, "scrape", 0.08, 0.9],
  [B.loseTooth, "impact", 0.15],
  [22.3, "whoosh", 0.1],
  [23.92, "cure", 0.1],
  [B.no, "tick", 0.12],
  [B.decision - 0.05, "whoosh", 0.08],
  [B.location, "tick", 0.06],
  [B.amount, "tick", 0.06],
  [B.condition, "tick", 0.06],
];

export const DentalEp03: React.FC<{ lang?: Lang }> = ({ lang = "ar" }) => {
  const L = STR[lang];
  const tr = lang !== "ar";
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const v3 = view3D(t);
  const o3 = op3D(t);
  const P = (p: [number, number, number], offset?: [number, number, number]) => (v3 ? project3(v3.cam, p, v3.rotY, offset) : ([0, 0] as [number, number]));

  // ----- 2D biomechanics
  const weakOn = t > 12.2 && t < 22.75;
  const weakV = Math.min(ramp(t, 12.35, 12.85), 1 - ramp(t, 21.95, 22.35));
  const crownOn = t > 24.9 && t < 27.3;
  const crownV = Math.min(ramp(t, 24.95, 25.35), 1 - ramp(t, 26.85, 27.25));
  const press = crownOn ? chew(t, 25.2, 27.2) : chew(t, B.pressure, 20.4);
  const crack = kf(t, [[B.fracture, 0], [16.0, 0.22], [B.extends, 0.27], [18.95, 1]]);
  const split = ramp(t, B.loseTooth, B.loseTooth + 0.55, out);

  const subsHide = Math.max(window01(t, 26.85, 31.45, 0.2, 0.2), ramp(t, OUTRO_START, OUTRO_START + 0.35));
  const outroHide = ramp(t, OUTRO_START, OUTRO_START + 0.35);
  const dip = Math.max(0, 1 - Math.abs(t - B.lost) / 0.16);

  // seated-crown flash point (margin, buccal side)
  const seatK = window01(t, 23.92, 24.7, 0.08, 0.55);

  return (
    <LangCtx.Provider value={lang}>
    <AbsoluteFill style={{ background: C.navy }}>
      <Backdrop t={t} />

      {/* ================= 3D specimen ================= */}
      {v3 && o3 > 0.001 ? (
        <AbsoluteFill style={{ opacity: o3 }}>
          <Stage3D cam={v3.cam}>{v3.node}</Stage3D>
        </AbsoluteFill>
      ) : null}
      {dip > 0 ? <AbsoluteFill style={{ background: C.navy, opacity: dip * 0.85 }} /> : null}

      {/* ================= 2D sections ================= */}
      {weakOn ? (
        <AbsoluteFill style={{ opacity: weakV }}>
          <Section2D
            t={t}
            mode="weak"
            press={press}
            stress={ramp(t, 13.35, 13.9) * (1 - 0.6 * ramp(t, 20.5, 21.1))}
            crack={crack}
            split={split}
            gpGlow={ramp(t, B.despite + 0.2, B.despite + 0.7)}
            spread={0}
            ferrule={0}
            reveal={ramp(t, 12.3, 13.1, out)}
          />
        </AbsoluteFill>
      ) : null}
      {crownOn ? (
        <AbsoluteFill style={{ opacity: crownV }}>
          <Section2D t={t} mode="crowned" press={press} stress={ramp(t, 25.3, 25.8)} crack={0} split={0} gpGlow={0} spread={ramp(t, B.distribute, 26.1)} ferrule={ramp(t, 25.7, 26.1)} reveal={1} />
        </AbsoluteFill>
      ) : null}

      {/* ================= S1 hook ================= */}
      <Heading t={t} from={-1} to={5.15} kicker="AFTER ROOT CANAL TREATMENT" title={L.hookTitle} size={56} />
      {v3 && t > B.crownWord && t < 4.6 ? (
        <Callout t={t} from={B.crownWord + 0.15} to={4.5} at={P([0.38, 0.8, 0.2], [0, 0.16, 0])} to2={[800, 560]} ar={L.crown} en="Crown" />
      ) : null}

      {/* ================= S2 structure ================= */}
      {v3 && t > 6.4 && t < 7.8 ? (
        <>
          <Callout t={t} from={B.see} to={7.75} at={P([-0.56, 0.42, CUT_Z])} to2={[300, 560]} ar={L.enamel} en="Enamel" align="left" />
          <Callout t={t} from={B.see + 0.3} to={7.75} at={P([0.44, 0.12, CUT_Z])} to2={[760, 700]} ar={L.dentin} en="Dentin" />
          <Callout t={t} from={B.see + 0.6} to={7.75} at={P([0.0, 0.2, CUT_Z])} to2={[640, 1180]} ar={L.pulp} en="Pulp" />
        </>
      ) : null}
      <Pill t={t} from={B.before} to={B.lost - 0.1} text={L.beforeRct} x={-1} y={250} />
      {v3 && t > 8.0 && t < B.lost ? (
        <Callout t={t} from={8.35} to={B.lost - 0.08} at={P([-0.5, 0.48, CUT_Z])} to2={[300, 760]} ar={L.caries} en="Caries" color={C.amber} align="left" />
      ) : null}

      {/* ================= S3 lost structure ================= */}
      {v3 && t > B.lost && t < 12.6 ? (
        <>
          <Callout t={t} from={B.big} to={12.45} at={P([0.42, 0.66, 0.0])} to2={[860, 1360]} align="left" ar={L.lost} en="Lost tooth structure" color={C.teal} />
        </>
      ) : null}
      <StiffnessChart t={t} L={L} tr={tr} />

      {/* ================= S4–S5 biomechanics (illustrative) ================= */}
      <Heading t={t} from={12.5} to={15.75} kicker="BIOMECHANICS · CHEWING LOAD" title={L.pressure} size={50} top={178} />
      <Callout t={t} from={B.repeated} to={15.4} at={SA.cuspBaseL} to2={[790, 1010]} ar={L.stress} en="Stress at the cusp base" color={C.amber} align="right" size={34} />
      <Pill t={t} from={14.35} to={15.75} text={L.cuspsSpread} x={-1} y={1395} size={26} color={C.amber} />
      <Callout t={t} from={B.fracture + 0.05} to={17.95} at={[668, 760]} to2={[820, 600]} ar={L.crackStart} en="Crack initiation" color={C.hot} align="right" size={34} />
      <Heading t={t} from={B.problem} to={19.2} kicker="FRACTURE PROPAGATION" title={L.ifExtends} size={50} top={178} />
      <Callout t={t} from={16.9} to={18.1} at={SA.bone} to2={[880, 1300]} ar={L.bone} en="Alveolar bone" color={C.ivoryDim} align="left" size={32} />
      <Callout t={t} from={B.root + 0.1} to={20.7} at={SA.crackRoot} to2={[800, 1290]} ar={L.toRoot} en="Root extension" color={C.hot} align="right" size={34} />
      <Heading t={t} from={B.loseTooth} to={20.75} kicker="OFTEN NON-RESTORABLE" title={L.loseTooth} size={50} top={178} />
      <Heading t={t} from={B.despite} to={22.55} kicker="EVEN WITH SUCCESSFUL ENDODONTICS" title={L.despite} size={50} top={178} />
      <Callout t={t} from={B.success + 0.1} to={22.5} at={SA.canal} to2={[330, 1230]} ar={L.canalFill} en="Root filling ✓" color={C.teal} align="left" size={34} />
      {tr ? (
        <>
          <Pill t={t} from={12.7} to={14.35} text={L.illustrative} x={-1} y={1418} size={18} color={C.ivoryDim} dir="ltr" />
          <Pill t={t} from={15.75} to={22.5} text={L.illustrative} x={-1} y={1418} size={18} color={C.ivoryDim} dir="ltr" />
        </>
      ) : (
        <Pill t={t} from={12.7} to={22.5} text={L.illustrative} x={-1} y={1418} size={18} color={C.ivoryDim} dir="ltr" />
      )}

      {/* ================= S6 crown ================= */}
      <Heading t={t} from={22.45} to={25.0} kicker="FULL-COVERAGE CERAMIC CROWN" title={L.crownRole} size={50} top={178} />
      {v3 && t > 24.2 && t < 25.4 ? (
        <Callout t={t} from={B.protect} to={25.3} at={P([-0.3, 0.62, 0.32])} to2={[300, 600]} size={34} ar={L.cuspCover} en="Cuspal coverage" align="left" />
      ) : null}
      {v3 && seatK > 0.001
        ? (() => {
            const [mx, my] = P([0, 0.06, 0.45]);
            return (
              <div
                style={{
                  position: "absolute",
                  left: mx - 260,
                  top: my - 50,
                  width: 520,
                  height: 100,
                  borderRadius: "50%",
                  background: "radial-gradient(ellipse at center, rgba(95,201,188,0.55) 0%, rgba(95,201,188,0) 70%)",
                  opacity: seatK,
                  mixBlendMode: "screen",
                }}
              />
            );
          })()
        : null}
      <Heading t={t} from={B.distribute} to={26.95} kicker="LOAD DISTRIBUTION" title={L.distribute} size={50} top={178} />
      <Pill t={t} from={25.75} to={26.95} text={L.ferrule} x={-1} y={1395} size={26} />
      {crownOn ? (
        <div style={{ position: "absolute", left: 196, top: 690, fontFamily: sans, fontWeight: 600, fontSize: 24, color: C.teal, opacity: crownV * ramp(t, 25.8, 26.1) }}>2 mm</div>
      ) : null}

      {/* ================= S7 question ================= */}
      <Question t={t} L={L} tr={tr} />

      {/* ================= S8 decision ================= */}
      <Heading t={t} from={B.decision} to={B.follow + 0.2} kicker="CLINICAL DECISION" title={L.decision} size={50} top={190} />
      <Factors t={t} L={L} tr={tr} />
      <Pill t={t} from={B.location + 0.2} to={B.amount - 0.05} text={L.posterior} x={-1} y={560} size={25} />
      <Pill t={t} from={B.condition + 0.15} to={B.follow + 0.1} text={L.condition} x={-1} y={560} size={25} />
      {v3 && t > 33.2 && t < B.follow + 0.4
        ? L.options.map((name, i) => {
            const k = ramp(t, 33.6 + i * 0.3, 34.1 + i * 0.3, out) * (1 - ramp(t, B.follow, B.follow + 0.4));
            const [x, y] = project3(v3.cam, [CMP_X[i], -1.5, 0]);
            const sub = L.optionSubs[i];
            return (
              <div key={i} style={{ position: "absolute", left: x - 170, top: y + 26, width: 340, textAlign: "center", opacity: k, direction: tr ? "ltr" : "rtl" }}>
                <div style={{ fontFamily: tr ? sans : arabic, fontWeight: 700, fontSize: tr ? 26 : 29, color: C.ivory }}>{name}</div>
                <div style={{ fontFamily: tr ? sans : arabic, fontWeight: tr ? 500 : 400, fontSize: tr ? 21 : 23, color: C.teal, marginTop: 2 }}>{sub}</div>
                <div style={{ margin: "10px auto 0", width: 180, height: 6, borderRadius: 3, background: "rgba(243,236,223,0.12)", direction: "rtl" }}>
                  <div style={{ width: `${[85, 58, 30][i]}%`, height: 6, borderRadius: 3, background: C.ivory, opacity: 0.8 }} />
                </div>
              </div>
            );
          })
        : null}
      <div style={{ position: "absolute", top: 1440, width: 1080, textAlign: "center", fontFamily: tr ? sans : arabic, fontSize: tr ? 20 : 22, color: C.ivoryDim, direction: tr ? "ltr" : "rtl", opacity: window01(t, 34.4, B.follow + 0.1, 0.4, 0.3) }}>
        {L.footnote}
      </div>

      {/* ================= HUD ================= */}
      <Chapter
        t={t * (1 - outroHide) + 0 * outroHide}
        chapters={[
          [0, 5.25, "00", L.chapters[0]],
          [5.25, 12.3, "01", L.chapters[1]],
          [12.3, 22.45, "02", L.chapters[2]],
          [22.45, 26.9, "03", L.chapters[3]],
          [26.9, OUTRO_START, "04", L.chapters[4]],
        ]}
      />
      {tr ? (
        <SubtitlesLine t={t} times={LINES.map((l) => [l[0].start, l[l.length - 1].end] as [number, number])} lines={TR_LINES} hide={subsHide} />
      ) : (
        <Subtitles t={t} lines={LINES} hide={subsHide} />
      )}
      <Brand03 hide={outroHide} />

      {/* ================= OUTRO ================= */}
      <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={EP03_FRAMES - Math.round(OUTRO_START * FPS)} layout="none">
        <DtSidiOutro tagline={L.tagline} subtitle="Dental Education" sfxVolume={0.2} {...(tr ? { latin: true, labels: ["Kaydet", "Paylaş", "Takip et"] as [string, string, string] } : {})} />
      </Sequence>
      <div
        style={{
          position: "absolute",
          bottom: 52,
          width: 1080,
          textAlign: "center",
          opacity: 0.5 * ramp(t, OUTRO_START + 1.6, OUTRO_START + 2.3),
          fontFamily: sans,
          fontSize: 15,
          lineHeight: 1.6,
          letterSpacing: 0.4,
          color: C.ivory,
          padding: "0 70px",
          boxSizing: "border-box",
        }}
      >
        References: AAE, Endodontics: Colleagues for Excellence (2004) · Reeh, Messer &amp; Douglas, J Endod 1989 · Aquilino &amp; Caplan, J Prosthet Dent 2002 · Juloski et al., J Endod 2012
        <div style={{ fontFamily: arabic, fontSize: 19, direction: tr ? "ltr" : "rtl", marginTop: 4 }}>{L.refsNote}</div>
      </div>

      {/* ================= AUDIO: voice untouched, effects well underneath ================= */}
      <Audio src={staticFile(VOICE)} volume={1} />
      {SFX.map(([when, name, vol, dur], i) => (
        <Sequence key={i} from={Math.round(when * FPS)} durationInFrames={dur ? Math.round(dur * FPS) : undefined} layout="none">
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
    </LangCtx.Provider>
  );
};
