import React from "react";
import { arabic, sans } from "../../studio";

/**
 * The episode's through-line: a pain-signal monitor. The trace spikes with every throb, flatlines
 * when the nerve dies, and a second trace — infection — keeps rising under the silence.
 */
export type SignalFn = (t: number) => { pain: number; rate: number; infection: number };

const ecg = (ph: number) => {
  // one heartbeat-like pain spike per period (phase 0..1)
  const g = (c: number, w: number, a: number) => a * Math.exp(-(((ph - c) / w) ** 2));
  return g(0.1, 0.04, 0.18) - g(0.19, 0.012, 0.25) + g(0.22, 0.014, 1) - g(0.25, 0.014, 0.35) + g(0.45, 0.06, 0.28);
};

export const Monitor: React.FC<{ t: number; v: number; sig: SignalFn; showInfection: number }> = ({ t, v, sig, showInfection }) => {
  if (v <= 0.001) return null;
  const w = 900;
  const h = 150;
  const span = 3;
  const N = 220;
  let phase = 0;
  const pts: string[] = [];
  const inf: string[] = [];
  // integrate phase over the visible window so the rate can change smoothly
  const t0 = t - span;
  const dt = span / N;
  let ph = 0;
  for (let i = 0; i <= N; i++) {
    const tt = t0 + i * dt;
    const s = sig(tt);
    ph += dt / s.rate;
    phase = ph % 1;
    const n = Math.sin(tt * 53) * 0.02 + Math.sin(tt * 31) * 0.015;
    const y = h * 0.62 - (s.pain * ecg(phase) + n) * h * 0.5;
    const x = (i / N) * w;
    pts.push(`${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`);
    const iy = h * 0.92 - s.infection * h * 0.62 - Math.sin(tt * 4) * 3 * s.infection;
    inf.push(`${i ? "L" : "M"}${x.toFixed(1)} ${iy.toFixed(1)}`);
  }
  const now = sig(t);
  const flat = now.pain < 0.05;
  const head = pts[pts.length - 1].slice(1).split(" ").map(Number);
  return (
    <div
      style={{
        position: "absolute",
        left: 90,
        top: 168,
        width: w,
        padding: "16px 0 10px",
        borderRadius: 30,
        background: "rgba(6,10,20,0.55)",
        border: "1.5px solid rgba(255,255,255,0.14)",
        boxShadow: "0 20px 60px rgba(0,0,0,0.45)",
        opacity: v,
        transform: `translateY(${(1 - v) * -24}px)`,
        overflow: "hidden",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0 26px", direction: "rtl" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: arabic, fontWeight: 700, fontSize: 32, color: "#fff" }}>
          <div style={{ width: 14, height: 14, borderRadius: 7, background: flat ? "#7d8796" : "#ff4d4d", boxShadow: flat ? "none" : "0 0 14px #ff4d4d" }} />
          إشارة الألم
          <span style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, opacity: 0.6, direction: "ltr" }}>Pain signal</span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 10, fontFamily: arabic, fontWeight: 700, fontSize: 28, color: "#c9a7ff", opacity: showInfection }}>
          <div style={{ width: 12, height: 12, borderRadius: 6, background: "#a777ff", boxShadow: "0 0 12px #a777ff" }} />
          العدوى
          <span style={{ fontFamily: sans, fontWeight: 500, fontSize: 20, opacity: 0.6, direction: "ltr" }}>Infection</span>
        </div>
      </div>
      <svg width={w} height={h} style={{ display: "block" }}>
        <defs>
          <linearGradient id="monFade" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#fff" stopOpacity={0} />
            <stop offset="30%" stopColor="#fff" stopOpacity={1} />
          </linearGradient>
          <mask id="monMask">
            <rect width={w} height={h} fill="url(#monFade)" />
          </mask>
          <linearGradient id="monInf" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#a777ff" stopOpacity={0.45} />
            <stop offset="100%" stopColor="#a777ff" stopOpacity={0} />
          </linearGradient>
        </defs>
        {[0.25, 0.5, 0.75].map((g) => (
          <line key={g} x1={0} y1={h * g} x2={w} y2={h * g} stroke="#fff" strokeOpacity={0.05} />
        ))}
        <g mask="url(#monMask)">
          <g opacity={showInfection}>
            <path d={`${inf.join(" ")} L${w} ${h} L0 ${h} Z`} fill="url(#monInf)" />
            <path d={inf.join(" ")} fill="none" stroke="#b58cff" strokeWidth={3.5} />
          </g>
          <path d={pts.join(" ")} fill="none" stroke={flat ? "#9aa4b2" : "#ff5a5a"} strokeWidth={4} strokeLinejoin="round" style={{ filter: flat ? "none" : "drop-shadow(0 0 6px #ff3b3b)" }} />
        </g>
        <circle cx={head[0]} cy={head[1]} r={7} fill={flat ? "#c9d0da" : "#ffd0d0"} />
      </svg>
    </div>
  );
};
