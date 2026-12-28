import React from "react";
import { lerpPts, pointInPoly, smoothPath } from "../../studio";
import type { Pt } from "../../studio";
import {
  APEX_D, APEX_M, BLOCK, CANAL_D, CANAL_M, CARIES, CROWN_OUTER, DEJ, ENAMEL, IAN, NERVE_D, NERVE_M, PLEXUS, PREMOLAR, PREMOLAR_PULP, PULP, shift, TOOTH,
} from "./anatomy";
import { Cam, clamp01, H, mix, rng, sampler, viewBox, W } from "./kit";

/**
 * The molar-in-bone block: a cinematic 2.5D cut-away. The front face is the section, the top face
 * is the gum seen in perspective with the crown's far half rising out of it, the right face is
 * cortical bone. One renderer, driven by a clinical state, tells the whole disease story.
 */
export type ToothState = {
  caries: number; // 0..3 keyframe position
  inflam: number; // 0..1 pulpitis
  necFront: number; // 0..1 necrosis front from the roof (0) to the apices (1)
  flow: number; // blood-flow phase (s)
  pulse: number; // 0..1 nerve-signal intensity (pain)
  signalPhase: number; // seconds, drives impulse positions
  bacteria: number; // 0..1 colonisation of the pulp
  spread: number; // 0..1 progress down the canals
  exit: number; // 0..1 escape through the apex
  lesion: number; // 0..1 apical bone loss + inflammation
  abscess: number; // 0..1 pus collection
  uv: number; // 0..1 UV/violet reveal grade
  xray: number; // 0..1 radiograph look
  t: number; // seconds, for idle motion
};

const r = rng(7);
// Trabecular bone: marrow spaces as irregular rounded cells (fixed random network).
const TRAB: { x: number; y: number; d: string; sz: number }[] = Array.from({ length: 320 }, () => {
  const x = BLOCK.l - 860 + r() * (BLOCK.r - BLOCK.l + 1720);
  const y = BLOCK.top + 40 + r() * (BLOCK.bottom - BLOCK.top - 80);
  const sz = 7 + r() * 17;
  const n = 6;
  const pts: Pt[] = Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2;
    const rr = sz * (0.6 + r() * 0.6);
    return [x + Math.cos(a) * rr * 1.3, y + Math.sin(a) * rr];
  });
  return { x, y, d: smoothPath(pts), sz };
});
// Bacteria seeds (inside the pulp outline).
const BAC: { p: Pt; k: number; rod: boolean; a: number }[] = [];
{
  const rb = rng(31);
  while (BAC.length < 70) {
    const p: Pt = [430 + rb() * 220, 545 + rb() * 180];
    if (pointInPoly(p, PULP)) BAC.push({ p, k: rb(), rod: rb() > 0.45, a: rb() * 180 });
  }
}
const SAMPLE_M = sampler(CANAL_M);
const SAMPLE_D = sampler(CANAL_D);
const NERVE_SM = sampler([...NERVE_M].reverse());
const NERVE_SD = sampler([...NERVE_D].reverse());
const ART_M = sampler(shift(NERVE_M, 5));
const ART_D = sampler(shift(NERVE_D, 5));

const Bug: React.FC<{ p: Pt; rod: boolean; a: number; s: number; glow: number }> = ({ p, rod, a, s, glow }) =>
  rod ? (
    <g transform={`translate(${p[0]} ${p[1]}) rotate(${a}) scale(${s})`}>
      <rect x={-7} y={-3} width={14} height={6} rx={3} fill={mix("#7a4fb0", "#d7b3ff", glow)} />
      <rect x={-5} y={-1.6} width={8} height={1.6} rx={0.8} fill="#fff" opacity={0.45} />
    </g>
  ) : (
    <g transform={`translate(${p[0]} ${p[1]}) scale(${s})`}>
      <circle r={4.4} fill={mix("#6a4aa8", "#cfb0ff", glow)} />
      <circle cx={-1.4} cy={-1.4} r={1.4} fill="#fff" opacity={0.5} />
    </g>
  );

