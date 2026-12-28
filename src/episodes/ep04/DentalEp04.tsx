import React from "react";
import { AbsoluteFill, Audio, Easing, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { DtSidiOutro, kf, OUTRO_SECONDS, ramp, sans, serif, window01 } from "../../studio";
import { Cam3, Geo, lerpCam, project3, Stage3D, TissueMat } from "../ep03/Stage3D";
import { CUT_Z, G } from "../ep03/tooth3d";
import { Brand03, Callout, Chapter, Heading, LangCtx, Pill } from "../ep03/Hud03";
import { BiteStick, CottonPliers, MouthMirror } from "./Instruments";
import { SubtitlesTR } from "./SubtitlesTR";
import { crackPath, hitSurface, inflamedSection } from "./tooth04";
import { B, LINES, OUTRO_START, VOICE } from "./transcript";

/**
 * Ep04 «Röntgen Temiz, Peki Neden Ağrıyor?» (Turkish narration).
 * Premium clinical documentary: an ILLUSTRATIVE radiograph computed from the studio's procedural
 * molar (so it lines up with the 3D section), radiograph → 3D reveal, inflamed pulp, a macro
 * crack, the clinical tests (thermal, percussion, bite) with accurate instruments, and a
 * diagnostic-reasoning synthesis. Every change is anchored to a spoken word (transcript.ts → B).
 * Sources: AAE Endodontic Diagnosis (Colleagues for Excellence, Fall 2013); AAE Cracking the
 * Cracked Tooth Code (2008) and Cracked Teeth and Vertical Root Fractures (2022);
 * Bender & Seltzer, JADA 1961.
 */

const FPS = 30;
export const EP04_FRAMES = Math.round((OUTRO_START + OUTRO_SECONDS) * FPS); // 1383: voice (44.4 s) never cut
const out = Easing.bezier(0.22, 1, 0.36, 1);
const C = {
  navy: "#060d1b",
  navy2: "#0d1b33",
  ivory: "#f3ecdf",
  ivoryDim: "rgba(243,236,223,0.62)",
  gold: "#c9a96a",
  goldSoft: "rgba(201,169,106,0.4)",
  teal: "#5fc9bc",
  hot: "#d9604f",
  amber: "#e0a458",
};

/* ------------------------------------------------ radiograph ↔ 3D alignment (see scripts/ep04) */
// film image (760×1026) covers model x ∈ [-1, 1], y ∈ [0.95, -1.75] at 380 px / unit
const FILM = { left: 160, top: 425, w: 760, h: 1026 };
const CAM_ALIGN: Cam3 = { pos: [0, -0.458, 14.33], look: [0, -0.458, 0], fov: 20 };
const CAM_PULP: Cam3 = { pos: [0, 0.12, 8.2], look: [0, 0.05, 0], fov: 20 };
const CAM_CRACK_A: Cam3 = { pos: [-3.6, 3.45, 3.0], look: [-0.3, 0.6, 0], fov: 20 };
const CAM_CRACK_B: Cam3 = { pos: [-3.0, 2.75, 2.7], look: [-0.38, 0.56, 0], fov: 20 };
const CAM_TEST: Cam3 = { pos: [0, 3.0, 14.2], look: [0, 0.25, 0], fov: 20 };
const CAM_STATE: Cam3 = { pos: [0.6, 2.9, 15.5], look: [0, 0.31, 0], fov: 20 };

type View = { cam: Cam3; rotY: number; node: React.ReactNode };

const view3D = (t: number): View | null => {
  // radiograph → section → pulp → back to the aligned section (split view)
  if (t >= 5.2 && t < B.similarly) {
    let cam = CAM_ALIGN;
    if (t >= B.example && t < 15.5) {
      const k = Math.min(ramp(t, B.example, 11.7), 1 - ramp(t, 14.85, 15.45));
      cam = lerpCam(CAM_ALIGN, lerpCam(CAM_PULP, { ...CAM_PULP, pos: [0, 0.18, 7.6] }, ramp(t, 11.7, 14.85)), k);
    }
    const inf = ramp(t, B.inflamed, B.inflamed + 0.7);
    return {
      cam,
      rotY: 0,
      node: (
        <>
          <Geo g={inf >= 1 ? inflamedSection() : G.section()}>
            <TissueMat />
          </Geo>
          {inf > 0 && inf < 1 ? (
            <Geo g={inflamedSection()}>
              <TissueMat opacity={inf} over />
            </Geo>
          ) : null}
        </>
      ),
    };
  }
  // macro crack
  if (t >= B.similarly && t < B.here) {
    const rotY = 0.15 - 0.05 * (t - B.similarly);
    return {
      cam: lerpCam(CAM_CRACK_A, CAM_CRACK_B, ramp(t, B.similarly, B.here)),
      rotY,
      node: (
        <group rotation={[0, rotY, 0]}>
          <Geo g={G.intact()}>
            <TissueMat />
          </Geo>
        </group>
      ),
    };
  }
  // clinical tests
  if (t >= B.here && t < 33.2) {
    return {
      cam: lerpCam(CAM_TEST, { ...CAM_TEST, pos: [0, 2.85, 13.5] }, ramp(t, B.here, 33)),
      rotY: 0,
      node: (
        <Geo g={G.intact()}>
          <TissueMat />
        </Geo>
      ),
    };
  }
  // closing statement
  if (t >= 39.45 && t < OUTRO_START + 0.6) {
    const rotY = -0.5 + 0.18 * (t - 39.45);
    return {
      cam: CAM_STATE,
      rotY,
      node: (
        <group rotation={[0, rotY, 0]}>
          <Geo g={G.intact()}>
            <TissueMat />
          </Geo>
        </group>
      ),
    };
  }
  return null;
};

/* ------------------------------------------------ backdrop */
const Backdrop: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 60% at 50% 45%, ${C.navy2} 0%, ${C.navy} 62%, #03070f 100%)` }} />
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 0.045 }}>
      {Array.from({ length: 13 }, (_, i) => (
        <line key={`v${i}`} x1={i * 90} y1={0} x2={i * 90} y2={1920} stroke="#c9b98f" />
      ))}
      {Array.from({ length: 22 }, (_, i) => (
        <line key={`h${i}`} x1={0} y1={i * 90} x2={1080} y2={i * 90} stroke="#c9b98f" />
      ))}
    </svg>
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${50 + 5 * Math.sin(t * 0.23)}% ${44 + 3 * Math.cos(t * 0.19)}%, rgba(201,169,106,0.08) 0%, rgba(201,169,106,0) 40%)`,
      }}
    />
  </AbsoluteFill>
);

/* ------------------------------------------------ the illustrative radiograph */
const Film: React.FC<{ t: number; clipRight?: number; revealY?: number; opacity: number; tilt: number }> = ({ t, clipRight, revealY, opacity, tilt }) => {
  // clipRight: px of the frame kept from the left (split view); revealY: film shown only below y
  const top = revealY !== undefined ? Math.max(0, revealY - FILM.top) : 0;
  const right = clipRight !== undefined ? Math.max(0, FILM.left + FILM.w - clipRight) : 0;
  return (
    <div
      style={{
        position: "absolute",
        left: FILM.left,
        top: FILM.top,
        width: FILM.w,
        height: FILM.h,
        opacity,
        transform: `perspective(1800px) rotateY(${-9 * tilt}deg) rotateX(${4 * tilt}deg) scale(${1 - 0.1 * tilt})`,
        clipPath: `inset(${top}px ${right}px 0px 0px round 46px)`,
        filter: `drop-shadow(0 0 ${40 + 10 * Math.sin(t * 2)}px rgba(230,240,255,${0.16 * (1 - (clipRight !== undefined ? 1 : 0))}))`,
      }}
    >
      <Img src={staticFile("episodes/ep04/radiograph.png")} style={{ width: FILM.w, height: FILM.h }} />
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 22, display: "flex", justifyContent: "center" }}>
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 3, color: "rgba(255,255,255,0.75)", padding: "6px 16px", borderRadius: 99, background: "rgba(0,0,0,0.45)" }}>
          TEMSİLİ GÖRÜNTÜ · ILLUSTRATIVE — gerçek hasta röntgeni değildir
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------ pain-duration graph (clinical history) */
const DurationGraph: React.FC<{ t: number }> = ({ t }) => {
  const from = B.duration;
  const to = 28.15;
  if (t < from - 0.05 || t > to + 0.05) return null;
  const v = window01(t, from, to, 0.3, 0.3);
  const k = ramp(t, from + 0.1, from + 1.0, out);
  const W0 = 140;
  const X = (s: number) => W0 + s * 160; // seconds → px
  const curve = (peak: number, tail: number) => {
    const pts: string[] = [];
    for (let s = 0; s <= 5 * k; s += 0.05) {
      const on = s < 1 ? s : 1; // stimulus 0–1 s
      const y = s <= 1 ? peak * on : peak * Math.exp(-(s - 1) / tail);
      pts.push(`${X(s).toFixed(1)},${(240 - 150 * y).toFixed(1)}`);
    }
    return pts.join(" ");
  };
  return (
    <div style={{ position: "absolute", left: 60, top: 400, width: 960, height: 300, opacity: v }}>
      <svg width={960} height={300}>
        <rect x={X(0)} y={70} width={160} height={175} fill="rgba(95,201,188,0.10)" />
        <text x={X(0) + 80} y={62} textAnchor="middle" fill={C.teal} fontFamily={sans} fontSize={18} fontWeight={600}>
          uyaran
        </text>
        <line x1={W0} y1={240} x2={W0 + 820} y2={240} stroke={C.ivoryDim} strokeWidth={1.5} />
        <line x1={W0} y1={60} x2={W0} y2={240} stroke={C.ivoryDim} strokeWidth={1.5} />
        <text x={W0 + 820} y={268} textAnchor="end" fill={C.ivoryDim} fontFamily={sans} fontSize={17}>
          zaman →
        </text>
        <text x={W0 - 14} y={70} textAnchor="end" fill={C.ivoryDim} fontFamily={sans} fontSize={17}>
          ağrı
        </text>
        <polyline points={curve(0.55, 0.25)} fill="none" stroke={C.teal} strokeWidth={4} strokeLinecap="round" />
        <polyline points={curve(0.95, 2.6)} fill="none" stroke={C.amber} strokeWidth={4} strokeLinecap="round" />
      </svg>
      <div style={{ position: "absolute", left: X(1.6), top: 196, fontFamily: sans, fontSize: 21, color: C.teal, fontWeight: 600, opacity: ramp(t, from + 0.6, from + 0.9) }}>
        kısa sürüp geçen
      </div>
      <div style={{ position: "absolute", left: X(3.0), top: 64, fontFamily: sans, fontSize: 21, color: C.amber, fontWeight: 600, opacity: ramp(t, from + 0.8, from + 1.1) }}>
        uyaran kalktıktan sonra süren ağrı
      </div>
    </div>
  );
};

/* ------------------------------------------------ test chips */
const TESTS: [number, string][] = [
  [B.duration, "Ağrının süresi"],
  [B.hot, "Sıcak / soğuk"],
  [B.percussion, "Perküsyon"],
  [B.bite, "Isırma testi"],
];
const TestChips: React.FC<{ t: number }> = ({ t }) => {
  if (t < B.duration - 0.1 || t > 33.0) return null;
  const v = window01(t, B.duration - 0.1, 33.0, 0.3, 0.35);
  const all = ramp(t, B.clues, B.clues + 0.4);
  return (
    <div style={{ position: "absolute", top: 318, width: 1080, display: "flex", justifyContent: "center", gap: 12, opacity: v }}>
      {TESTS.map(([at, label], i) => {
        const k = ramp(t, at, at + 0.3, out);
        const next = TESTS[i + 1]?.[0] ?? B.clues;
        const active = (t >= at && t < next) || all > 0;
        return (
          <div
            key={i}
            style={{
              opacity: 0.35 + 0.65 * k,
              fontFamily: sans,
              fontWeight: 600,
              fontSize: 23,
              color: active ? C.navy : C.ivory,
              background: active ? (all > 0 ? C.gold : C.teal) : "rgba(243,236,223,0.06)",
              border: `1.5px solid ${active ? (all > 0 ? C.gold : C.teal) : "rgba(243,236,223,0.22)"}`,
              borderRadius: 99,
              padding: "7px 18px 9px",
            }}
          >
            <span style={{ opacity: 0.7, marginRight: 8, fontWeight: 500 }}>{i + 1}</span>
            {label}
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------ diagnostic synthesis */
// minimal line icons: history (clock), thermal (snowflake), percussion (tap ripples), bite (occlusal arrows)
const NodeIcon: React.FC<{ i: number }> = ({ i }) => {
  const st = { fill: "none", stroke: C.ivory, strokeWidth: 3, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  if (i === 0)
    return (
      <g {...st}>
        <circle r={30} />
        <path d="M0,-18 L0,0 L13,9" />
      </g>
    );
  if (i === 1)
    return (
      <g {...st}>
        {[0, 60, 120].map((a) => (
          <g key={a} transform={`rotate(${a})`}>
            <path d="M0,-32 L0,32 M-8,-24 L0,-16 L8,-24 M-8,24 L0,16 L8,24" />
          </g>
        ))}
      </g>
    );
  if (i === 2)
    return (
      <g {...st}>
        <path d="M0,-34 L0,4" />
        <path d="M-12,16 Q0,24 12,16 M-22,24 Q0,38 22,24" stroke={C.gold} />
      </g>
    );
  return (
    <g {...st}>
      <path d="M0,-34 L0,-10 M-9,-19 L0,-8 L9,-19" stroke={C.gold} />
      <path d="M-26,6 Q-26,-2 -14,-2 Q-7,6 0,-2 Q7,6 14,-2 Q26,-2 26,6 L22,32 L-22,32 Z" />
    </g>
  );
};
const NODES: { label: string; sub: string; ang: number; at: number }[] = [
  { label: "Röntgen", sub: "görüntü", ang: -90, at: B.but },
  { label: "Ağrı öyküsü", sub: "süre · tetikleyici", ang: -18, at: B.story },
  { label: "Termal testler", sub: "soğuk · sıcak", ang: 54, at: B.story + 0.15 },
  { label: "Perküsyon", sub: "vurmaya hassasiyet", ang: 126, at: B.story + 0.3 },
  { label: "Isırma testi", sub: "tüberkül bazında", ang: 198, at: B.story + 0.45 },
];
const Synthesis: React.FC<{ t: number }> = ({ t }) => {
  if (t < 32.95 || t > 39.75) return null;
  const v = window01(t, 33.0, 39.7, 0.35, 0.35);
  const cx = 540;
  const cy = 930;
  const R = 330;
  // the radiograph starts large in the centre, then becomes one node among several
  const toNode = ramp(t, B.but, B.but + 0.6, Easing.inOut(Easing.cubic));
  const rx = cx;
  const ry = cy + (cy - R - cy) * toNode;
  const rr = 210 - (210 - 74) * toNode;
  const centre = ramp(t, B.story + 0.5, B.story + 0.95, out);
  const dx = ramp(t, 37.92, 38.3, out);
  const alone = window01(t, B.alone, B.story + 0.1, 0.25, 0.25);
  return (
    <AbsoluteFill style={{ opacity: v }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <clipPath id="rClip">
            <circle cx={rx} cy={ry} r={rr - 6} />
          </clipPath>
          <radialGradient id="cGlow">
            <stop offset="0" stopColor={C.gold} stopOpacity={0.45} />
            <stop offset="1" stopColor={C.gold} stopOpacity={0} />
          </radialGradient>
        </defs>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(201,169,106,0.18)" strokeWidth={1.5} strokeDasharray="4 10" opacity={centre} />
        {NODES.map((n, i) => {
          const a = (n.ang * Math.PI) / 180;
          const x = cx + Math.cos(a) * R;
          const y = cy + Math.sin(a) * R;
          const lk = ramp(t, B.story + 0.45 + i * 0.1, B.story + 0.95 + i * 0.1, out);
          return lk > 0 ? <line key={i} x1={x} y1={y} x2={x + (cx - x) * lk * 0.62} y2={y + (cy - y) * lk * 0.62} stroke={C.gold} strokeWidth={2.5} opacity={0.85} /> : null;
        })}
        {centre > 0 ? (
          <g opacity={centre}>
            <circle cx={cx} cy={cy} r={170 + 30 * dx} fill="url(#cGlow)" />
            <circle cx={cx} cy={cy} r={118} fill={C.navy} stroke={C.gold} strokeWidth={3} />
          </g>
        ) : null}
        {NODES.slice(1).map((n, i) => {
          const a = (n.ang * Math.PI) / 180;
          const x = cx + Math.cos(a) * R;
          const y = cy + Math.sin(a) * R;
          const k = ramp(t, n.at, n.at + 0.35, Easing.out(Easing.back(1.6)));
          return k > 0 ? (
            <g key={i} opacity={Math.min(1, k)} transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * k})`}>
              <circle r={74} fill={C.navy2} stroke={C.teal} strokeWidth={2.5} />
              <NodeIcon i={i} />
            </g>
          ) : null;
        })}
        <g clipPath="url(#rClip)">
          <image href={staticFile("episodes/ep04/radiograph.png")} x={rx - rr * 1.05} y={ry - rr * 1.15} width={rr * 2.1} height={rr * 2.1 * (1026 / 760)} />
        </g>
        <circle cx={rx} cy={ry} r={rr - 4} fill="none" stroke={alone > 0 ? C.amber : C.gold} strokeWidth={3} />
      </svg>
      {/* labels */}
      {NODES.map((n, i) => {
        const a = (n.ang * Math.PI) / 180;
        const x = cx + Math.cos(a) * R;
        const y = cy + Math.sin(a) * R;
        const k = i === 0 ? toNode : ramp(t, n.at + 0.1, n.at + 0.4);
        const below = i === 0 ? -1 : 1;
        return (
          <div key={i} style={{ position: "absolute", left: x - 160, top: i === 0 ? y - 150 : y + 82, width: 320, textAlign: "center", opacity: k }}>
            <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 27, color: C.ivory }}>{n.label}</div>
            <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 19, color: i === 0 ? C.gold : C.teal, marginTop: 2 }}>{below ? n.sub : n.sub}</div>
          </div>
        );
      })}
      {t < B.but + 0.2 ? (
        <div style={{ position: "absolute", top: cy + 230, width: 1080, textAlign: "center", opacity: ramp(t, B.image, B.image + 0.3) * (1 - toNode) }}>
          <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 30, color: C.ivory }}>Röntgen = dişin görüntüsü</div>
        </div>
      ) : null}
      {alone > 0 ? (
        <div style={{ position: "absolute", top: cy - 20, width: 1080, textAlign: "center", opacity: alone }}>
          <div style={{ display: "inline-block", fontFamily: sans, fontWeight: 600, fontSize: 28, color: C.amber, border: `1.5px solid ${C.amber}`, borderRadius: 99, padding: "8px 24px", background: "rgba(6,13,27,0.7)" }}>
            Tek başına yeterli değil
          </div>
        </div>
      ) : null}
      {centre > 0 ? (
        <div style={{ position: "absolute", left: cx - 110, top: cy - 52, width: 220, textAlign: "center", opacity: centre }}>
          <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 3, color: C.gold, opacity: 1 - dx }}>KLİNİK</div>
          <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 25, color: C.ivory, lineHeight: 1.2, marginTop: 4, opacity: 1 - dx, position: "absolute", width: 220, top: 24 }}>
            akıl yürütme
          </div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 40, color: C.gold, lineHeight: 1.1, opacity: dx, position: "absolute", width: 220, top: 18 }}>
            Doğru tanı
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ closing statement */
const Statement: React.FC<{ t: number }> = ({ t }) => {
  if (t < B.remember - 0.1 || t > OUTRO_START + 0.5) return null;
  const v = window01(t, B.remember - 0.05, OUTRO_START + 0.45, 0.4, 0.4);
  const l1 = ramp(t, B.remember + 0.1, B.remember + 0.8, out);
  const l2 = ramp(t, B.dentistry + 0.2, B.dentistry + 0.9, out);
  const rule = ramp(t, B.treatment, B.treatment + 0.8, out);
  return (
    <div style={{ position: "absolute", top: 300, width: 1080, textAlign: "center", opacity: v }}>
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 7, color: C.gold, opacity: l1 }}>UNUTMAYIN</div>
      <div style={{ margin: "16px auto 0", width: 70 * l1, height: 1.5, background: C.gold }} />
      <div style={{ marginTop: 26, fontFamily: serif, fontWeight: 700, fontSize: 80, lineHeight: 1.18, color: C.ivory, opacity: l1, transform: `translateY(${(1 - l1) * 18}px)` }}>Doğru tedavi,</div>
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 80, lineHeight: 1.18, color: C.ivory, opacity: l2, transform: `translateY(${(1 - l2) * 18}px)` }}>
        <span style={{ color: C.gold }}>doğru tanıyla</span> başlar.
      </div>
      <div style={{ margin: "22px auto 0", width: 520 * rule, height: 2, background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)` }} />
    </div>
  );
};

/* ------------------------------------------------ SFX (procedural, ≥ 17 dB under the voice) */
const SFX: [number, string, number, number?][] = [
  [0.0, "ep04/lightbox", 0.16],
  [B.hurts, "ep04/pulse", 0.14],
  [B.xray, "ep04/scan", 0.1],
  [5.35, "whoosh", 0.07],
  [B.because, "tick", 0.06],
  [B.example, "whoosh", 0.06],
  [B.inflamed, "ep04/pulse", 0.14],
  [B.despite, "tick", 0.05],
  [B.similarly - 0.08, "whoosh", 0.035],
  [B.crack, "tick", 0.06],
  [B.severe, "ep04/pulse", 0.1],
  [B.here - 0.08, "whoosh", 0.07],
  [B.cold + 0.05, "ep04/spray", 0.1],
  [B.percussion + 0.05, "ep04/tap", 0.13],
  [B.bite + 0.1, "tick", 0.07],
  [B.because2 - 0.08, "whoosh", 0.06],
  [B.story, "tick", 0.05],
  [B.story + 0.3, "tick", 0.05],
  [37.92, "chime", 0.07],
  [B.remember - 0.1, "whoosh", 0.06],
];

export const DentalEp04: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const v3 = view3D(t);
  const P = (p: [number, number, number]) => (v3 ? project3(v3.cam, p, v3.rotY) : ([0, 0] as [number, number]));

  // ---- radiograph film state
  const revealY = t < 5.4 ? undefined : FILM.top + (FILM.h + 20) * ramp(t, 5.4, 6.6, Easing.inOut(Easing.cubic));
  const tilt = 1 - ramp(t, 0, 5.3, Easing.inOut(Easing.cubic));
  const split1 = t >= 7.0 && t < 10.75;
  const split2 = t >= 15.0 && t < 18.75;
  const divider = split1
    ? 540 + 0 * ramp(t, 7.0, 7.4) + 600 * ramp(t, 10.3, 10.75, Easing.in(Easing.cubic)) * 0 - 700 * ramp(t, 10.3, 10.75, Easing.in(Easing.cubic))
    : split2
      ? 540 - 700 * (1 - ramp(t, 15.0, 15.6, out)) - 700 * ramp(t, 18.35, 18.75, Easing.in(Easing.cubic))
      : 0;
  const splitIn = split1 ? ramp(t, 7.0, 7.45, out) : split2 ? 1 : 0;
  const filmOn = t < 6.65 || split1 || split2;
  const filmOpacity = t < 6.65 ? 1 : splitIn;

  // ---- 3D layer cross-dips at scene boundaries
  const dip = Math.max(
    ...[B.similarly, B.here, B.because2, B.remember - 0.2].map((b) => Math.max(0, 1 - Math.abs(t - b) / 0.2)),
  );

  const subsHide = ramp(t, OUTRO_START, OUTRO_START + 0.35);
  const outroHide = ramp(t, OUTRO_START, OUTRO_START + 0.35);

  // ---- pulp inflammation glow (screen-space at the chamber)
  const inflK = ramp(t, B.inflamed, B.inflamed + 0.7) * (1 - ramp(t, 18.4, 18.8));
  const [px, py] = v3 && t < B.similarly ? P([0, 0.22, CUT_Z]) : [0, 0];

  // ---- crack overlay
  const crackK = ramp(t, B.crack, B.crack + 0.9, Easing.inOut(Easing.cubic));
  const crackRaw = v3 && t >= B.similarly && t < B.here ? crackPath().map((p) => P(p)) : [];
  // snapping can make neighbours jump between facets: smooth in screen space, then add a fine fracture jitter
  const crackPts: [number, number][] = crackRaw.map((p, i) => {
    if (i === 0 || i === crackRaw.length - 1) return p;
    let sx = 0, sy = 0, n = 0;
    for (let k = Math.max(0, i - 3); k <= Math.min(crackRaw.length - 1, i + 3); k++) { sx += crackRaw[k][0]; sy += crackRaw[k][1]; n++; }
    const j = Math.sin(i * 12.9898) * 1.6;
    return [sx / n + j, sy / n - j * 0.6];
  });
  const nCrack = Math.max(2, Math.round(crackPts.length * crackK));
  const crackD = crackPts.slice(0, nCrack).map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
  const load = t >= B.severe && t < B.here ? 0.5 - 0.5 * Math.cos((2 * Math.PI * (t - B.severe)) / 0.7) : 0;

  // ---- instruments (tests)
  const testsOn = v3 && t >= B.here && t < 33.2;
  const buccal = testsOn ? P(hitSurface([0.05, 0.42, 1.6], [0, 0, -1])) : [0, 0];
  const cusp = testsOn ? P(hitSurface([-0.27, 1.6, 0.2], [0, -1, 0])) : [0, 0];
  const cusp2 = testsOn ? P(hitSurface([0.07, 1.6, 0.24], [0, -1, 0])) : [0, 0];
  const standby = window01(t, B.clinical, 33.0, 0.5, 0.4);
  // pliers: standby right → buccal surface at «soğuğa»
  const coldK = Math.min(ramp(t, B.hot + 0.1, B.cold + 0.1, out), 1 - ramp(t, B.percussion - 0.25, B.percussion + 0.05));
  const pl = { x: 1000 + (buccal[0] + 10 - 1000) * coldK, y: buccal[1] + 60 * (1 - coldK), rot: -8 + 8 * coldK };
  // mirror: standby upper left → vertical over the cusp, handle end taps it
  const tapK = Math.min(ramp(t, B.percussion - 0.3, B.percussion, out), 1 - ramp(t, B.bite - 0.15, B.bite + 0.15));
  const tapPhase = t >= B.percussion ? Math.abs(Math.sin(((t - B.percussion) * Math.PI) / 0.26)) : 1;
  const mm = { x: cusp[0] - 260 * (1 - tapK), y: cusp[1] - 160 * (1 - tapK) - 14 * tapPhase * tapK, rot: -120 + 30 * tapK };
  // bite stick: standby lower left → tip on one cusp; the patient bites (gold arrow), then releases
  const biteK = ramp(t, B.bite - 0.15, B.bite + 0.25, out);
  const bs = { x: cusp2[0] - 240 * (1 - biteK), y: cusp2[1] - 6 - 120 * (1 - biteK), rot: -60 + 25 * biteK };
  const bitePress = t > B.bite + 0.3 ? Math.max(0, Math.sin(((t - B.bite - 0.3) * Math.PI) / 0.9)) : 0;
  const release = t > B.bite + 1.2 && t < B.bite + 1.9 ? window01(t, B.bite + 1.2, B.bite + 1.9, 0.1, 0.4) : 0;

  return (
    <LangCtx.Provider value="tr">
      <AbsoluteFill style={{ background: C.navy }}>
        <Backdrop t={t} />

        {/* ============ 3D ============ */}
        {v3 ? (
          <AbsoluteFill>
            <Stage3D cam={v3.cam}>{v3.node}</Stage3D>
          </AbsoluteFill>
        ) : null}
        {inflK > 0.001 ? (
          <div
            style={{
              position: "absolute",
              left: px - 220,
              top: py - 160,
              width: 440,
              height: 320,
              borderRadius: "50%",
              background: "radial-gradient(ellipse at center, rgba(225,55,70,0.6) 0%, rgba(217,60,70,0) 65%)",
              opacity: inflK * (0.65 + 0.35 * Math.sin(t * 5.5)),
              mixBlendMode: "screen",
            }}
          />
        ) : null}

        {/* ============ radiograph ============ */}
        {filmOn ? <Film t={t} opacity={filmOpacity} tilt={tilt} revealY={t < 6.65 ? revealY : undefined} clipRight={split1 || split2 ? divider : undefined} /> : null}
        {revealY !== undefined && t < 6.65 ? (
          <div style={{ position: "absolute", left: FILM.left - 20, width: FILM.w + 40, top: revealY - 1, height: 2, background: C.teal, boxShadow: `0 0 18px ${C.teal}` }} />
        ) : null}
        {split1 || split2 ? (
          <div style={{ position: "absolute", left: divider - 1, top: 380, width: 2, height: 1110, background: C.gold, opacity: splitIn, boxShadow: "0 0 14px rgba(201,169,106,0.6)" }} />
        ) : null}
        {/* scan pass over the film (analysis) */}
        {t >= B.xray && t < B.notSeen + 0.3 ? (
          <div
            style={{
              position: "absolute",
              left: FILM.left + 30,
              width: FILM.w - 60,
              top: FILM.top + 20 + (FILM.h - 40) * ramp(t, B.xray, B.notSeen),
              height: 3,
              background: C.teal,
              boxShadow: `0 0 22px ${C.teal}`,
              opacity: window01(t, B.xray, B.notSeen + 0.3, 0.15, 0.3) * 0.85,
              transform: `perspective(1800px) rotateY(${-9 * tilt}deg)`,
            }}
          />
        ) : null}
        {/* pain pulse on the radiograph (the tooth hurts, the image looks normal) */}
        {t > B.hurts - 0.1 && t < 4.4
          ? [0, 0.55].map((d, i) => {
              const s = Math.max(0, t - B.hurts - d);
              const k = s > 0 && s < 1.3 ? s / 1.3 : 0;
              return k > 0 ? (
                <div key={i} style={{ position: "absolute", left: 540 - 160 - 220 * k, top: 640 - 160 - 220 * k, width: 320 + 440 * k, height: 320 + 440 * k, borderRadius: "50%", border: `3px solid rgba(217,96,79,${0.7 * (1 - k)})`, boxShadow: `0 0 40px rgba(217,96,79,${0.4 * (1 - k)})` }} />
              ) : null;
            })
          : null}
        {dip > 0 ? <AbsoluteFill style={{ background: C.navy, opacity: dip * 0.9 }} /> : null}

        {/* ============ S1 hook ============ */}
        <Heading t={t} from={-1} to={4.9} kicker="DT SIDI · BÖLÜM 04" title={"Röntgen temiz,\npeki neden ağrıyor?"} size={62} top={150} />
        <Pill t={t} from={B.notSeen + 0.1} to={6.5} text="Röntgende belirgin bulgu yok" x={-1} y={1395} size={26} color={C.teal} />

        {/* ============ S2 radiograph vs anatomy ============ */}
        <Heading t={t} from={B.how} to={10.45} kicker="RADIOGRAPH vs ANATOMY" title={"Röntgen, 3B dişin\n2B gölgesidir"} size={54} top={170} />
        {split1 ? (
          <>
            <div style={{ position: "absolute", left: 60, top: 1395, fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3, color: C.ivoryDim, opacity: splitIn * (1 - ramp(t, 10.2, 10.5)) }}>RÖNTGEN · 2B</div>
            <div style={{ position: "absolute", right: 60, top: 1395, fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3, color: C.teal, opacity: splitIn * (1 - ramp(t, 10.2, 10.5)) }}>İÇ YAPI · 3B KESİT</div>
          </>
        ) : null}
        <Pill t={t} from={B.notMust} to={10.5} text="Her diş problemi röntgende görünmez" x={-1} y={1340} size={27} color={C.gold} />

        {/* ============ S3 pulp ============ */}
        <Heading t={t} from={B.example} to={15.05} kicker="PULPA · CANLI DOKU" title="Dişin içindeki canlı doku" size={52} top={170} />
        {v3 && t > 12.4 && t < 15.1 ? (
          <>
            <Callout t={t} from={B.pulp} to={B.inflamed - 0.05} at={P([0.12, 0.22, CUT_Z])} to2={[700, 1240]} ar="Pulpa" en="Nerves + blood vessels" color={C.teal} />
            <Callout t={t} from={B.inflamed + 0.15} to={15.0} at={P([0.12, 0.22, CUT_Z])} to2={[700, 1240]} ar="İltihaplı pulpa" en="Pulpitis" color={C.hot} />
          </>
        ) : null}
        {split2 ? (
          <>
            <div style={{ position: "absolute", left: 60, top: 1395, fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3, color: C.ivoryDim, opacity: ramp(t, 15.3, 15.6) * (1 - ramp(t, 18.2, 18.45)) }}>RÖNTGEN</div>
            <div style={{ position: "absolute", right: 60, top: 1395, fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3, color: C.hot, opacity: ramp(t, 15.3, 15.6) * (1 - ramp(t, 18.2, 18.45)) }}>İÇERİDE: PULPİTİS</div>
          </>
        ) : null}
        <Heading t={t} from={B.despite} to={18.5} kicker="AYNI DİŞ, AYNI ANDA" title={"İçeride iltihap,\nröntgende değişiklik yok"} size={50} top={170} />
        <Callout t={t} from={B.xray2} to={18.4} at={[470, 790]} to2={[360, 1240]} ar="Belirgin değişiklik yok" en="Radiograph" color={C.teal} align="left" size={32} />
        <Pill t={t} from={B.notVisible} to={18.5} text="İltihap yumuşak dokudadır; kemikte değişiklik oluşana kadar röntgende çoğu zaman görülmez · Bender & Seltzer 1961" x={-1} y={1318} size={21} color={C.ivory} />

        {/* ============ S4 crack (macro) ============ */}
        {crackPts.length > 1 ? (
          <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
            <defs>
              <filter id="cg" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="5" />
              </filter>
            </defs>
            <path d={crackD} fill="none" stroke={C.amber} strokeWidth={10} opacity={0.35 * crackK + 0.45 * load} filter="url(#cg)" />
            <path d={crackD} fill="none" stroke="#3a2412" strokeWidth={3.4} strokeLinejoin="round" opacity={0.92} />
            <path d={crackD} fill="none" stroke="rgba(255,236,200,0.65)" strokeWidth={1} strokeLinejoin="round" transform="translate(1.6,-1.2)" />
          </svg>
        ) : null}
        {/* chewing load on the cracked tooth */}
        {load > 0.01 && v3
          ? (() => {
              const [ax, ay] = P(hitSurface([-0.24, 1.6, 0.2], [0, -1, 0]));
              return (
                <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: ramp(t, B.severe, B.severe + 0.3) * (1 - ramp(t, 23.0, 23.4)) }}>
                  <line x1={ax} y1={ay - 260 + 40 * load} x2={ax} y2={ay - 70 + 40 * load} stroke={C.gold} strokeWidth={6} />
                  <path d={`M${ax - 20},${ay - 96 + 40 * load} L${ax},${ay - 60 + 40 * load} L${ax + 20},${ay - 96 + 40 * load} Z`} fill={C.gold} />
                </svg>
              );
            })()
          : null}
        <Heading t={t} from={B.similarly} to={23.3} kicker="MACRO · CRACKED TOOTH" title="Dişteki ince bir çatlak" size={52} top={170} />
        
        <Pill t={t} from={B.pain} to={23.3} text="Çatlaklar çoğu zaman röntgende görülmez · AAE" x={-1} y={1400} size={25} color={C.gold} />

        {/* ============ S5 clinical tests ============ */}
        <Heading t={t} from={B.here} to={B.duration - 0.05} kicker="CLINICAL EXAMINATION" title="Klinik muayene" size={60} top={170} />
        <TestChips t={t} />
        <DurationGraph t={t} />
        {testsOn ? (
          <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: standby }}>
            <CottonPliers x={pl.x} y={pl.y} rot={pl.rot} frost={ramp(t, B.hot, B.cold + 0.3)} t={t} opacity={window01(t, B.hot - 0.35, B.percussion + 0.1, 0.3, 0.3)} />
            <MouthMirror x={mm.x} y={mm.y} rot={mm.rot} opacity={window01(t, B.percussion - 0.45, B.bite + 0.15, 0.25, 0.3)} />
            <BiteStick x={bs.x} y={bs.y + 10 * bitePress} rot={bs.rot} opacity={window01(t, B.bite - 0.4, 32.9, 0.25, 0.3)} />
            {/* percussion ripples */}
            {t >= B.percussion && t < B.bite
              ? [0, 0.26].map((d, i) => {
                  const s = t - B.percussion - d;
                  const k = s > 0 && s < 0.5 ? s / 0.5 : 0;
                  return k > 0 ? <ellipse key={i} cx={cusp[0]} cy={cusp[1] + 6} rx={20 + 70 * k} ry={8 + 24 * k} fill="none" stroke={C.gold} strokeWidth={2.5} opacity={1 - k} /> : null;
                })
              : null}
            {/* bite force (patient closes on the stick) and release */}
            {bitePress > 0.01 ? (
              <g opacity={bitePress}>
                <line x1={cusp2[0] + 40} y1={cusp2[1] - 210} x2={cusp2[0] + 40} y2={cusp2[1] - 120} stroke={C.gold} strokeWidth={6} />
                <path d={`M${cusp2[0] + 22},${cusp2[1] - 136} L${cusp2[0] + 40},${cusp2[1] - 104} L${cusp2[0] + 58},${cusp2[1] - 136} Z`} fill={C.gold} />
              </g>
            ) : null}
            {release > 0 ? <circle cx={cusp2[0]} cy={cusp2[1]} r={40 + 40 * release} fill="none" stroke={C.amber} strokeWidth={3} opacity={release} /> : null}
          </svg>
        ) : null}
        <Pill t={t} from={B.cold + 0.2} to={B.percussion - 0.1} text="Soğuk testi: soğutulmuş pamuk pelet, kronun yan yüzeyine" x={-1} y={1395} size={24} />
        <Pill t={t} from={B.percussion + 0.05} to={B.bite - 0.05} text="Perküsyon: ayna sapıyla hafif vurma" x={-1} y={1395} size={24} />
        <Pill t={t} from={B.bite + 0.2} to={B.clues - 0.05} text="Isırma testi: tek tüberkül · bırakırken ağrı → çatlak şüphesi" x={-1} y={1395} size={23} color={C.amber} />
        <Pill t={t} from={B.clues} to={32.9} text="Tanı, bulgular birlikte değerlendirilerek konur" x={-1} y={1395} size={23} color={C.gold} />

        {/* ============ S6 synthesis ============ */}
        <Heading t={t} from={B.because2} to={39.6} kicker="CLINICAL REASONING" title="Röntgen tüm hikâyeyi anlatmaz" size={50} top={170} />
        <Synthesis t={t} />

        {/* ============ S7 statement ============ */}
        <Statement t={t} />

        {/* ============ HUD ============ */}
        <Chapter
          t={t}
          chapters={[
            [0, 4.9, "00", "Soru"],
            [4.9, 10.5, "01", "Röntgen"],
            [10.5, B.similarly, "02", "Pulpa"],
            [B.similarly, B.here, "03", "Çatlak"],
            [B.here, B.because2, "04", "Muayene"],
            [B.because2, OUTRO_START, "05", "Tanı"],
          ]}
        />
        <SubtitlesTR t={t} lines={LINES} hide={subsHide} />
        <Brand03 hide={outroHide} />

        {/* ============ outro ============ */}
        <Sequence from={Math.round(OUTRO_START * FPS)} durationInFrames={EP04_FRAMES - Math.round(OUTRO_START * FPS)} layout="none">
          <DtSidiOutro tagline="Çünkü tedavini anlamak senin hakkın" subtitle="Dental Education" sfxVolume={0.13} latin labels={["Kaydet", "Paylaş", "Takip et"]} />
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
            color: C.ivory,
            padding: "0 70px",
            boxSizing: "border-box",
          }}
        >
          Kaynaklar: AAE, Endodontic Diagnosis (2013) · AAE, Cracking the Cracked Tooth Code (2008) · AAE, Cracked Teeth and Vertical Root Fractures (2022) · Bender &amp; Seltzer, JADA 1961
          <div style={{ fontSize: 17, marginTop: 4 }}>Tüm kaynaklar açıklamada</div>
        </div>

        {/* ============ audio: the voice untouched, effects well underneath ============ */}
        <Audio src={staticFile(VOICE)} volume={1} />
        {SFX.map(([when, name, vol, dur], i) => (
          <Sequence key={i} from={Math.max(0, Math.round(when * FPS))} durationInFrames={dur ? Math.round(dur * FPS) : undefined} layout="none">
            <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
          </Sequence>
        ))}
      </AbsoluteFill>
    </LangCtx.Provider>
  );
};

void kf;
