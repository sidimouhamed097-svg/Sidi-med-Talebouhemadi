import React from "react";
import { AbsoluteFill, Audio, Easing, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../fonts";
import { LightSweep } from "../../components/LightSweep";
import { VIEW_H, VIEW_W } from "./geometry";
import { ACCENT, Brand, H, Headline, Label, project, Subtitles, W, WORLD_L, WORLD_T, worldTransform } from "./Hud";
import { Instruments } from "./Instruments";
import { camera, FPS, ramp, T, toothState, window01 } from "./timeline";
import { Tooth } from "./Tooth";
import { makeClock, NarrationId, NARRATIONS } from "./narration";
import { DtSidiOutro } from "../../components/brand/DtSidiOutro";


/* ------------------------------ sound design ------------------------------ */
// [time (s), file, volume]. All effects sit well under the narration.
const SFX: [number, string, number][] = [
  [0.0, "impact", 0.3],
  [0.0, "whoosh", 0.22],
  [0.15, "warning", 0.14],
  [2.3, "drill", 0.1],
  [3.3, "drill", 0.09],
  [4.4, "whoosh", 0.26],
  [5.95, "tick", 0.16],
  [6.35, "tick", 0.16],
  [6.75, "tick", 0.16],
  [7.8, "tick", 0.16],
  [8.45, "drill", 0.1],
  [9.55, "drill", 0.1],
  [10.42, "impact", 0.4],
  [10.5, "warning", 0.16],
  [11.15, "rewind", 0.16],
  [12.5, "scrape", 0.2],
  [13.45, "scrape", 0.18],
  [13.6, "tick", 0.15],
  [14.3, "scrape", 0.17],
  [14.55, "tick", 0.15],
  [15.2, "scrape", 0.15],
  [17.12, "fill", 0.22],
  [17.25, "tick", 0.14],
  [18.85, "cure", 0.18],
  [19.2, "tick", 0.14],
  [20.1, "whoosh", 0.18],
  [20.4, "tick", 0.14],
  [23.36, "whoosh", 0.24],
  [24.45, "tick", 0.14],
  [25.25, "tick", 0.14],
  [27.8, "impact", 0.32],
  [28.9, "tick", 0.14],
  [29.3, "tick", 0.14],
  [29.7, "tick", 0.14],
  [30.78, "whoosh", 0.2],
  [32.1, "tick", 0.15],
  [34.8, "tick", 0.15],
  [37.9, "chime", 0.34],
  [37.9, "whoosh", 0.2],
];

/* ------------------------------ background ------------------------------ */

const Backdrop: React.FC<{ t: number; danger: number; clinical: number; vital: number }> = ({ t, danger, clinical, vital }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(120% 80% at 50% 42%, #13223a 0%, #0a1322 45%, #03060b 100%)" }} />
    <AbsoluteFill style={{ background: "radial-gradient(70% 45% at 50% 55%, rgba(255,40,60,0.55), transparent 70%)", opacity: danger }} />
    <AbsoluteFill style={{ background: "radial-gradient(70% 45% at 50% 40%, rgba(40,210,200,0.25), transparent 70%)", opacity: clinical }} />
    <AbsoluteFill style={{ background: "radial-gradient(60% 40% at 50% 60%, rgba(255,150,170,0.25), transparent 70%)", opacity: vital }} />
    {/* slow volumetric light beams */}
    <AbsoluteFill style={{ opacity: 0.18 }}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            top: -300,
            left: 140 + i * 300 + Math.sin(t * 0.3 + i) * 60,
            width: 160,
            height: 2600,
            transform: `rotate(${18 + i * 4}deg)`,
            background: "linear-gradient(90deg, transparent, rgba(160,210,255,0.35), transparent)",
            filter: "blur(30px)",
          }}
        />
      ))}
    </AbsoluteFill>
    {/* a few soft depth motes */}
    {Array.from({ length: 12 }, (_, i) => {
      const x = random(`dx${i}`) * W;
      const y = ((random(`dy${i}`) * H - t * (12 + i * 2)) % H + H) % H;
      const r = 3 + random(`dr${i}`) * 7;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: x,
            top: y,
            width: r * 2,
            height: r * 2,
            borderRadius: "50%",
            background: "rgba(190,225,255,0.5)",
            filter: `blur(${2 + (i % 3) * 2}px)`,
            opacity: 0.25 + 0.2 * Math.sin(t + i),
          }}
        />
      );
    })}
  </AbsoluteFill>
);

