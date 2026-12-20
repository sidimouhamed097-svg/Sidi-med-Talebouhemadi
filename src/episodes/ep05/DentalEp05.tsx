import React from "react";
import { AbsoluteFill, Audio, Easing, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { arabic, arabicDisplay, DtSidiOutro, ramp, sans, window01 } from "../../studio";
import { Brand03 } from "../ep03/Hud03";
import { project3 } from "../ep03/Stage3D";
import { GERMS, PLACES, STAGE6, toWorld, ToothId, V } from "./arch3d";
import { REAL6 } from "./real6";
import { EP05_FRAMES, PLATE_FRAMES } from "./frames";
import { SubtitlesAR } from "./SubtitlesAR";
import { Cam, SC, stateAt, State } from "./timeline05";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";

/**
 * Ep05 «الضرس الدائم الأول بعمر ٦ سنين» — hybrid pipeline:
 * Blender/Cycles plates (scripts/ep05: SDF anatomy → PLY → physically based render, depth of field)
 * composited here with typography pinned to the anatomy (same cameras, timeline05.ts), Arabic
 * subtitles, the untouched voice and quiet procedural SFX.
 * Accuracy notes: the first permanent molar erupts ≈ 6–7 y distal to the second primary molar, with
 * no primary predecessor; premolars develop beneath the primary molars. Sealant: ADA/AAPD 2016.
 */
const FPS = 30;
// groove centre-lines and central pit of the licensed molar model (scripts/ep05/prep_dundee.py)
const FISSURES = REAL6.fissures;
const PIT = REAL6.pit;
const C = {
  navy: "#060d1b",
  navy2: "#0c1a31",
  ivory: "#f3ecdf",
  ivoryDim: "rgba(243,236,223,0.66)",
  gold: "#d9b36c",
  goldSoft: "#e2c27f",
  teal: "#5fc9bc",
  amber: "#e0a458",
  blue: "#6fa8ff",
};
const out = Easing.bezier(0.22, 1, 0.36, 1);
const AR = (n: number) => String(n).replace(/\d/g, (d) => "٠١٢٣٤٥٦٧٨٩"[Number(d)]);

/* ------------------------------------------------ typography */
const Kicker: React.FC<{ t: number; from: number; to: number; text: string; top?: number }> = ({ t, from, to, text, top = 168 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.35, 0.35);
  return (
    <div dir="rtl" style={{ position: "absolute", top, right: 72, display: "flex", alignItems: "center", gap: 14, opacity: v }}>
      <div style={{ width: 46 * ramp(t, from, from + 0.6, out), height: 1.5, background: C.gold }} />
      <div style={{ fontFamily: arabic, fontWeight: 500, fontSize: 25, color: C.goldSoft }}>{text}</div>
    </div>
  );
};
const Title: React.FC<{ t: number; from: number; to: number; lines: React.ReactNode[]; top?: number; size?: number }> = ({ t, from, to, lines, top = 214, size = 66 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.35, 0.35);
  return (
    <div dir="rtl" style={{ position: "absolute", top, right: 72, left: 72, opacity: v }}>
      {lines.map((l, i) => {
        const k = ramp(t, from + 0.12 * i, from + 0.12 * i + 0.55, out);
        return (
          <div key={i} style={{ fontFamily: arabic, fontWeight: 700, fontSize: size, lineHeight: 1.32, color: C.ivory, opacity: k, transform: `translateY(${(1 - k) * 22}px)`, textShadow: "0 4px 30px rgba(0,0,0,0.55)" }}>
            {l}
          </div>
        );
      })}
    </div>
  );
};
/** a pin anchored on the anatomy: dot, stem, glass label */
const Pin: React.FC<{ t: number; from: number; to: number; at: [number, number]; text: React.ReactNode; color?: string; up?: number; size?: number; dashed?: boolean; strike?: number }> = ({
  t,
  from,
  to,
  at,
  text,
  color = C.gold,
  up = 120,
  size = 30,
  dashed,
  strike = 0,
}) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.25, 0.3);
  const k = ramp(t, from, from + 0.45, out);
  const [x, y] = at;
  const tipY = y - up * k;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: v, pointerEvents: "none" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <circle cx={x} cy={y} r={9 + 5 * (1 - k)} fill="none" stroke={color} strokeWidth={2} opacity={0.7 * k} />
        <circle cx={x} cy={y} r={4.5} fill={color} />
        <line x1={x} y1={y - 9} x2={x} y2={tipY} stroke={color} strokeWidth={1.8} strokeDasharray={dashed ? "5 6" : undefined} />
      </svg>
      <div style={{ position: "absolute", left: Math.min(Math.max(x - 300, 40), 1080 - 640), top: tipY - size * 1.9, width: 600, display: "flex", justifyContent: "center" }}>
        <div
          dir="rtl"
          style={{
            position: "relative",
            fontFamily: arabic,
            fontWeight: 700,
            fontSize: size,
            color: dashed ? C.ivoryDim : C.ivory,
            padding: "6px 20px 10px",
            borderRadius: 16,
            background: "rgba(6,12,24,0.62)",
            border: `1.5px ${dashed ? "dashed" : "solid"} ${color}`,
            boxShadow: "0 10px 30px rgba(0,0,0,0.45)",
            whiteSpace: "nowrap",
            transform: `scale(${0.9 + 0.1 * k})`,
          }}
        >
          {text}
          {strike > 0 ? <div style={{ position: "absolute", right: 14, top: "52%", height: 3, width: `calc(${strike * 100}% - 28px)`, background: C.amber, borderRadius: 2 }} /> : null}
        </div>
      </div>
    </div>
  );
};
const Note: React.FC<{ t: number; from: number; to: number; text: React.ReactNode; y: number; color?: string; size?: number }> = ({ t, from, to, text, y, color = C.gold, size = 28 }) => {
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  const k = ramp(t, from, from + 0.4, out);
  return (
    <div style={{ position: "absolute", top: y, width: 1080, display: "flex", justifyContent: "center", opacity: v, transform: `translateY(${(1 - k) * 14}px)` }}>
      <div dir="rtl" style={{ maxWidth: 940, textAlign: "center", fontFamily: arabic, fontWeight: 500, fontSize: size, lineHeight: 1.45, color: C.ivory, padding: "8px 26px 12px", borderRadius: 18, background: "rgba(6,12,24,0.6)", borderRight: `3px solid ${color}` }}>
        {text}
      </div>
    </div>
  );
};

