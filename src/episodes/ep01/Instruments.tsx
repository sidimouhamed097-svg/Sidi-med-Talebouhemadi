import React from "react";
import { floorPoint, lerpPts, Pt } from "./geometry";
import { ramp, T, ToothState } from "./timeline";

/* Instruments live in the tooth's SVG space so they share the camera. */

const Metal: React.FC<{ id: string }> = ({ id }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stopColor="#f7f9fb" />
    <stop offset="0.22" stopColor="#c9d1d8" />
    <stop offset="0.5" stopColor="#8a96a1" />
    <stop offset="0.62" stopColor="#dfe5ea" />
    <stop offset="1" stopColor="#5d6873" />
  </linearGradient>
);

export const InstrumentDefs: React.FC = () => (
  <defs>
    <Metal id="metalA" />
    <linearGradient id="burG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stopColor="#6f5a2e" />
      <stop offset="0.5" stopColor="#f2d48a" />
      <stop offset="1" stopColor="#6f5a2e" />
    </linearGradient>
    <linearGradient id="handleG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#3a4654" />
      <stop offset="0.45" stopColor="#8b9aab" />
      <stop offset="1" stopColor="#1f2832" />
    </linearGradient>
    <radialGradient id="cureCone" cx="0.5" cy="0" r="1">
      <stop offset="0" stopColor="#9fe1ff" stopOpacity="0.95" />
      <stop offset="0.5" stopColor="#3aa8ff" stopOpacity="0.35" />
      <stop offset="1" stopColor="#3aa8ff" stopOpacity="0" />
    </radialGradient>
    <filter id="iShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="10" />
    </filter>
  </defs>
);

/** High-speed contra-angle handpiece; origin = bur tip. */
const Handpiece: React.FC<{ x: number; y: number; ang: number; spin: number; spray: number }> = ({ x, y, ang, spin, spray }) => {
  const stripes = Array.from({ length: 7 }, (_, i) => ((i * 10 + spin * 10) % 70) - 70);
  return (
    <g transform={`translate(${x} ${y}) rotate(${ang})`}>
      {/* drop shadow */}
      <g opacity={0.35} filter="url(#iShadow)" transform="translate(24 30)">
        <path d="M-40,-120 L640,-380 L660,-330 L-30,-70 Z" fill="#000" />
      </g>
      {/* neck */}
      <path d="M20,-128 L640,-392 C652,-396 668,-360 660,-350 L30,-72 Z" fill="url(#metalA)" />
      <path d="M40,-122 L600,-362" stroke="#ffffff" strokeOpacity={0.8} strokeWidth={3} />
      <rect x={330} y={-282} width={16} height={58} rx={4} transform="rotate(-23 338 -253)" fill="#5d6873" opacity={0.7} />
      {/* head */}
      <rect x={-40} y={-132} width={80} height={62} rx={20} fill="url(#metalA)" />
      <ellipse cx={0} cy={-131} rx={40} ry={10} fill="#eef2f5" />
      <ellipse cx={0} cy={-131} rx={24} ry={5} fill="#b9c3cc" />
      <rect x={-40} y={-80} width={80} height={10} rx={5} fill="#6b7783" />
      {/* bur shank + diamond head */}
      <rect x={-5} y={-72} width={10} height={36} fill="#cfd6dc" />
      <g>
        <rect x={-8} y={-38} width={16} height={38} rx={8} fill="url(#burG)" />
        {stripes.map((s, i) => (
          <rect key={i} x={-8} y={s / 2 - 2} width={16} height={3} fill="#3b2c10" opacity={0.35} />
        ))}
        <ellipse cx={0} cy={-2} rx={8} ry={5} fill="#d9b25d" />
      </g>
      {/* water spray mist */}
      {spray > 0.01
        ? Array.from({ length: 9 }, (_, i) => (
            <circle
              key={i}
              cx={-20 + ((i * 13 + spin * 40) % 60)}
              cy={-40 + ((i * 17 + spin * 70) % 50)}
              r={2 + (i % 3)}
              fill="#d6f1ff"
              opacity={spray * 0.45}
            />
          ))
        : null}
    </g>
  );
};

/** Spoon excavator; origin = spoon edge. */
const Excavator: React.FC<{ x: number; y: number; ang: number }> = ({ x, y, ang }) => (
  <g transform={`translate(${x} ${y}) rotate(${ang})`}>
    <g opacity={0.3} filter="url(#iShadow)" transform="translate(20 26)">
      <path d="M0,0 C20,-60 60,-120 170,-250 L560,-720 L580,-700 L190,-232 C90,-110 34,-50 12,4 Z" fill="#000" />
    </g>
    <path d="M-2,-4 C10,-60 50,-130 172,-262" fill="none" stroke="url(#metalA)" strokeWidth={9} strokeLinecap="round" />
    <path d="M2,-8 C14,-60 52,-124 170,-258" fill="none" stroke="#fff" strokeOpacity={0.7} strokeWidth={2} />
    <ellipse cx={0} cy={0} rx={13} ry={8} fill="#c9d1d8" stroke="#6d7883" strokeWidth={2} />
    <ellipse cx={-2} cy={-2} rx={7} ry={3.5} fill="#ffffff" opacity={0.8} />
    {/* handle with knurling */}
    <g transform="translate(172 -262) rotate(-50)">
      <rect x={0} y={-17} width={560} height={34} rx={17} fill="url(#handleG)" />
      {Array.from({ length: 22 }, (_, i) => (
        <rect key={i} x={60 + i * 20} y={-17} width={6} height={34} fill="#11161c" opacity={0.35} />
      ))}
      <rect x={10} y={-10} width={540} height={5} rx={2.5} fill="#fff" opacity={0.35} />
    </g>
  </g>
);

