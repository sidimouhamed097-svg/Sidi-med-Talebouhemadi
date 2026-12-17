import React from "react";
import { arabic, sans, smoothPath } from "../../studio";
import { Expr } from "./Character";
import { CastHand, CastHead, CastSleeve, CastTorso } from "./cast";
import type { Pose } from "../../characters/dtsidi";
import { Cam, H, mix, viewBox, W } from "./kit";

/* ---------------------------------------------------------------------------------------
 * NIGHT: overhead shot of the man lying in bed, moonlight through the window falling across
 * the pillow, an amber bedside clock. Drawn in screen-sized world units; the camera is the
 * SVG viewBox, so close-ups stay crisp.
 * ------------------------------------------------------------------------------------- */
export type NightState = {
  expr: Expr;
  throb: number; // 0..1 red pulse in the jaw
  hand: number; // 0..1 hand pressed to the jaw
  dawn: number; // 0 night → 1 sunrise (time-lapse)
  clock: string;
  sweat: number;
  breathe: number; // seconds, for idle motion
  pose?: Pose;
  rub?: number; // hand massaging the jaw (px offset along the jaw)
};

export const NightBed: React.FC<{ s: NightState; cam: Cam }> = ({ s, cam }) => {
  const d = s.dawn;
  const sheet = mix("#151d31", "#8a7a6c", d);
  const pillow = mix("#26324c", "#e9dccb", d);
  const duvet = mix("#1d2840", "#cbb9a4", d);
  const light = mix("#9cc0ff", "#ffc985", d);
  const hx = 540;
  const hy = 700 + Math.sin(s.breathe * 2.1) * 2;
  const chest = Math.sin(s.breathe * 2.1) * 6;
  return (
    <svg width={W} height={H} viewBox={viewBox(cam)} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="nbPillow" cx="0.5" cy="0.4" r="0.7">
          <stop offset="0%" stopColor={mix(pillow, "#ffffff", 0.12)} />
          <stop offset="100%" stopColor={mix(pillow, "#000000", 0.35)} />
        </radialGradient>
        <linearGradient id="nbDuvet" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={mix(duvet, "#ffffff", 0.08)} />
          <stop offset="100%" stopColor={mix(duvet, "#000000", 0.45)} />
        </linearGradient>
        <radialGradient id="nbThrob" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0%" stopColor="#ff3b3b" stopOpacity={0.85} />
          <stop offset="45%" stopColor="#ff2a2a" stopOpacity={0.35} />
          <stop offset="100%" stopColor="#ff2a2a" stopOpacity={0} />
        </radialGradient>
        <linearGradient id="nbLight" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor={light} stopOpacity={0.42 + 0.25 * d} />
          <stop offset="100%" stopColor={light} stopOpacity={0.05} />
        </linearGradient>
        <filter id="nbSoft" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={34} />
        </filter>
        <radialGradient id="nbClock" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0%" stopColor="#ffab3d" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#ffab3d" stopOpacity={0} />
        </radialGradient>
      </defs>

      {/* floor + bed */}
      <rect x={-600} y={-600} width={2400} height={3200} fill={mix("#070a12", "#3b2f27", d)} />
      <rect x={250} y={180} width={1200} height={2200} rx={40} fill={sheet} />
      {[0, 1, 2, 3].map((i) => (
        <path key={i} d={`M${300 + i * 40} ${1200 + i * 180} C${500} ${1150 + i * 170} ${760} ${1260 + i * 160} ${1100} ${1180 + i * 190}`} fill="none" stroke="#000" strokeOpacity={0.12} strokeWidth={10} />
      ))}
      {/* nightstand with clock, water glass and phone */}
      <rect x={-60} y={330} width={330} height={360} rx={18} fill={mix("#1c1512", "#6d4d36", d)} />
      <rect x={-48} y={342} width={306} height={336} rx={14} fill="none" stroke="#fff" strokeOpacity={0.05} strokeWidth={3} />
      <circle cx={125} cy={455} r={130} fill="url(#nbClock)" opacity={1 - 0.8 * d} />
      <rect x={40} y={420} width={170} height={74} rx={12} fill="#0b0b0d" />
      <text x={125} y={472} textAnchor="middle" fontFamily={sans} fontWeight={600} fontSize={44} fill={mix("#ffae42", "#ff9a3a", d)} style={{ letterSpacing: 2 }}>
        {s.clock}
      </text>
      <circle cx={30} cy={600} r={34} fill="#9fc6ff" opacity={0.18} />
      <circle cx={30} cy={600} r={34} fill="none" stroke="#cfe2ff" strokeOpacity={0.35} strokeWidth={3} />
      <rect x={140} y={560} width={70} height={110} rx={12} fill="#0d0f14" />

      {/* pillow */}
      <path d={smoothPath([[230, 460], [540, 400], [860, 460], [900, 700], [860, 900], [540, 950], [220, 900], [180, 700]])} fill="url(#nbPillow)" />
      <path d="M300 520 C420 560 470 520 520 470 M620 880 C700 860 760 880 820 840" fill="none" stroke="#000" strokeOpacity={0.15} strokeWidth={8} strokeLinecap="round" />

      {/* shoulders under the duvet */}
      <g transform={`translate(${hx} ${hy + 280}) scale(1.25)`}>
        <CastTorso night={1 - d} id="nbT" scene="night" />
      </g>
      {/* head */}
      <g transform={`translate(${hx} ${hy}) rotate(-6) scale(1.25)`}>
        <CastHead expr={s.expr} light={{ night: 1 - 0.85 * d, sweat: s.sweat }} pose={s.pose} id="nbH" scene="night" />
      </g>
      {/* duvet with a turned-down sheet that wraps the shoulders */}
      <path
        d={`M110 ${1100 + chest} C200 ${1040 + chest} 330 ${1030 + chest} 420 ${1060 + chest} C500 ${1080 + chest} 600 ${1078 + chest} 680 ${1056 + chest} C780 ${1030 + chest} 900 ${1040 + chest} 1010 ${1090 + chest} L1070 2400 L110 2400 Z`}
        fill={mix("#cfd6e6", "#f4ede2", d)}
        opacity={0.9}
      />
      <path
        d={`M110 ${1170 + chest} C220 ${1120 + chest} 330 ${1110 + chest} 430 ${1136 + chest} C520 ${1156 + chest} 620 ${1150 + chest} 700 ${1130 + chest} C800 ${1110 + chest} 920 ${1120 + chest} 1020 ${1166 + chest} L1070 2400 L110 2400 Z`}
        fill="url(#nbDuvet)"
      />
      <path d={`M110 ${1100 + chest} L110 ${1170 + chest}`} stroke="#000" strokeOpacity={0.2} strokeWidth={4} />
      {[0, 1, 2, 3].map((i) => (
        <path key={i} d={`M${230 + i * 200} ${1180 + chest} C${270 + i * 200} ${1350} ${210 + i * 215} ${1560} ${270 + i * 190} ${1950}`} fill="none" stroke="#000" strokeOpacity={0.14} strokeWidth={18} strokeLinecap="round" />
      ))}
      {[0, 1, 2].map((i) => (
        <path key={i} d={`M${320 + i * 220} ${1200 + chest} C${360 + i * 220} ${1380} ${300 + i * 230} ${1580} ${350 + i * 210} ${1940}`} fill="none" stroke="#fff" strokeOpacity={0.05} strokeWidth={12} strokeLinecap="round" />
      ))}
      {/* sleeve + hand on the jaw */}
      <g opacity={s.hand}>
        <CastSleeve from={[850, 1150 + chest]} to={[742 + (s.rub ?? 0) * 0.6, 936 - (s.rub ?? 0) * 0.4]} w0={64} w1={44} color={mix("#26304a", "#55657e", d)} scene="night" />
        <g transform={`translate(${728 + (s.rub ?? 0) * 0.6} ${930 - 6 * s.throb - (s.rub ?? 0) * 0.4}) rotate(-30) scale(1.08)`}>
          <CastHand night={1 - d} press={s.throb} id="nbHand" />
        </g>
      </g>
      {/* the pain lives here: a pulse in the right jaw, glowing through the hand */}
      <g transform={`translate(${hx} ${hy}) rotate(-6) scale(1.25)`} style={{ mixBlendMode: "screen" }}>
        <ellipse cx={118} cy={120} rx={120} ry={104} fill="url(#nbThrob)" opacity={0.25 + 0.75 * s.throb} />
        <ellipse cx={118} cy={120} rx={60} ry={52} fill="url(#nbThrob)" opacity={s.throb} />
      </g>
      {/* window light across the bed (moon → sunrise sweep): one soft patch with faint mullion shadows */}
      <g filter="url(#nbSoft)" opacity={0.55 + 0.25 * d}>
        <g transform={`translate(${-60 + 280 * d} ${-40 + 140 * d}) skewX(${-20 + 10 * d})`}>
          <rect x={140} y={240} width={640} height={1040} rx={60} fill={light} opacity={0.16} />
          <rect x={445} y={240} width={26} height={1040} fill="#000" opacity={0.12} />
          <rect x={140} y={740} width={640} height={26} fill="#000" opacity={0.12} />
        </g>
      </g>
      {/* night grade */}
      <rect x={-600} y={-600} width={2400} height={3200} fill="#050a1e" opacity={0.28 * (1 - d)} />
    </svg>
  );
};