/* ------------------------------------------------ age ruler (development) */
const AgeRuler: React.FC<{ t: number; age: number }> = ({ t, age }) => {
  const from = SC.sectionIn;
  const to = SC.heroIn - 0.1;
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.4, 0.35);
  const L = 820;
  const x0 = 130;
  const X = (a: number) => x0 + L - (a / 9) * L; // RTL: age grows to the left
  return (
    <div style={{ position: "absolute", left: 0, top: 300, width: 1080, height: 120, opacity: v }}>
      <svg width={1080} height={120}>
        <line x1={x0} y1={60} x2={x0 + L} y2={60} stroke="rgba(243,236,223,0.28)" strokeWidth={2} />
        <line x1={X(Math.min(age, 9))} y1={60} x2={x0 + L} y2={60} stroke={C.gold} strokeWidth={3} />
        {[0, 3, 6, 9].map((a) => (
          <g key={a}>
            <line x1={X(a)} y1={50} x2={X(a)} y2={70} stroke={a === 6 ? C.gold : "rgba(243,236,223,0.5)"} strokeWidth={2} />
          </g>
        ))}
        <circle cx={X(age)} cy={60} r={11} fill={C.navy} stroke={C.gold} strokeWidth={3} />
        <circle cx={X(age)} cy={60} r={4} fill={C.gold} />
      </svg>
      {[0, 3, 6, 9].map((a) => (
        <div key={a} style={{ position: "absolute", left: X(a) - 60, width: 120, top: 78, textAlign: "center", fontFamily: arabic, fontWeight: 500, fontSize: 22, color: a === 6 ? C.goldSoft : C.ivoryDim }}>
          {a === 0 ? "الولادة" : `${AR(a)} سنوات`}
        </div>
      ))}
      <div dir="rtl" style={{ position: "absolute", left: X(age) - 110, width: 220, top: 4, textAlign: "center", fontFamily: arabic, fontWeight: 700, fontSize: 26, color: C.ivory }}>
        العمر ≈ {AR(Math.round(age))} {Math.round(age) >= 3 && Math.round(age) <= 10 ? "سنوات" : "سنة"}
      </div>
    </div>
  );
};

