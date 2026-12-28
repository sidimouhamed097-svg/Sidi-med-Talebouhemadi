import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { arabic, arabicDisplay, DtSidiOutro, ramp, sans, serif, window01 } from "../../studio";
import { Subtitles06 } from "./Subtitles06";
import { project } from "../../studio/cinema3d";
import { AR, C, Kicker, Note, out, Pin, Title } from "../../studio/hud3d";
import { A, V } from "./anchors06";
import { EP06_FRAMES, PLATE_FRAMES } from "./frames";
import { dipAt, low, SC, State, stateAt } from "./timeline06";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";

/**
 * Ep06 «الألم المُحال» (referred dental pain): Blender/Cycles plates of the licensed Dundee anatomy
 * (scripts/ep06) composited with typography pinned to the anatomy (same cameras, timeline06.ts),
 * travelling nerve signals, Arabic subtitles, the untouched voice and quiet procedural SFX.
 * Accuracy: pulpal pain is poorly localised and may be referred to another tooth of the same side,
 * including the opposite arch (convergence of V2/V3 afferents on the trigeminal nucleus); it rarely
 * crosses the midline. Diagnosis combines history (nature of the pain), examination, pulp sensibility
 * (cold) and percussion tests, and radiographs, never one of them alone.
 */
const FPS = 30;
const RED = "#ff5a4a";
const PAIN = "#ff7a66";

/* ------------------------------------------------ brand (Ep06: white «Dt Sidi», gold rule) */
const Brand06: React.FC<{ hide: number }> = ({ hide }) => (
  <div style={{ position: "absolute", left: 64, top: 76, opacity: 1 - hide }}>
    <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 50, color: "#ffffff", letterSpacing: 1.2, direction: "ltr", textShadow: "0 3px 18px rgba(0,0,0,0.5)" }}>Dt Sidi</div>
    <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 4 }}>
      <div style={{ width: 26, height: 1.5, background: C.gold }} />
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 4.5, color: C.goldSoft }}>DENTAL EDUCATION</div>
    </div>
  </div>
);

/* ------------------------------------------------ SFX (procedural, ≥ 17 dB under the voice) */
const SFX: [number, string, number][] = [
  [0.0, "ep05/rise", 0.1],
  [0.9, "ep02/heartbeat", 0.12],
  [B.still - 0.05, "ep02/heartbeat", 0.12],
  [SC.why - 0.08, "whoosh", 0.06],
  [B.notNec - 0.1, "ep05/glint", 0.05],
  [B.source, "tick", 0.05],
  [SC.nerves - 0.08, "whoosh", 0.06],
  [B.nervous + 0.2, "ep05/flow", 0.07],
  [B.cant + 0.15, "ep05/glint", 0.05],
  [B.precise, "tick", 0.04],
  [SC.teeth - 0.08, "whoosh", 0.05],
  [B.inflam, "tick", 0.05],
  [B.other, "tick", 0.04],
  [B.oppJaw, "tick", 0.05],
  [SC.title - 0.08, "whoosh", 0.05],
  [B.referred, "chime", 0.06],
  [SC.points - 0.08, "whoosh", 0.05],
  [B.points, "tick", 0.05],
  [SC.xray - 0.06, "ep05/section", 0.07],
  [SC.exam - 0.08, "whoosh", 0.05],
  [B.tests + 0.35, "ep05/glint", 0.05],
  [B.percussion + 0.15, "ep04/tap", 0.06],
  [B.percussion + 0.48, "ep04/tap", 0.06],
  [B.percussion + 0.81, "ep04/tap", 0.06],
  [B.link, "chime", 0.05],
  [SC.final - 0.08, "whoosh", 0.05],
  [B.which, "ep05/glint", 0.07],
];