/** LED curing light guide; origin = tip centre. */
const CuringLight: React.FC<{ x: number; y: number; on: number }> = ({ x, y, on }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d="M-150,20 L150,20 L60,-10 L-60,-10 Z" fill="url(#cureCone)" opacity={0} />
    <path d="M-26,0 L26,0 L120,150 L-120,150 Z" fill="url(#cureCone)" opacity={on * 0.7} />
    <g transform="rotate(-38)">
      <rect x={-22} y={-470} width={44} height={470} rx={16} fill="url(#handleG)" />
      <rect x={-22} y={-40} width={44} height={40} rx={10} fill="#1d3550" />
      <rect x={-14} y={-466} width={8} height={420} rx={4} fill="#fff" opacity={0.3} />
      <ellipse cx={0} cy={-300} rx={90} ry={22} fill="#ff8a1f" opacity={0.75} />
      <ellipse cx={0} cy={-300} rx={90} ry={22} fill="none" stroke="#ffd2a1" strokeWidth={3} />
    </g>
    <ellipse cx={0} cy={2} rx={24} ry={8} fill="#cdeeff" opacity={0.4 + on * 0.6} />
  </g>
);

export const Instruments: React.FC<{ s: ToothState; t: number }> = ({ s, t }) => {
  const floor = floorPoint(s.cavity);

  /* ---- handpiece: hook approach, then the over-preparation ---- */
  const hookIn = ramp(t, 0, 2.4);
  const hookOut = ramp(t, T.why, T.why + 0.8);
  const dangerIn = ramp(t, T.tryRemove - 0.4, T.tryRemove + 0.15);
  const dangerOut = ramp(t, T.therefore - 0.2, T.therefore + 0.6);
  const OFF: Pt = [940, -260];
  let hp: Pt | null = null;
  if (t < T.why + 0.8) {
    // visible from the first frame, already gliding towards the fissure
    const START: Pt = [640, 120];
    const tip: Pt = t < 2.4 ? [500, 240] : [floor[0], floor[1] - 4];
    hp = lerpPts([START], [tip], hookIn)[0];
    hp = lerpPts([hp], [OFF], hookOut)[0];
  } else if (t > T.tryRemove - 0.4 && t < T.therefore + 0.6) {
    const tip: Pt = [floor[0], floor[1] - 4];
    hp = lerpPts([lerpPts([OFF], [tip], dangerIn)[0]], [OFF], dangerOut)[0];
  }
  const drilling =
    (t > 2.3 && t < T.why) || (t > T.tryRemove && t < 10.6) ? 1 : 0;

  /* ---- excavator: periphery first, then the central floor ---- */
  const exIn = ramp(t, T.someCases - 0.1, T.someCases + 0.45);
  const exOut = ramp(t, 15.95, 16.7);
  let ex: Pt | null = null;
  let exAng = -8;
  if (t > T.someCases - 0.1 && t < 16.7) {
    let tip: Pt;
    if (t < T.leaves) {
      // sweep the walls along the enamel-dentin junction: left ↔ right
      const u = (t - T.someCases) / (T.leaves - T.someCases);
      const side = Math.sin(u * Math.PI * 3);
      tip = [500 + side * 128, 330 + Math.abs(side) * 4];
      exAng = -8 + side * 10;
    } else {
      // small scoops on the central floor, stopping on the affected layer
      const k = Math.sin((t - T.leaves) * Math.PI * 2.2);
      tip = [500 + k * 30, floor[1] - 6 - Math.abs(k) * 10];
      exAng = -14 + k * 8;
    }
    ex = lerpPts([lerpPts([[880, -300]], [tip], exIn)[0]], [[880, -300]], exOut)[0];
  }

  /* ---- curing light ---- */
  const clIn = ramp(t, T.filling - 0.6, T.filling - 0.1);
  const clOut = ramp(t, T.cutFood - 0.4, T.cutFood + 0.3);
  const clY = 210 - 420 * (1 - clIn) - 420 * clOut;
  const clX = 500 + 320 * (1 - clIn) + 320 * clOut;

  return (
    <g>
      <InstrumentDefs />
      {ex ? <Excavator x={ex[0]} y={ex[1]} ang={exAng} /> : null}
      {hp ? <Handpiece x={hp[0]} y={hp[1]} ang={-4 + Math.sin(t * 2) * 2} spin={t * 30} spray={drilling} /> : null}
      {clIn > 0 && clOut < 1 ? <CuringLight x={clX} y={clY} on={s.cure} /> : null}
    </g>
  );
};
