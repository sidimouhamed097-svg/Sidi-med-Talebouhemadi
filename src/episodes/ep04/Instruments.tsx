import React from "react";

/**
 * Ep04 clinical instruments, drawn as precise technical illustrations (stainless steel, satin).
 * Each is drawn in local coordinates with its WORKING END at (0, 0) and the handle along +x,
 * so a scene only places the working end on the tooth and sets an angle.
 *  - MouthMirror: percussion is done with the END OF THE HANDLE (working end = handle end).
 *  - CottonPliers: college pliers holding a cotton pellet charged with refrigerant spray.
 *  - BiteStick: bite-test instrument (small pyramidal tip with a concavity for one cusp).
 */

const Steel: React.FC<{ id: string }> = ({ id }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stopColor="#f5f7f8" />
    <stop offset="0.35" stopColor="#b9c1c7" />
    <stop offset="0.55" stopColor="#7c868e" />
    <stop offset="0.8" stopColor="#d9dee2" />
    <stop offset="1" stopColor="#8a949b" />
  </linearGradient>
);

type P = { x: number; y: number; rot: number; opacity?: number; scale?: number };
const place = ({ x, y, rot, scale = 1 }: P) => `translate(${x} ${y}) rotate(${rot}) scale(${scale})`;

export const MouthMirror: React.FC<P> = (p) => (
  <g transform={place(p)} opacity={p.opacity ?? 1}>
    <defs>
      <Steel id="mmSteel" />
      <radialGradient id="mmGlass" cx="0.4" cy="0.35" r="0.7">
        <stop offset="0" stopColor="#ffffff" />
        <stop offset="0.5" stopColor="#c8d6dd" />
        <stop offset="1" stopColor="#6f8590" />
      </radialGradient>
    </defs>
    {/* hexagonal handle (end at the origin), knurled grip bands */}
    <path d="M0,-9 L330,-10 L330,10 L0,9 Q-6,0 0,-9 Z" fill="url(#mmSteel)" />
    {[60, 76, 92, 108, 124].map((x) => (
      <line key={x} x1={x} y1={-9.5} x2={x} y2={9.5} stroke="rgba(40,48,56,0.45)" strokeWidth={2} />
    ))}
    <line x1={2} y1={-3} x2={328} y2={-3} stroke="rgba(255,255,255,0.55)" strokeWidth={1.5} />
    {/* tapered shank, angled ~20° to the head */}
    <path d="M330,-6 L410,-5 L452,-20 L456,-13 L412,3 L330,6 Z" fill="url(#mmSteel)" />
    {/* mirror head */}
    <g transform="translate(476 -28) rotate(-20)">
      <ellipse cx={0} cy={0} rx={30} ry={30} fill="#8d979e" />
      <ellipse cx={0} cy={0} rx={25} ry={25} fill="url(#mmGlass)" />
      <ellipse cx={-8} cy={-9} rx={8} ry={4} fill="rgba(255,255,255,0.7)" transform="rotate(-30)" />
    </g>
  </g>
);

export const CottonPliers: React.FC<P & { frost?: number; t?: number }> = (p) => {
  const f = p.frost ?? 0;
  const t = p.t ?? 0;
  return (
    <g transform={place(p)} opacity={p.opacity ?? 1}>
      <defs>
        <Steel id="cpSteel" />
        <radialGradient id="pellet" cx="0.4" cy="0.35" r="0.75">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="0.7" stopColor="#eef2f4" />
          <stop offset="1" stopColor="#c9d3d8" />
        </radialGradient>
      </defs>
      {/* two beaks, bent ~25° near the tips, joined at the handle end */}
      <path d="M14,-8 L60,-7 L95,-24 L400,-34 L402,-26 L100,-14 L64,0 L16,-2 Z" fill="url(#cpSteel)" />
      <path d="M14,8 L60,7 L95,22 L400,30 L402,22 L100,12 L64,1 L16,2 Z" fill="url(#cpSteel)" opacity={0.92} />
      {[40, 50].map((x) => (
        <line key={x} x1={x} y1={-7} x2={x} y2={7} stroke="rgba(40,48,56,0.35)" strokeWidth={1.5} />
      ))}
      <path d="M398,-34 Q440,-4 398,30" fill="none" stroke="url(#cpSteel)" strokeWidth={7} />
      {/* cotton pellet with refrigerant (frost) */}
      <circle cx={0} cy={0} r={17} fill="url(#pellet)" />
      {f > 0 ? (
        <g opacity={f}>
          <circle cx={0} cy={0} r={22} fill="none" stroke="rgba(210,240,255,0.55)" strokeWidth={3} />
          {Array.from({ length: 14 }, (_, i) => {
            const a = (i / 14) * Math.PI * 2 + t * 0.6;
            const r = 26 + ((i * 37 + Math.floor(t * 20)) % 18);
            return <circle key={i} cx={Math.cos(a) * r} cy={Math.sin(a) * r - ((t * 30 + i * 7) % 24)} r={1.8 + (i % 3)} fill="rgba(225,245,255,0.7)" />;
          })}
        </g>
      ) : null}
    </g>
  );
};

export const BiteStick: React.FC<P> = (p) => (
  <g transform={place(p)} opacity={p.opacity ?? 1}>
    <defs>
      <linearGradient id="bsTip" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#fdf6e6" />
        <stop offset="1" stopColor="#d9c7a2" />
      </linearGradient>
      <Steel id="bsSteel" />
    </defs>
    {/* pyramidal tip with a small concavity that seats on one cusp */}
    <path d="M0,0 L34,-26 L62,-22 L62,22 L34,26 Z" fill="url(#bsTip)" stroke="rgba(0,0,0,0.25)" strokeWidth={1.5} />
    <path d="M4,0 Q14,-8 22,0 Q14,8 4,0 Z" fill="rgba(120,100,70,0.35)" />
    <path d="M62,-9 L360,-8 L360,8 L62,9 Z" fill="url(#bsSteel)" />
    <line x1={64} y1={-3} x2={358} y2={-3} stroke="rgba(255,255,255,0.5)" strokeWidth={1.5} />
  </g>
);