/* ------------------------------ info cards ------------------------------ */

const Glass: React.CSSProperties = {
  background: "linear-gradient(160deg, rgba(20,32,52,0.86), rgba(8,14,24,0.86))",
  border: "1.5px solid rgba(255,255,255,0.16)",
  borderRadius: 34,
  boxShadow: "0 30px 80px rgba(0,0,0,0.55)",
};

const ActivityMeter: React.FC<{ t: number; activity: number }> = ({ t, activity }) => {
  const v = window01(t, T.cutFood + 0.3, T.preserve - 0.1, 0.4, 0.4);
  if (v <= 0) return null;
  const hue = activity > 0.5 ? ACCENT.violet : "#9aa6b8";
  return (
    <div style={{ position: "absolute", top: 400, left: 0, width: W, display: "flex", justifyContent: "center", opacity: v }}>
      <div style={{ ...Glass, borderRadius: 26, padding: "16px 28px", display: "flex", alignItems: "center", gap: 22, direction: "rtl" }}>
        <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 32, color: "#fff" }}>نشاط البكتيريا</div>
        <div style={{ width: 300, height: 16, borderRadius: 8, background: "rgba(255,255,255,0.12)", overflow: "hidden", direction: "ltr" }}>
          <div style={{ width: `${activity * 100}%`, height: "100%", borderRadius: 8, background: `linear-gradient(90deg, ${hue}, #ff7ad9)`, boxShadow: `0 0 18px ${hue}` }} />
        </div>
        <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 30, color: hue, width: 34 }}>{activity > 0.5 ? "▲" : "▼"}</div>
      </div>
    </div>
  );
};