/* ---------------------------------------------------------------------------------------
 * MORNING: he sits up against the headboard, warm sun from the window. Used for the relief,
 * the twist freeze (X-ray lens on the jaw), the irony inset and the closing phone moment.
 * ------------------------------------------------------------------------------------- */
const lerpN = (a: number, b: number, t: number) => a + (b - a) * t;

export type MorningState = {
  expr: Expr;
  heart: number; // hand on the chest (relief)
  phone: number; // holds the phone
  breathe: number;
  cold: number; // 0 warm … 1 drained, cold (the twist)
  lean: number; // body lean (stretch / settle), degrees
  pose?: Pose;
};

export const MorningRoom: React.FC<{ s: MorningState; cam: Cam; id?: string }> = ({ s, cam, id = "mr" }) => {
  const hy = 820 + Math.sin(s.breathe * 1.7) * 3;
  return (
    <svg width={W} height={H} viewBox={viewBox(cam)} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id={`${id}wall`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#f0d8b8" />
          <stop offset="60%" stopColor="#c9a888" />
          <stop offset="100%" stopColor="#8a6a54" />
        </linearGradient>
        <linearGradient id={`${id}sky`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#9cc4ee" />
          <stop offset="55%" stopColor="#ffd9b0" />
          <stop offset="100%" stopColor="#ffb98a" />
        </linearGradient>
        <linearGradient id={`${id}ray`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#fff1d2" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#fff1d2" stopOpacity={0} />
        </linearGradient>
        <linearGradient id={`${id}head`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#5c6a7a" />
          <stop offset="100%" stopColor="#3a4452" />
        </linearGradient>
        <linearGradient id={`${id}duvet`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#f7efe4" />
          <stop offset="100%" stopColor="#c7b8a6" />
        </linearGradient>
      </defs>
      <rect x={-400} y={-400} width={1880} height={2720} fill={`url(#${id}wall)`} />
      {/* window, left */}
      <rect x={-120} y={170} width={430} height={640} rx={8} fill={`url(#${id}sky)`} />
      <circle cx={180} cy={640} r={70} fill="#fff4dc" opacity={0.9} />
      <circle cx={180} cy={640} r={150} fill="#fff4dc" opacity={0.25} />
      <path d="M-120 170 h430 v640 h-430 Z M95 170 v640 M-120 490 h430" fill="none" stroke="#f6ead8" strokeWidth={18} />
      <rect x={300} y={150} width={60} height={700} rx={10} fill="#e9d7bf" opacity={0.85} />
      {/* sun rays */}
      <g style={{ mixBlendMode: "screen" }} opacity={0.75 * (1 - s.cold)}>
        <path d="M220 300 L1200 1100 L1200 1500 L180 700 Z" fill={`url(#${id}ray)`} />
        <path d="M120 600 L1100 1500 L900 1700 L60 800 Z" fill={`url(#${id}ray)`} opacity={0.6} />
      </g>
      {/* headboard + bed */}
      <rect x={180} y={860} width={720} height={620} rx={40} fill={`url(#${id}head)`} />
      {[0, 1, 2, 3].map((i) => (
        <line key={i} x1={300 + i * 160} y1={890} x2={300 + i * 160} y2={1450} stroke="#000" strokeOpacity={0.15} strokeWidth={4} />
      ))}
      <path d={smoothPath([[260, 1060], [540, 1010], [820, 1060], [840, 1240], [540, 1280], [240, 1240]])} fill="#ece2d4" />
      {/* bedside lamp, right */}
      <rect x={930} y={1240} width={240} height={300} rx={12} fill="#6b4c37" />
      <path d="M970 1240 L1000 1100 L1100 1100 L1130 1240 Z" fill="#efe2cc" />
      <rect x={1040} y={1100} width={12} height={-60} fill="#6b4c37" />

      {/* character */}
      <g transform={`rotate(${s.lean} 540 1500)`}>
        <g transform={`translate(540 ${hy + 300}) scale(1.15)`}>
          <CastTorso night={0} id={`${id}T`} scene="morning" />
        </g>
        <g transform={`translate(540 ${hy}) scale(1.15)`}>
          <CastHead expr={s.expr} light={{ night: 0.08 + 0.45 * s.cold, phone: s.phone * 0.8 }} pose={s.pose} id={`${id}H`} scene="morning" />
        </g>
        {/* hand on the heart: his right arm crosses to the chest */}
        <g opacity={s.heart}>
          <CastSleeve from={[300, 1210]} to={[350, 1520]} w0={58} w1={52} color="#3a4658" scene="morning" />
          <CastSleeve scene="morning" from={[350, 1520]} to={[lerpN(420, 520, s.heart), lerpN(1500, 1372, s.heart)]} w0={50} w1={40} color="#36414f" />
          <g transform={`translate(${lerpN(420, 528, s.heart)} ${lerpN(1500, 1366, s.heart)}) rotate(${lerpN(20, 62, s.heart)}) scale(0.95)`}>
            <CastHand night={0} id={`${id}Hand`} />
          </g>
        </g>
      </g>
      {/* duvet over the lap */}
      <path d="M-100 1560 C200 1480 820 1470 1180 1560 L1180 2400 L-100 2400 Z" fill={`url(#${id}duvet)`} />
      <path d="M150 1620 C300 1700 380 1820 360 2000 M700 1600 C780 1700 820 1800 860 1980" fill="none" stroke="#000" strokeOpacity={0.08} strokeWidth={14} />
      {/* the twist: warmth drains */}
      <rect x={-400} y={-400} width={1880} height={2720} fill="#0b1a33" opacity={0.55 * s.cold} style={{ mixBlendMode: "multiply" }} />
      <rect x={-400} y={-400} width={1880} height={2720} fill="#5a7fb0" opacity={0.18 * s.cold} style={{ mixBlendMode: "color" }} />
    </svg>
  );
};

/** Floating phone screen: «احجز فحص الأسنان». */
export const PhoneCard: React.FC<{ v: number; tick: number }> = ({ v, tick }) => (
  <div
    style={{
      position: "absolute",
      left: 300,
      top: 1090,
      width: 480,
      padding: "28px 30px",
      borderRadius: 34,
      background: "rgba(14,22,38,0.78)",
      border: "1.5px solid rgba(255,255,255,0.18)",
      boxShadow: "0 30px 80px rgba(0,0,0,0.45)",
      opacity: v,
      transform: `translateY(${(1 - v) * 40}px) scale(${0.9 + 0.1 * v})`,
      direction: "rtl",
      fontFamily: arabic,
      color: "#fff",
    }}
  >
    <div style={{ fontSize: 26, opacity: 0.7, fontWeight: 500 }}>عيادة الأسنان</div>
    <div style={{ fontSize: 42, fontWeight: 700, marginTop: 6 }}>احجز فحص الأسنان</div>
    <div
      style={{
        marginTop: 22,
        height: 78,
        borderRadius: 22,
        background: `linear-gradient(90deg, #2fbf8f ${tick * 100}%, rgba(255,255,255,0.12) ${tick * 100}%)`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        gap: 14,
        fontSize: 36,
        fontWeight: 700,
      }}
    >
      {tick > 0.98 ? "✓ تم الحجز" : "تأكيد الموعد"}
    </div>
  </div>
);