/* ------------------------------------------------ helpers */
const P = (st: State, p: V) => project(st.cam, p);
const PL = (st: State, p: V) => project(st.cam, low(p, st.open));
/** point at u ∈ [0,1] along a nerve centre line */
const along = (path: V[], u: number): V => {
  const x = Math.min(1, Math.max(0, u)) * (path.length - 1);
  const i = Math.min(path.length - 2, Math.floor(x));
  const f = x - i;
  const a = path[i];
  const b = path[i + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
};
const Glow: React.FC<{ at: [number, number]; r: number; color: string; o: number }> = ({ at, r, color, o }) =>
  o <= 0.01 ? null : (
    <div
      style={{
        position: "absolute",
        left: at[0] - r,
        top: at[1] - r,
        width: 2 * r,
        height: 2 * r,
        borderRadius: "50%",
        opacity: o,
        background: `radial-gradient(circle, ${color} 0%, ${color}88 22%, ${color}00 70%)`,
        mixBlendMode: "screen",
      }}
    />
  );
/** the PERCEIVED site: a hollow, breathing ring (never a solid mark, never linked to the source) */
const Ring: React.FC<{ t: number; from: number; to: number; at: [number, number]; r?: number }> = ({ t, from, to, at, r = 46 }) => {
  const o = window01(t, from, to, 0.3, 0.25);
  if (o <= 0) return null;
  const ph = (t - from) * 1.25;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o }}>
      {[0, 0.5].map((d) => {
        const q = (ph + d) % 1;
        return <circle key={d} cx={at[0]} cy={at[1]} r={r * (0.7 + 0.8 * q)} fill="none" stroke={PAIN} strokeWidth={3.2 * (1 - q) + 0.6} opacity={(1 - q) * 0.9} />;
      })}
      <circle cx={at[0]} cy={at[1]} r={r * 0.62} fill="none" stroke={PAIN} strokeWidth={2.4} strokeDasharray="5 7" opacity={0.85} />
    </svg>
  );
};

/** a comet: bright head + fading tail along the projected path */
const Comet: React.FC<{ st: State; path: V[]; u: number; dir: 1 | -1; color: string; o: number; lower?: boolean }> = ({ st, path, u, dir, color, o, lower }) => {
  if (o <= 0.01 || u < -0.02 || u > 1.02) return null;
  const pr = (p: V) => (lower ? PL(st, p) : P(st, p));
  const pts = Array.from({ length: 10 }, (_, i) => pr(along(path, u - dir * i * 0.012)));
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o, mixBlendMode: "screen" }}>
        <polyline points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke={color} strokeWidth={10} strokeLinecap="round" opacity={0.45} />
        <polyline points={pts.slice(0, 5).map((p) => p.join(",")).join(" ")} fill="none" stroke="#fff6ea" strokeWidth={4} strokeLinecap="round" />
      </svg>
      <Glow at={pts[0]} r={46} color={color} o={o} />
    </>
  );
};

/* ------------------------------------------------ radiograph frame (illustrative) */
const XrayFrame: React.FC<{ t: number }> = ({ t }) => {
  const v = window01(t, SC.xray, SC.exam, 0.2, 0.25);
  if (v <= 0) return null;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: v }}>
      <div style={{ position: "absolute", left: 150, right: 150, top: 380, bottom: 520, border: "2px solid rgba(230,236,240,0.55)", borderRadius: 26, boxShadow: "inset 0 0 80px rgba(0,0,0,0.6)" }} />
      <div style={{ position: "absolute", left: 172, top: 396, width: 16, height: 16, borderRadius: 8, background: "rgba(230,236,240,0.7)" }} />
      <div dir="rtl" style={{ position: "absolute", right: 170, top: 398, fontFamily: arabic, fontWeight: 500, fontSize: 22, color: "rgba(230,236,240,0.8)", letterSpacing: 0.5 }}>
        محاكاة توضيحية
      </div>
    </div>
  );
};