/* ------------------------------------------------ lifeline (a tooth for decades) */
const Lifeline: React.FC<{ t: number }> = ({ t }) => {
  const from = B.accompany;
  const to = SC.macroIn - 0.1;
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.3, 0.35);
  const k = ramp(t, from + 0.1, B.years + 0.9, Easing.inOut(Easing.cubic));
  const marks = [6, 20, 40, 60];
  const x0 = 110;
  const L = 860;
  const X = (i: number) => x0 + L - (i / (marks.length - 1)) * L;
  return (
    <div style={{ position: "absolute", top: 1300, left: 0, width: 1080, height: 130, opacity: v }}>
      <svg width={1080} height={130}>
        <line x1={x0} y1={50} x2={x0 + L} y2={50} stroke="rgba(243,236,223,0.25)" strokeWidth={2} />
        <line x1={x0 + L - L * k} y1={50} x2={x0 + L} y2={50} stroke={C.gold} strokeWidth={4} strokeLinecap="round" />
        {marks.map((m, i) => (
          <circle key={m} cx={X(i)} cy={50} r={i / (marks.length - 1) <= k + 0.001 ? 8 : 5} fill={i / (marks.length - 1) <= k + 0.001 ? C.gold : "rgba(243,236,223,0.4)"} />
        ))}
      </svg>
      {marks.map((m, i) => (
        <div key={m} style={{ position: "absolute", left: X(i) - 70, width: 140, top: 70, textAlign: "center", fontFamily: arabic, fontWeight: 500, fontSize: 24, color: C.ivoryDim }}>
          {i === marks.length - 1 ? `${AR(m)}+` : AR(m)} {i === 0 ? "سنوات" : "سنة"}
        </div>
      ))}
    </div>
  );
};

/* ------------------------------------------------ SFX (procedural, well under the voice) */
const SFX: [number, string, number][] = [
  [0.25, "ep05/rise", 0.1],
  [B.dayem, "tick", 0.05],
  [B.labni, "tick", 0.04],
  [SC.hookEnd, "whoosh", 0.06],
  [SC.sectionIn - 0.08, "ep05/section", 0.09],
  [7.6, "ep05/rise", 0.07],
  [B.behind, "tick", 0.04],
  [B.without + 0.1, "tick", 0.05],
  [B.without + 0.6, "chime", 0.05],
  [SC.heroIn - 0.08, "whoosh", 0.06],
  [B.chew + 0.1, "tick", 0.04],
  [B.accompany, "ep05/glint", 0.05],
  [SC.macroIn - 0.08, "whoosh", 0.05],
  [B.fissures, "tick", 0.04],
  [SC.cariesIn - 0.06, "ep05/section", 0.07],
  [SC.sealIn - 0.08, "whoosh", 0.05],
  [26.4, "ep05/flow", 0.08],
  [27.82, "cure", 0.05],
  [B.protect, "ep05/glint", 0.07],
  [SC.archIn - 0.08, "whoosh", 0.05],
  [33.55, "chime", 0.05],
  [SC.finalIn - 0.08, "whoosh", 0.05],
];

/* ------------------------------------------------ projection helpers */
const proj = (st: State, p: V | [number, number, number], rotY = 0) => project3(st.cam as Cam, p as [number, number, number], rotY);
const top6 = (age: number): V => toWorld("6", [0, 0.72, 0], STAGE6(age).rise);
const topOf = (id: ToothId, h: number): V => toWorld(id, [0, h, 0]);
const CROWN_H: Record<ToothId, number> = { A: 0.45, B: 0.47, C: 0.6, D: 0.55, E: 0.52, "6": 0.72 };