export const MolarBlock: React.FC<{ s: ToothState; cam: Cam; dim?: number }> = ({ s, cam, dim = 0 }) => {
  const tooth = smoothPath(TOOTH);
  const pulp = smoothPath(PULP);
  const front = 548 + s.necFront * 650; // y of the necrosis front
  const k = Math.max(0, Math.min(2.999, s.caries));
  const ki = Math.floor(k);
  const caries = smoothPath(lerpPts(CARIES[ki], CARIES[ki + 1], k - ki));
  const { l, r: R, top, bottom, dx, dy } = BLOCK;
  const xr = s.xray;
  const inflamCol = mix("#e7a39a", "#d1303b", s.inflam);
  const deadCol = "#5d4a3e";
  const pulseOn = s.pulse;
  const lesionR = 60 + 40 * s.lesion;

  return (
    <svg width={W} height={H} viewBox={viewBox(cam)} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="mbEnamel" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#ffffff" />
          <stop offset="55%" stopColor="#e6eef4" />
          <stop offset="100%" stopColor="#aab9c6" />
        </linearGradient>
        <radialGradient id="mbDentin" cx="0.45" cy="0.3" r="0.8">
          <stop offset="0%" stopColor="#f7e8cf" />
          <stop offset="70%" stopColor="#e5cca5" />
          <stop offset="100%" stopColor="#c7a577" />
        </radialGradient>
        <linearGradient id="mbPulpU" x1="0" y1="548" x2="0" y2="1198" gradientUnits="userSpaceOnUse">
          <stop offset={0} stopColor={s.necFront > 0.001 ? deadCol : inflamCol} />
          <stop offset={clamp01(s.necFront - 0.001)} stopColor={s.necFront > 0.001 ? deadCol : inflamCol} />
          <stop offset={clamp01(s.necFront + 0.08)} stopColor={inflamCol} />
          <stop offset={1} stopColor={inflamCol} />
        </linearGradient>
        <linearGradient id="mbBone" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#efe2cf" />
          <stop offset="100%" stopColor="#d4bfa2" />
        </linearGradient>
        <linearGradient id="mbSide" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#c6ad8d" />
          <stop offset="100%" stopColor="#8d7458" />
        </linearGradient>
        <linearGradient id="mbGumTop" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#c9706f" />
          <stop offset="100%" stopColor="#e3928c" />
        </linearGradient>
        <radialGradient id="mbCaries" cx="0.5" cy="0.25" r="0.8">
          <stop offset="0%" stopColor="#2a160c" />
          <stop offset="70%" stopColor="#5b3417" />
          <stop offset="100%" stopColor="#8a5a2a" />
        </radialGradient>
        <radialGradient id="mbLesion" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0%" stopColor="#3a1a1a" stopOpacity={0.95} />
          <stop offset="60%" stopColor="#7a2a2a" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#c0392b" stopOpacity={0} />
        </radialGradient>
        <radialGradient id="mbPus" cx="0.45" cy="0.4" r="0.6">
          <stop offset="0%" stopColor="#f4ecc4" />
          <stop offset="70%" stopColor="#d9c787" />
          <stop offset="100%" stopColor="#a99752" />
        </radialGradient>
        <radialGradient id="mbGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0%" stopColor="#ff4a4a" stopOpacity={0.6} />
          <stop offset="100%" stopColor="#ff4a4a" stopOpacity={0} />
        </radialGradient>
        <filter id="mbSoft" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={6} />
        </filter>
        <filter id="mbGlowF" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={3} result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <clipPath id="mbBoneClip">
          <rect x={l - 860 * (xr > 0.01 ? 1 : 0)} y={top} width={R - l + 1720 * (xr > 0.01 ? 1 : 0)} height={bottom - top} />
        </clipPath>
        <clipPath id="mbPulpClip">
          <path d={pulp} />
        </clipPath>
        <clipPath id="mbToothClip">
          <path d={tooth} />
        </clipPath>
      </defs>

      {/* backdrop: deep anatomical studio */}
      <rect x={-800} y={-800} width={2800} height={3600} fill={mix("#0a1220", "#04070d", xr)} />
      <ellipse cx={560} cy={820} rx={700} ry={760} fill={mix("#1c3550", "#0e2a33", xr)} opacity={0.6} />

      {/* ---------- block: top face (gum in perspective) and right face (cortex) ---------- */}
      <path d={`M${l} ${top} L${l + dx} ${top + dy} L${R + dx} ${top + dy} L${R} ${top} Z`} fill="url(#mbGumTop)" opacity={1 - xr} />
      <path d={`M${R} ${top} L${R + dx} ${top + dy} L${R + dx} ${bottom + dy} L${R} ${bottom} Z`} fill="url(#mbSide)" opacity={1 - xr} />
      {/* far half of the crown, rising out of the gum (gives the cut its depth) */}
      {Array.from({ length: 9 }, (_, i) => {
        const kk = 0.42 * (1 - i / 8);
        return <path key={i} d={smoothPath(shift(CROWN_OUTER, dx * kk, dy * kk))} fill={mix("#9fb0bf", "#e9f0f4", i / 8)} opacity={1 - xr} />;
      })}

      {/* ---------- front face: bone section ---------- */}
      {xr > 0.01 ? <rect x={l - 860} y={top} width={R - l + 1720} height={bottom - top} fill="#9fb3b5" opacity={xr} /> : null}
      <rect x={l} y={top} width={R - l} height={bottom - top} fill={xr > 0 ? mix("#efe2cf", "#9fb3b5", xr) : "url(#mbBone)"} />
      <g clipPath="url(#mbBoneClip)">
        {TRAB.map((b, i) => {
          if (xr < 0.01 && (b.x < l - 20 || b.x > R + 20)) return null;
          const dM = Math.hypot(b.x - APEX_M[0], b.y - APEX_M[1]);
          const lost = clamp01((lesionR + 30 - dM) / 60) * s.lesion;
          return <path key={i} d={b.d} fill={mix("#b49b7c", "#6f8789", xr)} opacity={0.42 * (1 - lost)} />;
        })}
        {/* cortical plates */}
        <rect x={l - 860} y={bottom - 46} width={R - l + 1720} height={46} fill={mix("#f6ecdc", "#c3d2d2", xr)} />
        <rect x={l - 860} y={top} width={R - l + 1720} height={16} fill={mix("#f3e6d2", "#b8c9c9", xr)} />
        {/* inferior alveolar canal with nerve, artery, vein */}
        <path d={smoothPath(IAN, 1)} fill="none" stroke={mix("#5b4636", "#3d5357", xr)} strokeWidth={62} strokeLinecap="round" />
        <path d={smoothPath(IAN, 1)} fill="none" stroke={mix("#f3e6d2", "#d3e0e0", xr)} strokeWidth={70} strokeOpacity={0.35} strokeLinecap="round" />
        <path d={smoothPath(shift(IAN, 0, -12), 1)} fill="none" stroke="#e8c25a" strokeWidth={13} opacity={(1 - xr) * (1 - 0.6 * s.necFront * 0)} />
        <path d={smoothPath(shift(IAN, 0, 6), 1)} fill="none" stroke="#c83a3f" strokeWidth={8} opacity={1 - xr} />
        <path d={smoothPath(shift(IAN, 0, 18), 1)} fill="none" stroke="#4f5fc4" strokeWidth={8} opacity={1 - xr} />
        {/* apical lesion: radiolucency + inflammation */}
        <g opacity={s.lesion * (1 - xr)}>
          <ellipse cx={APEX_M[0]} cy={APEX_M[1] + 6} rx={lesionR} ry={lesionR * 0.85} fill="url(#mbLesion)" />
          <ellipse cx={APEX_D[0]} cy={APEX_D[1] + 6} rx={lesionR * 0.6} ry={lesionR * 0.5} fill="url(#mbLesion)" opacity={0.75} />
          <ellipse cx={APEX_M[0]} cy={APEX_M[1] + 6} rx={lesionR * 1.5} ry={lesionR * 1.3} fill="url(#mbGlow)" opacity={(0.5 + 0.2 * Math.sin(s.t * 6)) * (1 - xr)} />
        </g>
      </g>
      {/* gingiva section: hugs the neck of the tooth, straight at the block edges */}
      <g opacity={1 - xr}>
        <path d={`M${l} ${top - 6} L330 ${top - 8} C360 ${top - 22} 372 ${top - 40} 378 ${top - 40} C384 ${top} 386 ${top + 40} 382 ${top + 62} C340 ${top + 70} 200 ${top + 70} ${l} ${top + 66} Z`} fill="#e08d88" />
        <path d={`M${R} ${top - 6} L750 ${top - 8} C720 ${top - 22} 708 ${top - 40} 702 ${top - 40} C696 ${top} 694 ${top + 40} 698 ${top + 62} C740 ${top + 70} 880 ${top + 70} ${R} ${top + 66} Z`} fill="#e08d88" />
      </g>
      {/* radiograph-only: neighbouring teeth and the dark apical radiolucency */}
      {xr > 0.01 ? (
        <g opacity={xr}>
          <g transform="translate(372 0) scale(1 0.97)">
            <path d={tooth} fill="none" stroke="#eef6f6" strokeWidth={26} opacity={0.5} />
            <path d={tooth} fill="none" stroke="#203034" strokeWidth={12} />
            <path d={tooth} fill="#dfe8e8" />
            <path d={smoothPath(ENAMEL)} fill="#ffffff" />
            <path d={pulp} fill="#2a3e42" />
          </g>
          <g transform="translate(-300 20)">
            <path d={smoothPath(PREMOLAR)} fill="none" stroke="#eef6f6" strokeWidth={26} opacity={0.5} />
            <path d={smoothPath(PREMOLAR)} fill="none" stroke="#203034" strokeWidth={12} />
            <path d={smoothPath(PREMOLAR)} fill="#dfe8e8" />
            <path d="M458 600 L466 520 C480 492 500 470 540 452 C580 470 600 492 614 520 L622 600 C590 590 490 590 458 600 Z" fill="#ffffff" />
            <path d={smoothPath(PREMOLAR_PULP)} fill="#2a3e42" />
          </g>
          <ellipse cx={APEX_M[0]} cy={APEX_M[1] + 8} rx={lesionR * 1.05} ry={lesionR * 0.9} fill="#16262a" opacity={0.85 * s.lesion} filter="url(#mbSoft)" />
        </g>
      ) : null}

      {/* ---------- tooth: lamina dura, PDL, then the tooth itself ---------- */}
      <path d={tooth} fill="none" stroke={mix("#fbf3e6", "#eef6f6", xr)} strokeWidth={30} />
      <path d={tooth} fill="none" stroke={mix("#b77f73", "#203034", xr)} strokeWidth={14} />
      <path d={tooth} fill={xr > 0 ? mix("#e5cca5", "#e9f0f0", xr) : "url(#mbDentin)"} />
      {/* dentinal tubules */}
      <g clipPath="url(#mbToothClip)" opacity={0.22 * (1 - xr)}>
        {Array.from({ length: 34 }, (_, i) => {
          const x = 390 + i * 9.5;
          return <path key={i} d={`M${x} 520 C${x + 10} 600 ${x - 6} 700 ${x + 4} 820`} fill="none" stroke="#b08a5a" strokeWidth={1.6} />;
        })}
      </g>
      <path d={smoothPath(ENAMEL)} fill={xr > 0 ? mix("#f4f8fb", "#ffffff", xr) : "url(#mbEnamel)"} />
      <path d={smoothPath(DEJ)} fill="none" stroke="#c9b08a" strokeWidth={2} opacity={0.6 * (1 - xr)} />
      {/* enamel sheen */}
      <path d="M410 500 C440 470 470 460 495 470" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" opacity={0.7 * (1 - xr)} />

      {/* caries */}
      <path d={caries} fill={xr > 0 ? mix("#5b3417", "#24363a", xr) : "url(#mbCaries)"} />
      <path d={caries} fill="none" stroke="#a87a3e" strokeWidth={10} opacity={0.35 * (1 - xr)} filter="url(#mbSoft)" />

      {/* ---------- pulp ---------- */}
      <path d={pulp} fill={xr > 0 ? mix(inflamCol, "#1f3236", xr) : "url(#mbPulpU)"} />
      <g clipPath="url(#mbPulpClip)" opacity={1 - xr}>
        {/* odontoblast layer */}
        <path d={pulp} fill="none" stroke="#f0c3b5" strokeWidth={6} opacity={0.5 * (1 - s.necFront)} />
        {/* inflammation: swollen glow */}
        <path d={pulp} fill="#ff6a5a" opacity={0.25 * s.inflam * (0.75 + 0.25 * Math.sin(s.t * 9))} filter="url(#mbSoft)" />
        {/* vessels + nerve */}
        {[NERVE_M, NERVE_D].map((n, i) => {
          const art = shift(n, 5);
          const vein = shift(n, -5);
          const vw = 3.4 + 2.6 * s.inflam;
          return (
            <g key={i}>
              <path d={smoothPath(art, 1)} fill="none" stroke="#c42a35" strokeWidth={vw} />
              <path d={smoothPath(vein, 1)} fill="none" stroke="#4c56b8" strokeWidth={vw} />
              <path d={smoothPath(n, 1)} fill="none" stroke="#f4d26b" strokeWidth={3.2} />
            </g>
          );
        })}
        {PLEXUS.map((p, i) => (
          <path key={i} d={smoothPath(p, 1)} fill="none" stroke="#f4d26b" strokeWidth={2} opacity={0.85} />
        ))}
        {/* blood flow: cells travelling up the arteries (stop where the pulp has died) */}
        {[ART_M, ART_D].map((sm, j) =>
          Array.from({ length: 12 }, (_, i) => {
            const u = (i / 12 + s.flow * 0.22 + j * 0.37) % 1;
            const { p } = sm(1 - u);
            const alive = p[1] > front + 10 ? 1 : 0;
            return <circle key={`${j}-${i}`} cx={p[0]} cy={p[1]} r={2.6} fill="#ff6b6b" opacity={alive * 0.9} />;
          }),
        )}
        {/* necrosis: dead tissue texture above the front */}
        <g opacity={s.necFront > 0 ? 1 : 0}>
          <rect x={400} y={540} width={300} height={Math.max(0, front - 540)} fill="#2e241f" opacity={0.35} />
          {Array.from({ length: 26 }, (_, i) => {
            const x = 430 + ((i * 37) % 220);
            const y = 560 + ((i * 53) % 620);
            return y < front ? <circle key={i} cx={x} cy={y} r={3 + (i % 4)} fill="#1d1612" opacity={0.35} /> : null;
          })}
        </g>
        {/* dead nerve/vessels drawn grey above the front */}
        <g opacity={s.necFront > 0 ? 1 : 0}>
          <clipPath id="mbDeadClip">
            <rect x={380} y={520} width={340} height={Math.max(0, front - 520)} />
          </clipPath>
          <g clipPath="url(#mbDeadClip)">
            <rect x={380} y={520} width={340} height={700} fill={deadCol} opacity={0.75} />
            {[NERVE_M, NERVE_D, ...PLEXUS].map((n, i) => (
              <path key={i} d={smoothPath(n, 1)} fill="none" stroke="#7d6a5c" strokeWidth={3} opacity={0.8} />
            ))}
          </g>
        </g>
      </g>
      <path d={pulp} fill="none" stroke={mix("#8a3d35", "#0f1c1f", xr)} strokeWidth={2} opacity={0.6} />

      {/* ---------- nerve impulses: pain signals racing from the pulp to the jaw nerve ---------- */}
      {pulseOn > 0.01 && xr < 0.5
        ? [NERVE_SM, NERVE_SD].map((sm, j) =>
            [0, 0.33, 0.66].map((o, i) => {
              const u = (s.signalPhase * 1.6 + o + j * 0.17) % 1;
              const { p } = sm(u);
              const alive = p[1] > front ? 1 : 0;
              return (
                <g key={`${j}-${i}`} opacity={pulseOn * alive} filter="url(#mbGlowF)">
                  <circle cx={p[0]} cy={p[1]} r={9} fill="#fff6c8" opacity={0.35} />
                  <circle cx={p[0]} cy={p[1]} r={4.5} fill="#ffffff" />
                </g>
              );
            }),
          )
        : null}

      {/* UV grade: the world sinks into dark violet so the bacteria glow */}
      <rect x={-800} y={-800} width={2800} height={3600} fill="#06021a" opacity={0.72 * s.uv * (1 - xr)} />
      {s.uv > 0 ? <path d={pulp} fill="#8a4dff" opacity={0.22 * s.uv * s.bacteria} filter="url(#mbSoft)" /> : null}

      {/* ---------- bacteria: colonise the dead pulp, stream down the canals, escape the apex ---------- */}
      {s.bacteria > 0 ? (
        <g>
          {BAC.map((b, i) => {
            const on = clamp01(s.bacteria * 1.4 - b.k * 0.5);
            if (on <= 0) return null;
            const wob: Pt = [b.p[0] + Math.sin(s.t * 3 + i) * 2, b.p[1] + Math.cos(s.t * 2.5 + i) * 2];
            return <Bug key={i} p={wob} rod={b.rod} a={b.a + s.t * 20} s={0.9 + 0.5 * on} glow={s.uv} />;
          })}
          {[SAMPLE_M, SAMPLE_D].map((sm, j) =>
            Array.from({ length: 16 }, (_, i) => {
              const u = (i + 0.5) / 16;
              if (u > s.spread) return null;
              const { p, a } = sm(u);
              const jit = Math.sin(i * 12.9 + j) * 4;
              return <Bug key={`${j}-${i}`} p={[p[0] + jit, p[1] + Math.sin(s.t * 4 + i) * 2]} rod={i % 2 === 0} a={(a * 180) / Math.PI} s={1} glow={s.uv} />;
            }),
          )}
          {[APEX_M, APEX_D].map((ap, j) =>
            Array.from({ length: j === 0 ? 22 : 10 }, (_, i) => {
              const ang = (i / (j === 0 ? 22 : 10)) * Math.PI * 2 + i;
              const rr = (16 + (i % 5) * 12) * s.exit;
              if (s.exit <= 0.02) return null;
              return (
                <Bug
                  key={`a${j}-${i}`}
                  p={[ap[0] + Math.cos(ang) * rr * 1.2, ap[1] + 14 + Math.sin(ang) * rr * 0.9]}
                  rod={i % 3 === 0}
                  a={i * 40 + s.t * 30}
                  s={0.9}
                  glow={s.uv}
                />
              );
            }),
          )}
        </g>
      ) : null}

      {/* ---------- abscess: a pus collection at the mesial apex, walled by inflamed tissue ---------- */}
      {s.abscess > 0 ? (
        <g transform={`translate(${APEX_M[0] - 4} ${APEX_M[1] + 22}) scale(${s.abscess * (1 + 0.035 * Math.sin(s.t * 6))})`}>
          <path d={smoothPath([[-70, -6], [-52, -44], [-8, -50], [36, -40], [70, -6], [58, 34], [14, 54], [-38, 46]])} fill="#b8333a" opacity={0.45} filter="url(#mbSoft)" />
          <path d={smoothPath([[-56, -4], [-40, -34], [-6, -40], [30, -30], [54, -4], [44, 26], [10, 40], [-30, 34]])} fill="url(#mbPus)" opacity={0.82} />
          <ellipse cx={-12} cy={-16} rx={16} ry={7} fill="#fff" opacity={0.3} />
          {[[-20, 8], [10, 14], [26, -6], [-4, -8]].map(([x, y], i) => (
            <circle key={i} cx={x} cy={y} r={3} fill="#f8eec0" opacity={0.7} />
          ))}
        </g>
      ) : null}

      {/* x-ray grain + cool tint */}
      {xr > 0 ? <rect x={-800} y={-800} width={2800} height={3600} fill="#7fd6e0" opacity={0.08 * xr} style={{ mixBlendMode: "screen" }} /> : null}
      <rect x={-800} y={-800} width={2800} height={3600} fill="#000" opacity={dim} />
    </svg>
  );
};