const CautionCard: React.FC<{ t: number }> = ({ t }) => {
  const v = window01(t, T.notAll - 0.45, T.success - 0.05, 0.45, 0.4);
  if (v <= 0) return null;
  const rows = [
    { ar: "العصب حيّ", en: "Vital pulp" },
    { ar: "بدون ألم مستمر أو التهاب غير عكوس", en: "No irreversible pulpitis" },
    { ar: "تشخيص سريري وشعاعي دقيق", en: "Clinical + radiographic exam" },
  ];
  const enter = ramp(t, T.notAll - 0.45, T.notAll + 0.15, Easing.out(Easing.cubic));
  return (
    <div style={{ position: "absolute", top: 760, left: 70, width: W - 140, opacity: v, transform: `translateY(${(1 - enter) * 80}px) scale(${0.94 + 0.06 * enter})` }}>
      <div style={{ ...Glass, padding: "34px 40px", border: `2px solid ${ACCENT.amber}88` }}>
        <div style={{ direction: "rtl", fontFamily: arabicDisplay, fontWeight: 800, fontSize: 46, color: ACCENT.amber, marginBottom: 18, lineHeight: 1.5 }}>
          مناسبة فقط إذا:
        </div>
        {rows.map((r, i) => {
          const k = ramp(t, T.notAll + 0.1 + i * 0.4, T.notAll + 0.5 + i * 0.4, Easing.out(Easing.back(1.5)));
          return (
            <div key={i} style={{ display: "flex", direction: "rtl", alignItems: "center", gap: 20, margin: "14px 0", opacity: k, transform: `translateX(${(1 - k) * -60}px)` }}>
              <div style={{ width: 52, height: 52, borderRadius: 26, background: `${ACCENT.green}26`, border: `2px solid ${ACCENT.green}`, color: ACCENT.green, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: sans, fontWeight: 700, fontSize: 30, flexShrink: 0 }}>
                ✓
              </div>
              <div>
                <div style={{ direction: "rtl", fontFamily: arabic, fontWeight: 700, fontSize: 36, color: "#fff", lineHeight: 1.4 }}>{r.ar}</div>
                <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, color: "rgba(255,255,255,0.6)", textAlign: "right" }}>{r.en}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const VerdictCard: React.FC<{ t: number }> = ({ t }) => {
  const v = window01(t, T.notAmount - 0.1, T.end + 0.1, 0.45, 0.4);
  if (v <= 0) return null;
  const r1 = ramp(t, T.notAmount, T.notAmount + 0.5, Easing.out(Easing.back(1.4)));
  const strike = ramp(t, 33.6, 34.3);
  const r2 = ramp(t, T.butPreserve, T.butPreserve + 0.55, Easing.out(Easing.back(1.4)));
  const glow = ramp(t, T.best, T.best + 0.5);
  return (
    <div style={{ position: "absolute", top: 1100, left: 90, width: W - 180, opacity: v, display: "flex", flexDirection: "column", gap: 22 }}>
      <div style={{ ...Glass, padding: "22px 34px", display: "flex", direction: "rtl", alignItems: "center", gap: 22, opacity: r1 * (1 - 0.45 * strike), transform: `scale(${0.85 + 0.15 * r1})` }}>
        <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: ACCENT.red }}>✕</div>
        <div style={{ position: "relative", direction: "rtl", fontFamily: arabic, fontWeight: 700, fontSize: 40, color: "#fff" }}>
          كمية التسوس المُزالة
          <div style={{ position: "absolute", right: 0, top: "52%", height: 5, width: `${strike * 100}%`, background: ACCENT.red, borderRadius: 3 }} />
        </div>
      </div>
      <div
        style={{
          ...Glass,
          padding: "22px 34px",
          display: "flex",
          direction: "rtl",
          alignItems: "center",
          gap: 22,
          opacity: r2,
          transform: `scale(${0.85 + 0.15 * r2 + 0.04 * glow})`,
          border: `2px solid ${ACCENT.gold}`,
          boxShadow: `0 0 ${30 + 40 * glow}px ${ACCENT.gold}66`,
        }}
      >
        <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: ACCENT.green }}>✓</div>
        <div style={{ direction: "rtl", fontFamily: arabic, fontWeight: 700, fontSize: 40, color: ACCENT.gold }}>الحفاظ على السن</div>
      </div>
    </div>
  );
};

/* ------------------------------ end card ------------------------------ */

const Icon: React.FC<{ kind: "save" | "share" | "follow"; c: string }> = ({ kind, c }) => (
  <svg width={64} height={64} viewBox="0 0 64 64">
    {kind === "save" ? <path d="M18 10h28v44L32 44 18 54Z" fill="none" stroke={c} strokeWidth={5} strokeLinejoin="round" /> : null}
    {kind === "share" ? <path d="M12 32 54 12 42 54 32 36Z M32 36 54 12" fill="none" stroke={c} strokeWidth={5} strokeLinejoin="round" /> : null}
    {kind === "follow" ? (
      <g fill="none" stroke={c} strokeWidth={5} strokeLinecap="round">
        <circle cx={26} cy={22} r={10} />
        <path d="M8 54c2-12 10-18 18-18s16 6 18 18" />
        <path d="M50 20v16M42 28h16" />
      </g>
    ) : null}
  </svg>
);