/* ------------------------------------------------ test results (examination) */
const Results: React.FC<{ t: number }> = ({ t }) => {
  const from = B.link - 0.1;
  const to = SC.final - 0.1;
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  const row = (i: number, tooth: string, cold: React.ReactNode, perc: React.ReactNode, hot: boolean) => {
    const k = ramp(t, from + 0.15 * i, from + 0.15 * i + 0.45, out);
    return (
      <div key={tooth} style={{ display: "flex", alignItems: "center", gap: 0, opacity: k, transform: `translateX(${(1 - k) * -24}px)`, borderTop: i ? "1px solid rgba(243,236,223,0.14)" : undefined, padding: "12px 0" }}>
        <div style={{ width: 200, fontFamily: arabic, fontWeight: 700, fontSize: 32, color: hot ? C.goldSoft : C.ivory }}>{tooth}</div>
        <div style={{ width: 250, fontFamily: arabic, fontWeight: 500, fontSize: 27, color: C.ivory }}>{cold}</div>
        <div style={{ width: 230, fontFamily: arabic, fontWeight: 500, fontSize: 27, color: C.ivory }}>{perc}</div>
      </div>
    );
  };
  return (
    <div dir="rtl" style={{ position: "absolute", top: 1035, left: 110, width: 860, opacity: v }}>
      <div style={{ padding: "18px 34px 14px", borderRadius: 24, background: "rgba(6,12,24,0.74)", border: "1px solid rgba(226,194,127,0.3)", boxShadow: "0 18px 50px rgba(0,0,0,0.5)" }}>
        <div style={{ display: "flex", fontFamily: arabic, fontWeight: 500, fontSize: 22, color: C.ivoryDim, paddingBottom: 6 }}>
          <div style={{ width: 200 }}>السن</div>
          <div style={{ width: 250 }}>البرودة (حساسية اللب)</div>
          <div style={{ width: 230 }}>القرع</div>
        </div>
        {row(0, `${AR(26)}`, <span style={{ color: PAIN }}>ألم شديد يستمر</span>, <span style={{ color: PAIN }}>قد يكون مؤلماً</span>, true)}
        {row(1, `${AR(36)}`, <span style={{ color: C.ivoryDim }}>لا استجابة (معالَج)</span>, <span style={{ color: C.ivoryDim }}>طبيعي</span>, false)}
        <div style={{ opacity: ramp(t, B.nature, B.nature + 0.4), fontFamily: arabic, fontWeight: 500, fontSize: 25, color: C.ivory, paddingTop: 10, borderTop: "1px solid rgba(226,194,127,0.25)" }}>
          <span style={{ color: C.goldSoft }}>طبيعة الألم:</span> نابض، منتشر، صعب تحديد مكانه
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------ overlay (per scene) */
const Overlay: React.FC<{ t: number; st: State }> = ({ t, st }) => {
  const n: React.ReactNode[] = [];
  /* 1 · hook — works muted on frame 0 */
  if (t < SC.why) {
    const p36 = PL(st, A.c36);
    const gp = PL(st, [A.apex36[0] * 0.5 + A.c36[0] * 0.5, A.apex36[1] * 0.45 + A.c36[1] * 0.55, A.c36[2] + 0.05]);
    n.push(
      <Kicker key="k" t={t} from={-1} to={SC.why - 0.05} text="Dt Sidi · الحلقة ٠٦" top={168} />,
      <Title key="t" t={t} from={-1} to={SC.why - 0.05} top={214} size={74} lines={["العصب انعالج…", <span key="b">والألم <span style={{ color: RED }}>لسا موجود؟</span></span>]} />,
      // frame 0: where it hurts (hollow ring on 36) vs where it starts (the glowing pulp of 26)
      <Ring key="rf" t={t} from={-1} to={SC.treated - 0.1} at={PL(st, A.c36)} r={64} />,
      <Glow key="sf" at={P(st, A.pulp26)} r={60} color={RED} o={window01(t, -1, SC.treated - 0.1, 0.01, 0.3) * 0.6} />,
      <Pin key="pf" t={t} from={0.25} to={SC.treated - 0.15} at={PL(st, A.c36)} text={<span>هون <span style={{ color: PAIN }}>بتحس</span></span>} color={RED} up={-250} size={30} />,
      <Pin key="sf2" t={t} from={0.7} to={SC.dive + 0.85} at={P(st, A.pulp26)} text={<span>وهون <span style={{ color: C.goldSoft }}>المصدر</span></span>} up={250} size={30} />,
      <Pin key="gp" t={t} from={SC.treated + 0.15} to={SC.why - 0.1} at={gp} text="حشوة القنوات" color={C.ivory} up={120} size={27} />,
      <Ring key="r" t={t} from={SC.treated + 0.4} to={SC.why - 0.05} at={[p36[0], p36[1] - 40]} r={60} />,
      <Pin key="p" t={t} from={B.still - 0.05} to={SC.why - 0.05} at={[p36[0] + 60, p36[1] - 100]} text={<span style={{ color: PAIN }}>الألم هون</span>} color={RED} up={-260} size={28} />,
    );
  }
  /* 2 · why: the source is elsewhere */
  if (t >= SC.why && t < SC.nerves) {
    const p36 = PL(st, A.c36);
    n.push(
      <div key="why" dir="rtl" style={{ position: "absolute", top: 220, width: 1080, textAlign: "center", opacity: window01(t, B.why - 0.05, B.because, 0.2, 0.25), fontFamily: arabicDisplay, fontWeight: 800, fontSize: 120, color: C.ivory, textShadow: "0 6px 40px rgba(0,0,0,0.6)" }}>
        ليش<span style={{ color: C.goldSoft }}>؟</span>
      </div>,
      <Ring key="rr" t={t} from={B.feel - 0.1} to={SC.source + 0.1} at={p36} r={52} />,
      <Pin key="s" t={t} from={B.source - 0.05} to={SC.nerves - 0.1} at={P(st, A.pulp26)} text={<span>هون <span style={{ color: C.goldSoft }}>المصدر</span>: لبّ ملتهب</span>} up={-330} />,
    );
  }
  /* 3 · nervous system */
  if (t >= SC.nerves && t < SC.teeth) {
    const g = P(st, A.gang);
    const br = P(st, A.brain);
    const nv = ramp(t, SC.nerves, SC.nerves + 0.5);
    const up2 = ramp(t, B.nervous + 0.2, B.cant + 0.2);
    const r = ramp(t, B.cant + 0.15, B.cant + 0.75);
    const blur = ramp(t, B.precise - 0.5, B.precise + 0.1);
    n.push(
      <Kicker key="k" t={t} from={SC.nerves} to={SC.teeth - 0.1} text="العصب ثلاثي التوائم" />,
      <Title key="t" t={t} from={B.nervous - 0.05} to={SC.teeth - 0.1} size={60} lines={["فرعين… ونقطة التقاء وحدة"]} />,
      <Comet key="c2" st={st} path={A.path_v2} u={A.u26 + (1 - A.u26) * up2} dir={1} color={PAIN} o={up2 > 0 && up2 < 1 ? 1 : 0} />,
      <Comet key="cr" st={st} path={A.path_root} u={r} dir={1} color={C.goldSoft} o={r > 0 && r < 1 ? 1 : 0} />,
      <Glow key="g" at={g} r={70 + 30 * ramp(t, B.cant - 0.1, B.cant + 0.3)} color={C.teal} o={nv * (0.55 + 0.45 * ramp(t, B.cant - 0.1, B.cant + 0.3))} />,
      <Glow key="b" at={br} r={90} color={C.goldSoft} o={ramp(t, B.cant + 0.6, B.cant + 0.9)} />,
      <Pin key="pv2" t={t} from={B.nervous + 0.1} to={SC.teeth - 0.1} at={P(st, A.v2mid)} text="عصب الفك العلوي" color={C.teal} up={110} size={25} />,
      <Pin key="pv3" t={t} from={B.nervous + 0.3} to={SC.teeth - 0.1} at={P(st, A.v3mid)} text="عصب الفك السفلي" color={C.teal} up={-110} size={25} />,
      <Pin key="pb" t={t} from={B.cant + 0.6} to={SC.teeth - 0.1} at={br} text={<span>الدماغ: <span style={{ color: C.goldSoft }}>من وين؟</span></span>} up={120} size={28} />,
    );
    if (blur > 0) {
      for (let i = 0; i < 2; i++) {
        const path = i ? A.path_v3 : A.path_v2;
        n.push(<Glow key={`bl${i}`} at={P(st, along(path, 0.45))} r={130} color={PAIN} o={0.45 * blur} />);
      }
    }
  }
  /* 4 · one tooth inflamed, pain in another, even the opposite jaw */
  if (t >= SC.teeth && t < SC.title) {
    n.push(
      <Pin key="i" t={t} from={B.inflam} to={SC.title - 0.1} at={P(st, A.pulp26)} text={<span>الالتهاب <span style={{ color: C.goldSoft }}>هون</span></span>} up={150} />,
      <Ring key="r27" t={t} from={B.other - 0.1} to={B.oppJaw + 0.3} at={P(st, A.c27)} r={50} />,
      <Ring key="r36" t={t} from={B.oppJaw} to={SC.title - 0.1} at={PL(st, A.c36)} r={54} />,
      <Note key="n" t={t} from={B.oppJaw + 0.6} to={SC.title - 0.1} y={1340} color={C.teal} size={26} text="غالباً بنفس الجهة… ونادراً ما يعبر خط المنتصف" />,
    );
  }
  /* 5 · title: referred pain */
  if (t >= SC.title && t < SC.points) {
    const up = ramp(t, SC.title + 0.05, B.referred - 0.1);
    const asc = ramp(t, B.referred, B.referred + 0.8);
    n.push(
      // the signal from 26 arrives by V2; V2 and V3 share the same relay neurons; one pathway ascends
      <Comet key="c2" st={st} path={A.path_v2} u={0.55 + 0.45 * up} dir={1} color={PAIN} o={up > 0 && up < 1 ? 1 : 0} />,
      <Comet key="cr" st={st} path={A.path_root} u={asc} dir={1} color={C.goldSoft} o={asc > 0 && asc < 1 ? 1 : 0} />,
      <Glow key="g" at={P(st, A.gang)} r={80} color={C.teal} o={0.5 + 0.5 * ramp(t, B.referred - 0.25, B.referred)} />,
      <Glow key="b" at={P(st, A.brain)} r={90} color={C.goldSoft} o={ramp(t, B.referred + 0.6, B.referred + 0.9)} />,
      <Pin key="pc" t={t} from={SC.title + 0.3} to={B.referred + 0.8} at={P(st, A.gang)} text={<span>نفس <span style={{ color: C.goldSoft }}>الخلايا العصبية</span></span>} color={C.teal} up={140} size={26} />,
      <div key="ttl" dir="rtl" style={{ position: "absolute", top: 205, width: 1080, textAlign: "center", opacity: window01(t, B.phenom - 0.1, SC.points - 0.05, 0.3, 0.3) }}>
        <div style={{ fontFamily: arabic, fontWeight: 500, fontSize: 30, color: C.goldSoft, opacity: ramp(t, B.phenom - 0.1, B.phenom + 0.4) }}>الظاهرة اسمها</div>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 116, lineHeight: 1.25, color: C.ivory, opacity: ramp(t, B.referred - 0.1, B.referred + 0.35, out), transform: `scale(${0.94 + 0.06 * ramp(t, B.referred - 0.1, B.referred + 0.5, out)})`, textShadow: "0 8px 44px rgba(0,0,0,0.65)" }}>
          الألم <span style={{ color: C.goldSoft }}>المُحال</span>
        </div>
        <div dir="ltr" style={{ fontFamily: serif, fontStyle: "italic", fontSize: 38, color: C.ivoryDim, opacity: ramp(t, B.referred + 0.4, B.referred + 0.9) }}>Referred pain</div>
      </div>,
      <Note key="n" t={t} from={B.referred + 0.9} to={SC.points - 0.05} y={1330} size={26} text={<span>الإشارة طالعة من <b style={{ color: C.goldSoft }}>{AR(26)}</b>… والدماغ يحسّها بـ<b style={{ color: PAIN }}>{AR(36)}</b></span>} />,
    );
  }
  /* 6 · not only where the patient points */
  if (t >= SC.points && t < SC.xray) {
    const p = PL(st, A.c36);
    n.push(
      <Kicker key="k" t={t} from={SC.points} to={SC.xray - 0.1} text="قبل أي علاج" />,
      <Title key="t" t={t} from={B.soBefore} to={SC.xray - 0.1} size={62} lines={[<span key="a">مو <span style={{ color: C.goldSoft }}>بس</span> المكان</span>, "اللي بيشير عليه المريض"]} />,
      <Ring key="pr" t={t} from={B.points - 0.15} to={SC.xray - 0.1} at={p} r={62} />,
      <Note key="n" t={t} from={B.points + 0.3} to={SC.xray - 0.1} y={1340} color={RED} size={28} text={<span>مكان الألم <b style={{ color: PAIN }}>≠</b> مصدره دائماً</span>} />,
    );
  }
  /* 7 · nor the radiograph alone */
  if (t >= SC.xray && t < SC.exam) {
    n.push(
      <XrayFrame key="x" t={t} />,
      <Title key="t" t={t} from={B.xray - 0.2} to={SC.exam - 0.1} size={62} top={196} lines={[<span key="a">ولا الصورة <span style={{ color: C.goldSoft }}>لحالها</span></span>]} />,
      <Pin key="p" t={t} from={B.alone - 0.1} to={SC.exam - 0.1} at={P(st, A.c26)} text="قد يبدو طبيعياً بالصورة" color={C.ivory} up={-470} size={26} dashed />,
    );
  }
  /* 8 · examination */
  if (t >= SC.exam && t < SC.final) {
    const p26 = P(st, A.c26);
    n.push(
      <Kicker key="k" t={t} from={SC.exam} to={SC.final - 0.1} text="الفحص السريري" />,
      <Title key="t" t={t} from={B.examine - 0.1} to={B.link - 0.2} size={60} lines={["نفحص… ونختبر"]} />,
      <Pin key="c" t={t} from={B.tests + 0.3} to={B.percussion - 0.1} at={[p26[0] + 170, p26[1] + 20]} text={<span>اختبار <span style={{ color: "#9fd8ff" }}>البرودة</span></span>} color="#9fd8ff" up={-260} size={28} />,
      <Pin key="q" t={t} from={B.percussion + 0.1} to={B.link - 0.1} at={[p26[0] + 40, p26[1] + 320]} text="اختبار القرع" color={C.ivory} up={-150} size={28} />,
      <Results key="r" t={t} />,
    );
  }
  /* 9 · finale */
  if (t >= SC.final) {
    const p26 = P(st, A.c26);
    n.push(
      <Kicker key="k" t={t} from={B.key - 0.2} to={SC.end} text="أهم خطوة" />,
      <Title key="t" t={t} from={B.key - 0.1} to={B.most - 0.1} size={64} lines={[<span key="a"><span style={{ color: C.ivoryDim }}>مو بس</span> كيف تعالج…</span>]} />,
      <div key="f" dir="rtl" style={{ position: "absolute", top: 196, width: 1080, textAlign: "center", opacity: window01(t, B.most - 0.1, SC.end, 0.3, 0.2) }}>
        <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 60, color: C.ivory, opacity: ramp(t, B.most - 0.1, B.most + 0.4, out) }}>الأهم تعرف</div>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 124, lineHeight: 1.2, color: C.goldSoft, opacity: ramp(t, B.which - 0.1, B.which + 0.3, out), transform: `scale(${0.9 + 0.1 * ramp(t, B.which - 0.1, B.which + 0.5, out)})`, textShadow: "0 8px 44px rgba(0,0,0,0.6)" }}>
          أيّ سن؟
        </div>
      </div>,
      <Pin key="p" t={t} from={B.which + 0.15} to={SC.end} at={[p26[0], p26[1] - 60]} text="هذا السن بحاجة للعلاج" up={-330} size={30} />,
    );
  }
  return <>{n}</>;
};

