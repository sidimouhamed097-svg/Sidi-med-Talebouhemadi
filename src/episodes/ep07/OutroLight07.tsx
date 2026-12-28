import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../fonts";
import { OUTRO_SECONDS } from "../../components/brand/DtSidiOutro";

/**
 * Ep07 light version of the approved Dt Sidi outro (the owner asked for no dark backgrounds in Ep07).
 * Same portrait, choreography, text and icons as src/components/brand/DtSidiOutro.tsx (unchanged);
 * only the palette is light: ivory/ice background, navy type, gold ring.
 * Original notes: Dt Sidi personal-branding outro (≈3 s), reusable in every episode.
 *
 * Put it in a <Sequence from={…} durationInFrames={OUTRO_FRAMES}> that starts on the
 * narration's final words. It fades in over whatever plays underneath, so the
 * episode's last shot dissolves into it. Time inside is relative to the sequence.
 */

export type OutroLight07Props = {
  /** RGBA cut-out portrait in public/ (see scripts/prepare_portrait.py). */
  portrait?: string;
  name?: string;
  subtitle?: string;
  tagline?: string;
  /** Play the outro sound (public/sfx/outro.wav). */
  sfx?: boolean;
  sfxVolume?: number;
  /** Translated versions only: labels for احفظ / شارك / تابع, in that order. */
  labels?: [string, string, string];
  /** Translated versions only: set the tagline and labels in the Latin face, left-to-right. */
  latin?: boolean;
};

const NAVY_DEEP = "#e7eef7";
const NAVY = "#fbfcfe";
const INK = "#0d1d36";
const GOLD = "#d8b878";
const BLUE = "#7fb2ff";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const r = (s: number, a: number, b: number, e: (x: number) => number = ease) => interpolate(s, [a, b], [0, 1], { ...clamp, easing: e });

// Line icons, each stroke normalised (pathLength 1) so it can be drawn on.
const ICONS: { ar: string; d: React.ReactNode }[] = [
  { ar: "احفظ", d: <path pathLength={1} d="M20 12h24v40L32 43 20 52Z" /> },
  { ar: "شارك", d: <path pathLength={1} d="M12 31 52 13 41 52 31 35Z M31 35 52 13" /> },
  {
    ar: "تابع",
    d: (
      <>
        <circle pathLength={1} cx={27} cy={23} r={9} />
        <path pathLength={1} d="M11 51c2-10 9-15 16-15s14 5 16 15" />
        <path pathLength={1} d="M48 20v14 M41 27h14" />
      </>
    ),
  },
];