export const DentalEp05: React.FC<{ plates?: boolean }> = ({ plates = true }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const st = stateAt(t);
  const subsHide = ramp(t, OUTRO_START, OUTRO_START + 0.35);
  const plate = plates && frame < PLATE_FRAMES ? staticFile(`episodes/ep05/frames/f${String(frame).padStart(4, "0")}.png`) : null;
  const plateFade = 1 - ramp(t, OUTRO_START, OUTRO_START + 0.45);
  // scene-cut dips (soft light wipe between plates)
  const cuts = [SC.sectionIn, SC.heroIn, SC.macroIn, SC.cariesIn, SC.sealIn, SC.archIn, SC.finalIn];
  const dip = Math.max(...cuts.map((c) => Math.max(0, 1 - Math.abs(t - c) / 0.16)));

  return (
    <AbsoluteFill style={{ background: C.navy }}>
      {/* backdrop: deep navy with a warm key glow behind the subject */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 62% at 50% 52%, ${C.navy2} 0%, ${C.navy} 60%, #02060d 100%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 58%, rgba(217,179,108,0.07) 0%, rgba(217,179,108,0) 42%)" }} />

      {/* ============ Blender/Cycles plate ============ */}
      {plate ? <Img src={plate} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, opacity: plateFade }} /> : null}
      {/* cinematic grade: vignette + top/bottom falloff for type */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(2,6,13,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,9,18,0.75) 0%, rgba(4,9,18,0) 24%, rgba(4,9,18,0) 72%, rgba(4,9,18,0.7) 100%)" }} />
      {dip > 0 ? <AbsoluteFill style={{ background: "#f6efe0", opacity: dip * 0.22, mixBlendMode: "screen" }} /> : null}
      {dip > 0 ? <AbsoluteFill style={{ background: C.navy, opacity: dip * 0.55 }} /> : null}

      {st ? <Overlay t={t} st={st} /> : null}

      <SubtitlesAR t={t} lines={LINES} hide={subsHide} />
      <Brand03 hide={ramp(t, OUTRO_START, OUTRO_START + 0.35)} />

      {/* ============ outro ============ */}
      <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={EP05_FRAMES - Math.round(OUTRO_START * FPS)} layout="none">
        <DtSidiOutro sfxVolume={0.18} />
      </Sequence>
      <div dir="ltr" style={{ position: "absolute", bottom: 56, width: 1080, textAlign: "center", opacity: 0.5 * ramp(t, OUTRO_START + 1.6, OUTRO_START + 2.3), fontFamily: sans, fontSize: 15, lineHeight: 1.6, color: C.ivory, padding: "0 80px", boxSizing: "border-box" }}>
        Sources: ADA/AAPD Evidence-based Clinical Practice Guideline for Pit-and-Fissure Sealants (JADA 2016) · ADA, Tooth Eruption: The Permanent Teeth
      </div>

      {/* ============ audio: the voice untouched, effects well underneath ============ */}
      <Audio src={staticFile(VOICE)} volume={1} />
      {SFX.map(([when, name, vol], i) => (
        <Sequence key={i} from={Math.max(0, Math.round(when * FPS))} layout="none">
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

const Overlay: React.FC<{ t: number; st: State }> = ({ t, st }) => {
  const nodes: React.ReactNode[] = [];
  /* ---------- 1 · hook ---------- */
  if (st.scene === "arch" && t < SC.sectionIn) {
    const p6 = proj(st, top6(st.age));
    const pE = proj(st, topOf("E", CROWN_H.E));
    nodes.push(
      <Kicker key="k1" t={t} from={-1} to={4.9} text="Dt Sidi · الحلقة ٠٥" top={150} />,
      <Title key="t1" t={t} from={-1} to={4.9} top={196} size={70} lines={["ضرس جديد بعمر ٦ سنين…", <span key="s">لبني <span style={{ color: C.ivoryDim }}>ولا</span> <span style={{ color: C.goldSoft }}>دائم؟</span></span>]} />,
      <Pin key="p6" t={t} from={B.dayem} to={SC.sectionIn - 0.1} at={p6} text="ضرس دائم" up={150} />,
      <Pin key="pE" t={t} from={B.labni} to={SC.hookEnd} at={pE} text="ضرس لبني" color={C.ivory} up={110} size={26} />,
      <Pin key="pq" t={t} from={B.ytbaddal} to={SC.sectionIn - 0.1} at={[p6[0], p6[1] - 150]} text="«لبني ورح يتبدّل»؟" color={C.ivoryDim} up={95} size={26} dashed strike={ramp(t, B.problem, B.problem + 0.35)} />,
    );
    if (t > SC.hookEnd - 0.2) {
      const k = window01(t, B.problem - 0.05, SC.sectionIn, 0.25, 0.2);
      nodes.push(
        <div key="prob" dir="rtl" style={{ position: "absolute", top: 230, width: 1080, textAlign: "center", opacity: k, fontFamily: arabicDisplay, fontWeight: 800, fontSize: 92, color: C.ivory, letterSpacing: 0, textShadow: "0 6px 40px rgba(0,0,0,0.6)" }}>
          هون <span style={{ color: C.amber }}>المشكلة</span>
        </div>,
      );
    }
  }
  /* ---------- 2 · development in section ---------- */
  if (st.scene === "section") {
    const s6 = proj(st, toWorld("6", [0, 0.5, -0.05], STAGE6(st.age).rise));
    nodes.push(
      <Kicker key="k2" t={t} from={SC.sectionIn} to={SC.heroIn - 0.1} text="مقطع تشريحي · الفك السفلي لطفل" top={160} />,
      <AgeRuler key="ar" t={t} age={st.age} />,
    );
    for (const id of ["C", "D", "E"] as ToothId[]) {
      const p = proj(st, toWorld(id, [0, CROWN_H[id] - 0.05, -0.05]));
      nodes.push(<Pin key={`l${id}`} t={t} from={B.behind + 0.1 * ["C", "D", "E"].indexOf(id)} to={SC.heroIn - 0.15} at={p} text="لبني" color={C.ivory} up={70} size={24} />);
    }
    nodes.push(<Pin key="s6" t={t} from={B.molar} to={SC.heroIn - 0.15} at={s6} text="الضرس الدائم الأول" up={190} />);
    GERMS.forEach((g, i) => {
      const P = PLACES.find((p) => p.id === g.id)!;
      const c = Math.cos(P.rotY);
      const s = Math.sin(P.rotY);
      const lx = g.off[0];
      const lz = g.off[2] - 0.05;
      const w: V = [P.pos[0] + lx * c + lz * s, g.off[1] + 0.3 * g.s, P.pos[2] - lx * s + lz * c];
      const pg = proj(st, w);
      const pt = proj(st, toWorld(g.id, [0, -0.25, -0.05]));
      const k = ramp(t, B.without + 0.1 + 0.15 * i, B.without + 0.7 + 0.15 * i, out);
      const v = window01(t, B.without, SC.heroIn - 0.15, 0.2, 0.3);
      nodes.push(
        <svg key={`ar${i}`} width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: v }}>
          <line x1={pg[0]} y1={pg[1] - 30} x2={pg[0] + (pt[0] - pg[0]) * k} y2={pg[1] - 30 + (pt[1] - pg[1] + 30) * k} stroke={C.teal} strokeWidth={3} strokeDasharray="7 8" />
          {k > 0.95 ? <path d={`M${pt[0] - 10},${pt[1] + 14} L${pt[0]},${pt[1]} L${pt[0] + 10},${pt[1] + 14}`} fill="none" stroke={C.teal} strokeWidth={3} /> : null}
        </svg>,
      );
    });
    nodes.push(
      <Note key="n2" t={t} from={B.without + 0.3} to={SC.heroIn - 0.15} y={1330} color={C.teal} text={<span>تحت الأضراس اللبنية تتكوّن <b style={{ color: C.teal }}>الضواحك</b> التي ستحلّ محلّها… أما الضرس الأول فـ<b style={{ color: C.goldSoft }}>لا يحلّ محلّ أي سن لبني</b></span>} size={27} />,
    );
  }
  /* ---------- 3 · hero ---------- */
  if (st.scene === "molar" && t >= SC.heroIn && t < SC.macroIn) {
    nodes.push(
      <Kicker key="k3" t={t} from={SC.heroIn} to={SC.macroIn - 0.1} text="الضرس الدائم الأول" />,
      <Title key="t3" t={t} from={B.important - 0.2} to={SC.macroIn - 0.1} size={60} lines={["من أهم أسنان المضغ"]} />,
      <Lifeline key="ll" t={t} />,
    );
    // chewing load on the cusps
    const cusps: V[] = [[-0.25, 0.75, 0.22], [0.06, 0.72, 0.26], [-0.22, 0.79, -0.2], [0.2, 0.77, -0.22]];
    const v = window01(t, B.chew, B.accompany + 0.2, 0.2, 0.3);
    if (v > 0) {
      const pulse = 0.5 - 0.5 * Math.cos(((t - B.chew) * 2 * Math.PI) / 0.8);
      nodes.push(
        <svg key="chew" width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: v }}>
          {cusps.map((c, i) => {
            const [x, y] = proj(st, c, (st as { rotY: number }).rotY);
            const o = 26 * pulse;
            return (
              <g key={i}>
                <line x1={x} y1={y - 150 + o} x2={x} y2={y - 40 + o} stroke={C.gold} strokeWidth={5} strokeLinecap="round" />
                <path d={`M${x - 14},${y - 56 + o} L${x},${y - 30 + o} L${x + 14},${y - 56 + o} Z`} fill={C.gold} />
              </g>
            );
          })}
        </svg>,
      );
    }
  }
  /* ---------- 4 · fissures + plaque ---------- */
  if (st.scene === "molar" && t >= SC.macroIn && t < SC.cariesIn) {
    const k = ramp(t, B.fissures, B.fissures + 1.0, Easing.inOut(Easing.cubic));
    const v = window01(t, B.fissures - 0.05, SC.cariesIn - 0.1, 0.2, 0.3) * (1 - 0.7 * ramp(t, B.exposed - 0.2, B.exposed + 0.3));
    nodes.push(
      <Kicker key="k4" t={t} from={SC.macroIn} to={SC.cariesIn - 0.1} text="السطح الماضغ · تكبير" />,
      <svg key="fiss" width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: v }}>
        <defs>
          <filter id="gl" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="4" />
          </filter>
        </defs>
        {FISSURES.map((L, i) => {
          const pts = L.map((p) => proj(st, [p[0], p[1] + 0.012, p[2]] as V));
          const n = Math.max(2, Math.round(pts.length * k));
          const d = pts.slice(0, n).map((p, j) => `${j ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
          return (
            <g key={i}>
              <path d={d} fill="none" stroke={C.teal} strokeWidth={9} opacity={0.35} filter="url(#gl)" />
              <path d={d} fill="none" stroke={C.teal} strokeWidth={2.6} strokeLinecap="round" />
            </g>
          );
        })}
      </svg>,
      <Pin key="pf" t={t} from={B.grooves} to={B.exposed} at={proj(st, [PIT[0], PIT[1] + 0.012, PIT[2]])} text="شقوق وأخاديد عميقة" color={C.teal} up={330} />,
      <Pin key="pp" t={t} from={B.exposed + 0.1} to={SC.cariesIn - 0.1} at={proj(st, [FISSURES[0][2][0], FISSURES[0][2][1] + 0.015, FISSURES[0][2][2]])} text="تتراكم فيها البكتيريا (البلاك)" color={C.amber} up={330} />,
    );
  }
  /* ---------- 5 · caries section ---------- */
  if (st.scene === "caries") {
    const P = (p: V) => proj(st, p);
    nodes.push(
      <Kicker key="k5" t={t} from={SC.cariesIn} to={SC.sealIn - 0.1} text="مقطع عبر الشق · تسوّس الشقوق" />,
      <Pin key="en" t={t} from={SC.cariesIn + 0.3} to={SC.sealIn - 0.1} at={P([PIT[0] - 0.01, 0.58, -0.36])} text="المينا" color={C.ivory} up={90} size={24} />,
      <Pin key="de" t={t} from={SC.cariesIn + 0.45} to={SC.sealIn - 0.1} at={P([PIT[0] - 0.01, 0.3, 0.28])} text="العاج" color={C.ivory} up={210} size={24} />,
      <Pin key="pu" t={t} from={SC.cariesIn + 0.6} to={SC.sealIn - 0.1} at={P([PIT[0] - 0.01, 0.2, 0.0])} text="اللبّ" color={C.ivory} up={330} size={24} />,
      <Pin key="ca" t={t} from={22.2} to={SC.sealIn - 0.1} at={P([PIT[0] - 0.01, PIT[1] - 0.1, PIT[2]])} text="يبدأ التسوّس من عمق الشق" color={C.amber} up={420} />,
      <Note key="n5" t={t} from={B.clean} to={SC.sealIn - 0.1} y={1340} color={C.amber} text="شعيرات الفرشاة لا تصل دائماً إلى عمق الشق" />,
    );
  }
  /* ---------- 6 · sealant ---------- */
  if (st.scene === "molar" && t >= SC.sealIn && t < SC.archIn) {
    const pit = proj(st, [PIT[0], PIT[1] + 0.03, PIT[2]]);
    nodes.push(
      <Kicker key="k6" t={t} from={SC.sealIn} to={SC.archIn - 0.1} text="العلاج الوقائي" />,
      <Title key="t6" t={t} from={B.sealant - 0.15} to={SC.archIn - 0.1} size={60} lines={[<span key="a">الفيشر سيلانت <span style={{ fontFamily: sans, fontSize: 34, color: C.ivoryDim }}>Fissure Sealant</span></span>]} />,
      <Note key="steps" t={t} from={B.sealant} to={B.protect - 0.1} y={1330} color={C.teal} size={24} text="على سطح نظيف وجاف: تحضير السطح ← وضع المادة في الأخاديد ← تصليبها بالضوء" />,
      <Pin key="lay" t={t} from={B.protective} to={SC.archIn - 0.1} at={pit} text="طبقة واقية تُغلق الأخاديد" up={360} />,
    );
    // applicator tip delivering the resin at the central pit
    const ap = window01(t, 26.15, 28.0, 0.25, 0.3);
    if (ap > 0) {
      const sweep = ramp(t, 26.4, 27.9);
      const x = pit[0] + 60 * Math.sin(sweep * Math.PI * 2) * sweep;
      const y = pit[1] - 18;
      nodes.push(
        <svg key="app" width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: ap }}>
          <defs>
            <linearGradient id="nd" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stopColor="#c9d1d8" />
              <stop offset="1" stopColor="#7d8791" />
            </linearGradient>
          </defs>
          <path d={`M${x},${y} L${x + 150},${y - 420} L${x + 168},${y - 414} L${x + 8},${y + 4} Z`} fill="url(#nd)" />
          <rect x={x + 140} y={y - 720} width={56} height={310} rx={18} fill="#d8dde2" opacity={0.9} transform={`rotate(20 ${x + 168} ${y - 420})`} />
        </svg>,
      );
    }
    // blue curing light
    const bl = window01(t, 27.75, 29.15, 0.15, 0.25);
    if (bl > 0) {
      nodes.push(
        <svg key="cure" width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: bl, mixBlendMode: "screen" }}>
          <defs>
            <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor={C.blue} stopOpacity={0.05} />
              <stop offset="1" stopColor={C.blue} stopOpacity={0.45} />
            </linearGradient>
          </defs>
          <path d={`M${pit[0] - 70},0 L${pit[0] + 70},0 L${pit[0] + 330},${pit[1] + 60} L${pit[0] - 330},${pit[1] + 60} Z`} fill="url(#beam)" />
        </svg>,
        <Pin key="pb" t={t} from={B.layer} to={29.1} at={[pit[0] + 230, pit[1] + 20]} text="تصليب بالضوء الأزرق" color={C.blue} up={200} size={26} />,
      );
    }
    // protective sheen + plaque particles bouncing off
    const sh = window01(t, B.protect, B.protect + 0.9, 0.1, 0.3);
    if (sh > 0) {
      const x = -200 + 1480 * ramp(t, B.protect, B.protect + 0.9);
      nodes.push(<div key="sh" style={{ position: "absolute", inset: 0, opacity: sh * 0.6, background: `linear-gradient(105deg, rgba(0,0,0,0) ${x - 160}px, rgba(242,215,150,0.35) ${x}px, rgba(0,0,0,0) ${x + 160}px)`, mixBlendMode: "screen" }} />);
    }
    const pb = window01(t, B.caries2 - 0.25, SC.archIn - 0.05, 0.15, 0.25);
    if (pb > 0) {
      nodes.push(
        <svg key="pbz" width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: pb }}>
          {Array.from({ length: 9 }, (_, i) => {
            const s = Math.max(0, t - (B.caries2 - 0.25) - i * 0.05);
            const fall = Math.min(s / 0.35, 1);
            const bounce = s > 0.35 ? (s - 0.35) / 0.6 : 0;
            const x0 = pit[0] - 220 + i * 55;
            const yHit = pit[1] - 30 + (i % 3) * 18;
            const y = fall < 1 ? yHit - 300 * (1 - fall) : yHit - 160 * Math.sin(Math.min(1, bounce) * Math.PI * 0.6) - 0 * bounce;
            const x = x0 + (i - 4) * 50 * bounce;
            return <circle key={i} cx={x} cy={y} r={6 + (i % 3)} fill={C.amber} opacity={0.85 * (1 - Math.min(1, bounce))} />;
          })}
        </svg>,
      );
    }
  }
  /* ---------- 7 · count from the midline ---------- */
  if (st.scene === "arch" && t >= SC.archIn) {
    nodes.push(<Kicker key="k7" t={t} from={SC.archIn} to={SC.finalIn - 0.1} text="كيف تعرفه؟" />);
    const ids: ToothId[] = ["A", "B", "C", "D", "E"];
    ids.forEach((id, i) => {
      const p = proj(st, topOf(id, CROWN_H[id] + 0.05));
      const from = 31.75 + i * 0.32;
      const k = ramp(t, from, from + 0.3, Easing.out(Easing.back(1.8)));
      const v = window01(t, from, SC.finalIn - 0.1, 0.05, 0.3);
      nodes.push(
        <div key={`n${id}`} style={{ position: "absolute", left: p[0] - 26, top: p[1] - 80, width: 52, height: 52, borderRadius: 26, background: "rgba(6,12,24,0.7)", border: `2px solid ${C.ivory}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: arabic, fontWeight: 700, fontSize: 28, color: C.ivory, opacity: v, transform: `scale(${k})` }}>
          {AR(i + 1)}
        </div>,
      );
    });
    const p6 = proj(st, top6(st.age));
    const k6 = ramp(t, B.age6b, B.age6b + 0.35, Easing.out(Easing.back(1.8)));
    const v6 = window01(t, B.age6b, SC.finalIn - 0.1, 0.05, 0.3);
    nodes.push(
      <div key="n6" style={{ position: "absolute", left: p6[0] - 34, top: p6[1] - 96, width: 68, height: 68, borderRadius: 34, background: C.gold, boxShadow: "0 0 30px rgba(217,179,108,0.7)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: arabic, fontWeight: 700, fontSize: 38, color: C.navy, opacity: v6, transform: `scale(${k6})` }}>
        ٦
      </div>,
      <Title key="t7" t={t} from={B.newMolar} to={SC.finalIn - 0.1} size={52} lines={["عُدّ من منتصف الفك:", <span key="b">السن <span style={{ color: C.goldSoft }}>السادس</span> = ضرس دائم</span>]} />,
      <Pin key="pq7" t={t} from={B.dont} to={SC.finalIn - 0.1} at={[p6[0], p6[1] - 110]} text="«لبني ورح يتبدّل»؟" color={C.ivoryDim} up={100} size={26} dashed strike={ramp(t, B.assume + 0.1, B.assume + 0.5)} />,
    );
  }
  /* ---------- 8 · closing ---------- */
  if (st.scene === "molar" && t >= SC.finalIn) {
    const a = ramp(t, B.info - 0.1, B.info + 0.5, out);
    const b2 = ramp(t, B.keep - 0.1, B.keep + 0.5, out);
    const v = 1 - ramp(t, OUTRO_START - 0.1, OUTRO_START + 0.3);
    nodes.push(
      <div key="fin" dir="rtl" style={{ position: "absolute", top: 230, width: 1080, textAlign: "center", opacity: v }}>
        <div style={{ fontFamily: arabic, fontWeight: 500, fontSize: 40, color: C.ivoryDim, opacity: a, transform: `translateY(${(1 - a) * 16}px)` }}>معلومة بسيطة…</div>
        <div style={{ marginTop: 14, fontFamily: arabicDisplay, fontWeight: 800, fontSize: 64, lineHeight: 1.5, color: C.ivory, opacity: b2, transform: `translateY(${(1 - b2) * 16}px)` }}>
          تحافظ على سنّ دائم
          <br />
          <span style={{ color: C.goldSoft }}>مدى الحياة</span>
        </div>
        <div style={{ margin: "18px auto 0", width: 380 * ramp(t, B.permanent, B.permanent + 0.6, out), height: 2, background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)` }} />
      </div>,
    );
  }
  return <>{nodes}</>;
};