export const DentalEp06: React.FC<{ plates?: boolean }> = ({ plates = true }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const st = stateAt(t);
  const hide = ramp(t, OUTRO_START, OUTRO_START + 0.35);
  const plate = plates && frame < PLATE_FRAMES ? staticFile(`episodes/ep06/frames/f${String(frame).padStart(4, "0")}.png`) : null;
  const plateFade = 1 - ramp(t, OUTRO_START, OUTRO_START + 0.45);
  const dip = dipAt(t);
  const xr = st && st.xray > 0.5;

  return (
    <AbsoluteFill style={{ background: C.navy }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 62% at 50% 50%, ${C.navy2} 0%, ${C.navy} 60%, #02060d 100%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 52%, rgba(217,179,108,0.07) 0%, rgba(217,179,108,0) 44%)" }} />
      {xr ? <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 50% at 50% 50%, #1a1d21 0%, #07080a 100%)" }} /> : null}

      {plate ? <Img src={plate} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, opacity: plateFade, filter: xr ? "grayscale(1) contrast(1.25) brightness(1.05)" : undefined }} /> : null}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(2,6,13,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,9,18,0.78) 0%, rgba(4,9,18,0) 24%, rgba(4,9,18,0) 72%, rgba(4,9,18,0.72) 100%)" }} />
      {dip > 0 ? <AbsoluteFill style={{ background: "#f6efe0", opacity: dip * 0.22, mixBlendMode: "screen" }} /> : null}
      {dip > 0 ? <AbsoluteFill style={{ background: C.navy, opacity: dip * 0.55 }} /> : null}

      {st ? <Overlay t={t} st={st} /> : null}

      <Subtitles06 t={t} lines={LINES} hide={hide} />
      <Brand06 hide={hide} />

      <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={EP06_FRAMES - Math.round(OUTRO_START * FPS)} layout="none">
        <DtSidiOutro sfxVolume={0.18} />
      </Sequence>
      <div dir="ltr" style={{ position: "absolute", bottom: 56, width: 1080, textAlign: "center", opacity: 0.5 * ramp(t, OUTRO_START + 1.6, OUTRO_START + 2.3), fontFamily: sans, fontSize: 15, lineHeight: 1.6, color: C.ivory, padding: "0 80px", boxSizing: "border-box" }}>
        3D tooth models: University of Dundee, School of Dentistry (CC BY 4.0) · skull: “Human Male Skull” by Ruslan Gadzhiev (CC BY) · nerve pathways: schematic
      </div>

      <Audio src={staticFile(VOICE)} volume={1} />
      {SFX.map(([when, name, vol], i) => (
        <Sequence key={i} from={Math.max(0, Math.round(when * FPS))} layout="none">
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