export const OutroLight07: React.FC<OutroLight07Props> = ({
  portrait = "brand/dt-sidi-portrait.png",
  name = "Dt Sidi",
  subtitle = "Dental Education",
  tagline = "معلومات ونصائح لصحة الفم والأسنان",
  sfx = true,
  sfxVolume = 0.32,
  labels,
  latin = false,
}) => {
  const frame = useCurrentFrame();
  const { fps, width: W } = useVideoConfig();
  const s = frame / fps;

  // --- choreography (seconds) ---
  const bg = r(s, 0, 0.55, Easing.inOut(Easing.cubic));
  const glow = r(s, 0.1, 1.1);
  const ring = r(s, 0.25, 1.35, Easing.inOut(Easing.cubic));
  const enter = r(s, 0.12, 0.95);
  const nameIn = r(s, 0.55, 1.25);
  const line = r(s, 0.85, 1.45);
  const subIn = r(s, 1.0, 1.5);
  const tagIn = r(s, 1.15, 1.7);
  const shine = r(s, 1.1, 2.3, Easing.inOut(Easing.quad));
  const drift = s / OUTRO_SECONDS; // slow, continuous camera move

  // camera: gentle push-in; layers move at different rates for depth
  const camX = -10 + 20 * drift;
  const camY = 6 - 12 * drift;

  const CX = W / 2;
  const HEAD_Y = 520;

  return (
    <AbsoluteFill style={{ opacity: bg }}>
      {/* ---------- background: midnight navy, soft gold and blue light ---------- */}
      <AbsoluteFill style={{ background: `radial-gradient(120% 75% at 50% 32%, ${NAVY} 0%, #f1f5fa 45%, ${NAVY_DEEP} 100%)` }} />
      <AbsoluteFill style={{ transform: `translate(${-camX * 1.6}px, ${-camY * 1.6}px) scale(1.06)` }}>
        <div
          style={{
            position: "absolute",
            left: 620 - 40 * drift,
            top: -160,
            width: 760,
            height: 760,
            borderRadius: "50%",
            background: `radial-gradient(circle, rgba(216,184,120,0.26) 0%, rgba(216,184,120,0.08) 38%, transparent 70%)`,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: -320 + 30 * drift,
            top: 620,
            width: 900,
            height: 900,
            borderRadius: "50%",
            background: `radial-gradient(circle, rgba(90,150,255,0.16) 0%, rgba(90,150,255,0.05) 40%, transparent 70%)`,
          }}
        />
        {/* faint architectural light lines for depth */}
        <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(90deg, rgba(13,29,54,0.025) 0 1px, transparent 1px 135px)" }} />
      </AbsoluteFill>

      {/* ---------- glow + gold ring behind the portrait ---------- */}
      <AbsoluteFill style={{ transform: `translate(${-camX * 0.6}px, ${-camY * 0.6}px)` }}>
        <div
          style={{
            position: "absolute",
            left: CX - 470,
            top: HEAD_Y - 470,
            width: 940,
            height: 940,
            borderRadius: "50%",
            opacity: glow,
            transform: `scale(${0.8 + 0.2 * glow})`,
            background: `radial-gradient(circle, rgba(127,178,255,0.30) 0%, rgba(90,140,255,0.10) 36%, rgba(216,184,120,0.10) 52%, transparent 70%)`,
          }}
        />
        <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="outroRing07" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={GOLD} stopOpacity={0.9} />
              <stop offset="55%" stopColor={GOLD} stopOpacity={0.25} />
              <stop offset="100%" stopColor={BLUE} stopOpacity={0.6} />
            </linearGradient>
          </defs>
          <circle
            cx={CX}
            cy={HEAD_Y}
            r={372}
            fill="none"
            stroke="url(#outroRing07)"
            strokeWidth={2.5}
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - ring}
            transform={`rotate(${-120 + 30 * drift} ${CX} ${HEAD_Y})`}
            opacity={0.85}
          />
          <circle cx={CX} cy={HEAD_Y} r={398} fill="none" stroke={GOLD} strokeOpacity={0.14 * ring} strokeWidth={1} />
        </svg>
      </AbsoluteFill>

      {/* ---------- portrait ---------- */}
      <AbsoluteFill style={{ transform: `translate(${-camX * 0.25}px, ${-camY * 0.25}px)` }}>
        <div
          style={{
            position: "absolute",
            left: CX - 500,
            top: 205,
            width: 1000,
            height: 1000,
            opacity: enter,
            transform: `translateY(${(1 - enter) * 80}px) scale(${1.07 - 0.07 * enter + 0.025 * drift})`,
            transformOrigin: "50% 40%",
            filter: `blur(${(1 - enter) * 8}px) drop-shadow(0 18px 30px rgba(13,29,54,${0.18 * enter})) drop-shadow(-8px -6px 22px rgba(216,184,120,${0.16 * enter}))`,
          }}
        >
          <Img src={staticFile(portrait)} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
          {/* soft gold key light from the upper right, blue fill from the left */}
          <AbsoluteFill
            style={{
              background: "linear-gradient(115deg, rgba(90,140,255,0.10) 0%, transparent 40%, transparent 62%, rgba(216,184,120,0.12) 100%)",
              mixBlendMode: "soft-light",
              WebkitMaskImage: `url(${staticFile(portrait)})`,
              WebkitMaskSize: "contain",
              WebkitMaskRepeat: "no-repeat",
              WebkitMaskPosition: "center",
            }}
          />
        </div>
        {/* floor fade so the portrait settles into the navy */}
        <div style={{ position: "absolute", left: 0, top: 900, width: W, height: 620, background: `linear-gradient(180deg, transparent 0%, ${NAVY_DEEP}d8 42%, ${NAVY_DEEP}c0 62%, transparent 100%)` }} />
      </AbsoluteFill>

      {/* ---------- typography ---------- */}
      <AbsoluteFill style={{ transform: `translate(${camX * 0.15}px, 0)` }}>
        <div style={{ position: "absolute", top: 1075, width: W, display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div
            style={{
              fontFamily: serif,
              fontWeight: 700,
              fontSize: 150,
              lineHeight: 1.05,
              direction: "ltr",
              letterSpacing: 2 + 14 * (1 - nameIn),
              opacity: nameIn,
              transform: `translateY(${(1 - nameIn) * 30}px)`,
              filter: `blur(${(1 - nameIn) * 10}px) drop-shadow(0 8px 20px rgba(13,29,54,0.18))`,
              backgroundImage: `linear-gradient(100deg, ${INK} 0%, ${INK} ${shine * 130 - 25}%, #b8913f ${shine * 130 - 12}%, ${INK} ${shine * 130}%, ${INK} 100%)`,
              WebkitBackgroundClip: "text",
              backgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            {name}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: 14, opacity: line }}>
            <div style={{ height: 1.5, width: 150 * line, background: `linear-gradient(90deg, transparent, ${GOLD})` }} />
            <div style={{ width: 7, height: 7, transform: "rotate(45deg)", background: GOLD }} />
            <div style={{ height: 1.5, width: 150 * line, background: `linear-gradient(90deg, ${GOLD}, transparent)` }} />
          </div>
          <div
            style={{
              marginTop: 20,
              fontFamily: sans,
              fontWeight: 500,
              fontSize: 36,
              letterSpacing: 9 + 5 * (1 - subIn),
              textTransform: "uppercase",
              color: "#8a6a2a",
              direction: "ltr",
              opacity: subIn,
              transform: `translateY(${(1 - subIn) * 18}px)`,
            }}
          >
            {subtitle}
          </div>
          <div
            style={{
              marginTop: 22,
              fontFamily: latin ? sans : arabic,
              fontWeight: 500,
              fontSize: latin ? 38 : 42,
              lineHeight: 1.5,
              color: "rgba(13,29,54,0.82)",
              direction: latin ? "ltr" : "rtl",
              opacity: tagIn,
              transform: `translateY(${(1 - tagIn) * 18}px)`,
            }}
          >
            {tagline}
          </div>
        </div>

        {/* ---------- احفظ — شارك — تابع ---------- */}
        <div style={{ position: "absolute", top: 1585, width: W, display: "flex", justifyContent: "center", alignItems: "flex-start", direction: "rtl", gap: 30 }}>
          {ICONS.map((it, i) => {
            const k = r(s, 1.6 + i * 0.2, 2.15 + i * 0.2);
            const draw = r(s, 1.65 + i * 0.2, 2.3 + i * 0.2, Easing.inOut(Easing.cubic));
            return (
              <React.Fragment key={it.ar}>
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8, opacity: k, transform: `translateY(${(1 - k) * 26}px)` }}>
                  <div
                    style={{
                      width: 104,
                      height: 104,
                      borderRadius: "50%",
                      border: `1.5px solid rgba(216,184,120,${0.25 + 0.45 * k})`,
                      background: "radial-gradient(circle at 50% 30%, #ffffff, rgba(255,255,255,0.7))",
                      boxShadow: `0 ${10 * k}px ${26 * k}px rgba(13,29,54,0.10)`,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <svg width={58} height={58} viewBox="0 0 64 64">
                      <g fill="none" stroke={INK} strokeWidth={3.6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1} strokeDashoffset={1 - draw}>
                        {it.d}
                      </g>
                    </svg>
                  </div>
                  <div style={{ fontFamily: latin ? sans : arabicDisplay, fontWeight: latin ? 700 : 800, fontSize: latin ? 34 : 44, color: INK, lineHeight: 1.5 }}>{labels ? labels[i] : it.ar}</div>
                </div>
                {i < ICONS.length - 1 ? (
                  <div style={{ fontFamily: sans, fontSize: 40, color: GOLD, opacity: 0.6 * k, marginTop: 30, transform: `scaleX(${k})` }}>—</div>
                ) : null}
              </React.Fragment>
            );
          })}
        </div>
      </AbsoluteFill>

      {/* light grain-free vignette */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 60%, rgba(13,29,54,0.10) 100%)" }} />

      {sfx ? <Audio src={staticFile("sfx/outro.wav")} volume={sfxVolume} /> : null}
    </AbsoluteFill>
  );
};