const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const v = ramp(t, T.end, T.end + 0.4);
  if (v <= 0) return null;
  const name = ramp(t, T.end + 0.05, T.end + 0.7, Easing.out(Easing.cubic));
  const shine = ramp(t, T.end + 0.4, T.end + 1.4);
  const items: { ar: string; k: "save" | "share" | "follow" }[] = [
    { ar: "احفظ", k: "save" },
    { ar: "شارك", k: "share" },
    { ar: "تابع", k: "follow" },
  ];
  return (
    <AbsoluteFill style={{ opacity: v }}>
      <AbsoluteFill style={{ background: "radial-gradient(80% 50% at 50% 50%, rgba(10,20,36,0.82), rgba(2,4,8,0.96))" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "relative", marginTop: -120 }}>
          <div
            style={{
              fontFamily: serif,
              fontWeight: 700,
              fontSize: 168,
              color: "#fff",
              letterSpacing: 4 * (1 - name) + 2,
              opacity: name,
              transform: `translateY(${(1 - name) * 40}px)`,
              filter: `blur(${(1 - name) * 12}px)`,
              textShadow: "0 10px 60px rgba(143,216,255,0.35)",
              direction: "ltr",
              backgroundImage: `linear-gradient(100deg, #ffffff 0%, #ffffff ${shine * 100 - 12}%, #bfe8ff ${shine * 100}%, #ffffff ${shine * 100 + 12}%)`,
              WebkitBackgroundClip: "text",
              backgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            Dt Sidi
          </div>
          <div style={{ height: 3, width: `${name * 100}%`, margin: "6px auto 0", background: "linear-gradient(90deg, transparent, #8fd8ff, transparent)" }} />
        </div>
        <div style={{ display: "flex", direction: "rtl", alignItems: "center", gap: 26, marginTop: 70 }}>
          {items.map((it, i) => {
            const k = ramp(t, T.end + 0.55 + i * 0.22, T.end + 0.95 + i * 0.22, Easing.out(Easing.back(1.7)));
            return (
              <React.Fragment key={it.k}>
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 12, opacity: k, transform: `translateY(${(1 - k) * 40}px) scale(${0.7 + 0.3 * k})` }}>
                  <Icon kind={it.k} c={ACCENT.ice} />
                  <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 62, color: "#fff", lineHeight: 1.4 }}>{it.ar}</div>
                </div>
                {i < items.length - 1 ? <div style={{ fontFamily: sans, fontSize: 56, color: "rgba(255,255,255,0.4)", opacity: k, marginTop: 70 }}>—</div> : null}
              </React.Fragment>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------------ composition ------------------------------ */

export const DentalEp01: React.FC<{ narration: NarrationId }> = ({ narration }) => {
  const frame = useCurrentFrame();
  const n = NARRATIONS[narration];
  const clock = React.useMemo(() => makeClock(n), [n]);
  const tn = frame / FPS; // narration clock
  const t = clock.toStory(tn); // story clock: all visuals are authored on it
  const at = (story: number) => Math.round(clock.toNarration(story) * FPS);
  const s = toothState(t);
  const cam = camera(t);
  const clinical = ramp(t, T.therefore, T.someCases) * (1 - ramp(t, T.preserve, T.vitality));
  const endHide = ramp(t, T.end, T.end + 0.35);
  // With the branding outro, the corner brand hands over to it as it enters.
  const brandHide = n.outro ? ramp(tn, n.outro.start, n.outro.start + 0.35) : endHide;
  // Once the outro is opaque the episode underneath is hidden: skip drawing it.
  const covered = n.outro ? tn > n.outro.start + 0.6 : false;
  const worldDim = 1 - 0.55 * window01(t, T.caution + 0.2, T.success, 0.5, 0.5) - 0.35 * ramp(t, T.notAmount - 0.2, T.notAmount + 0.4);
  const flash = Math.max(0, 1 - t / 0.25) * 0.5 + Math.max(0, 1 - Math.abs(t - 10.5) / 0.15) * 0.35;

  return (
    <AbsoluteFill style={{ backgroundColor: "#03060b", overflow: "hidden" }}>
      {covered ? null : (
      <>
      <AbsoluteFill style={{ transform: `translate(${-cam.tiltY * 9 - (cam.fx - 500) * 0.4}px, ${cam.tiltX * 9 - (cam.fy - 600) * 0.12}px) scale(${1.08 + (cam.z - 1) * 0.03})` }}>
        <Backdrop t={t} danger={s.danger} clinical={clinical} vital={s.vital * (1 - ramp(t, T.caution, T.caution + 0.5))} />
      </AbsoluteFill>

      {/* 2.5D world. Depth comes from parallax (backdrop moves against the camera);
          a CSS 3D tilt was tried but Chrome rasterises it before the zoom and softens close-ups. */}
      <AbsoluteFill>
        <AbsoluteFill
          style={{
            // only filter when it does something: a filtered layer is rasterised before
            // the camera zoom and would soften close-ups
            filter: s.rewind > 0.001 || worldDim < 0.999 ? `saturate(${1 - 0.75 * s.rewind}) blur(${s.rewind * 3}px) brightness(${worldDim})` : undefined,
          }}
        >
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: worldTransform(cam) }}>
            <div style={{ position: "absolute", left: WORLD_L, top: WORLD_T, width: VIEW_W, height: VIEW_H }}>
              <Tooth s={s} t={t} />
              <svg width={VIEW_W} height={VIEW_H} viewBox={`0 0 ${VIEW_W} ${VIEW_H}`} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
                <Instruments s={s} t={t} />
              </svg>
            </div>
          </div>
          {/* rewind chromatic ghost */}
          {s.rewind > 0.01 ? (
            <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(255,255,255,0.05) 0 2px, transparent 2px 7px)", opacity: s.rewind }} />
          ) : null}

          {/* ---------- anatomical labels (screen space, follow the camera) ---------- */}
          <Label t={t} cam={cam} from={5.9} to={8.35} at={[262, 300]} dx={-120} dy={-150} ar="المينا" en="Enamel" color={ACCENT.ice} />
          <Label t={t} cam={cam} from={6.3} to={8.35} at={[300, 620]} dx={-150} dy={150} ar="العاج" en="Dentin" color={ACCENT.gold} />
          <Label t={t} cam={cam} from={6.7} to={8.35} at={[575, 320]} dx={190} dy={-170} ar="تسوس عميق" en="Deep caries" color={ACCENT.amber} />
          <Label t={t} cam={cam} from={7.76} to={8.35} at={[560, 640]} dx={170} dy={180} ar="العصب (اللب)" en="Pulp" color={ACCENT.red} />
          <Label t={t} cam={cam} from={10.45} to={11.3} at={[500, 530]} dx={170} dy={170} ar="انكشاف العصب" en="Pulp exposure" color={ACCENT.red} />
          <Label t={t} cam={cam} from={13.6} to={14.9} at={[642, 338]} dx={110} dy={-190} ar="أطراف نظيفة" en="Clean periphery" color={ACCENT.teal} />
          <Label t={t} cam={cam} from={14.55} to={16.95} at={[530, 468]} dx={120} dy={190} ar="طبقة تُترك عن قصد" en="Affected dentin left" color={ACCENT.gold} />
          <Label t={t} cam={cam} from={17.25} to={18.75} at={[540, 438]} dx={150} dy={200} ar="قاعدة واقية" en="Protective liner" color={ACCENT.teal} />
          <Label t={t} cam={cam} from={19.2} to={20.05} at={[560, 300]} dx={140} dy={-200} ar="حشوة محكمة" en="Bonded seal" color={ACCENT.ice} />
          <Label t={t} cam={cam} from={20.4} to={23.1} at={[475, 470]} dx={-170} dy={190} ar="بكتيريا محبوسة" en="Sealed-in bacteria" color={ACCENT.violet} />
          <Label t={t} cam={cam} from={20.9} to={22.0} at={[520, 160]} dx={160} dy={-150} ar="سكريات" en="Nutrients blocked" color={ACCENT.gold} />
          <Label t={t} cam={cam} from={24.45} to={27.3} at={[525, 522]} dx={190} dy={-150} ar="عاج ثالثي" en="Tertiary dentin" color={ACCENT.gold} />
          <Label t={t} cam={cam} from={25.25} to={27.6} at={[640, 1080]} dx={140} dy={150} ar="علاج عصب" en="Root canal avoided" color={ACCENT.red} strike />
        </AbsoluteFill>
      </AbsoluteFill>

      {/* legibility scrims for headline (top) and subtitles (bottom) */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,6,11,0.82) 0%, rgba(3,6,11,0.35) 22%, transparent 32%, transparent 70%, rgba(3,6,11,0.55) 84%, rgba(3,6,11,0.8) 100%)" }} />
      {/* colour grade & lens */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.78) 100%)" }} />
      <AbsoluteFill style={{ boxShadow: `inset 0 0 ${160 + 60 * Math.sin(t * 7)}px rgba(255,30,50,${0.55 * s.danger})` }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "overlay" }} />
      <LightSweep start={at(4.5)} duration={26} />
      <LightSweep start={at(11.45)} duration={24} />
      <LightSweep start={at(23.3)} duration={26} />
      <LightSweep start={at(30.7)} duration={26} />

      {/* ---------- typography ---------- */}
      <Headline t={t} from={-0.3} to={4.95} text="ترك التسوس… عن قصد؟!" chip="Deep caries · Selective removal" accent={ACCENT.red} size={70} />
      <Headline t={t} from={5.84} to={8.3} text="تسوس عميق" chip="Close to the pulp" accent={ACCENT.amber} />
      <Headline t={t} from={8.39} to={11.4} text="إزالة كاملة؟" chip="⚠ Risk of pulp exposure" accent={ACCENT.red} />
      <Headline t={t} from={11.9} to={16.95} text="الإزالة الانتقائية" chip="Selective caries removal" accent={ACCENT.teal} />
      <Headline t={t} from={17.11} to={20.0} text="إغلاق محكم" chip="Sealed restoration" accent={ACCENT.ice} />
      <Headline t={t} from={20.11} to={23.2} text="البكتيريا بلا غذاء" accent={ACCENT.violet} />
      <Headline t={t} from={23.36} to={27.55} text="العصب يبقى حيّاً" chip="Vital pulp preserved" accent={ACCENT.green} />
      <Headline t={t} from={27.8} to={30.65} text="بس انتبه!" chip="Case selection" accent={ACCENT.amber} />
      <Headline t={t} from={30.78} to={37.8} text="المعيار الحقيقي للنجاح" chip="Minimally invasive dentistry" accent={ACCENT.gold} size={70} />

      <ActivityMeter t={t} activity={s.activity} />
      <CautionCard t={t} />
      <VerdictCard t={t} />
      </>
      )}
      {n.outro ? (
        <Sequence from={Math.round(n.outro.start * FPS)} durationInFrames={Math.round(n.outro.seconds * FPS)} layout="none">
          <DtSidiOutro />
        </Sequence>
      ) : null}
      <Subtitles t={tn} lines={n.lines} hide={endHide} />
      {n.outro ? null : <EndCard t={t} />}
      {covered ? null : <Brand t={t} hide={brandHide} />}

      {/* ---------- audio: narration untouched, effects underneath ---------- */}
      <Audio src={staticFile(n.voice)} volume={1} />
      {/* the end card's cue is replaced by the outro's own sound */}
      {SFX.filter(([when]) => !(n.outro && when >= T.end)).map(([when, name, vol], i) => (
        <Sequence key={i} from={at(when)} layout="none">
          <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

// Exposed for QC tooling.
export const _project = project;
