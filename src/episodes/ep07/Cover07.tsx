import React from "react";
import { AbsoluteFill } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../studio";
import { C, Defs, Outside, Section } from "./DentalEp07";

/**
 * Ep07 Instagram cover (1080×1920), light like the episode: the hook in one image — the molar split by the
 * teal scan line, polished outside on the right, the section with the hidden caries under the filling on
 * the left. Everything that matters sits inside the 3:4 grid crop (y 240–1680) and the 4:5 feed crop (y 285–1635).
 */
const Z = 0.74;
const CX = 540;
const CY = 1150;
const toS = (x: number, y: number) => [(x - 500) * Z + CX, (y - 700) * Z + CY];

export const Cover07: React.FC = () => {
  const [lx, ly] = toS(290, 590);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 80% at 50% 45%, ${C.bg0} 0%, #f2f6fa 55%, ${C.bg1} 100%)` }}>
      <div style={{ position: "absolute", left: -260, top: 1150, width: 900, height: 900, borderRadius: "50%", background: "radial-gradient(circle, rgba(23,143,134,0.09), transparent 65%)" }} />
      <div style={{ position: "absolute", left: 560, top: 260, width: 760, height: 760, borderRadius: "50%", background: "radial-gradient(circle, rgba(184,145,63,0.09), transparent 65%)" }} />

      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <defs>
          <clipPath id="c7L">
            <rect x={-1000} y={-1000} width={1500} height={4000} />
          </clipPath>
          <clipPath id="c7R">
            <rect x={500} y={-1000} width={2000} height={4000} />
          </clipPath>
        </defs>
        <g transform={`translate(${CX} ${CY}) scale(${Z}) translate(-500 -700)`}>
          <g clipPath="url(#c7L)">
            <Section t={5} />
          </g>
          <g clipPath="url(#c7R)">
            <Outside t={0} />
          </g>
        </g>
        <rect x={CX - 3} y={770} width={6} height={780} rx={3} fill={C.teal} opacity={0.85} />
        <circle cx={lx} cy={ly} r={11} fill="#ffffff" stroke={C.amber} strokeWidth={4} />
        <path d={`M${lx} ${ly} L${lx - 120} ${ly + 190}`} stroke={C.amber} strokeWidth={3} />
      </svg>
      <div dir="rtl" style={{ position: "absolute", left: lx - 330, top: ly + 190, padding: "10px 22px", borderRadius: 18, background: "#ffffff", boxShadow: "0 10px 30px rgba(13,29,54,0.14)", border: `1.5px solid ${C.amber}44`, fontFamily: arabic, fontWeight: 700, fontSize: 36, color: C.amber, whiteSpace: "nowrap" }}>
        تسوّس مخفي
      </div>
      <div dir="rtl" style={{ position: "absolute", left: 700, top: 880, padding: "10px 22px", borderRadius: 18, background: "#ffffff", boxShadow: "0 10px 30px rgba(13,29,54,0.14)", border: `1.5px solid ${C.teal}44`, fontFamily: arabic, fontWeight: 700, fontSize: 32, color: C.teal, whiteSpace: "nowrap" }}>
        ✓ من برّه سليمة
      </div>
      {/* bottom fade so the roots settle under the pill */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1380, height: 540, background: `linear-gradient(180deg, transparent, ${C.bg1} 70%)` }} />

      <div style={{ position: "absolute", left: 64, top: 300, direction: "ltr" }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 50, color: C.ink, lineHeight: 1 }}>Dt Sidi</div>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 10 }}>
          <div style={{ width: 30, height: 1.5, background: C.gold }} />
          <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 4.5, color: C.gold }}>DENTAL EDUCATION</div>
        </div>
      </div>

      <div dir="rtl" style={{ position: "absolute", top: 410, width: 1080, textAlign: "center" }}>
        <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 50, color: C.inkSoft }}>حشوتك سليمة… من برّه؟</div>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 82, lineHeight: 1.4, whiteSpace: "nowrap", color: C.ink }}>
          التسوّس <span style={{ color: C.amber }}>تحت الحشوة</span>
        </div>
        <div style={{ fontFamily: serif, fontStyle: "italic", fontSize: 38, color: C.inkSoft }}>Secondary caries</div>
      </div>

      <div dir="rtl" style={{ position: "absolute", top: 1450, width: 1080, display: "flex", justifyContent: "center" }}>
        <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 44, color: C.ink, padding: "14px 40px 20px", borderRadius: 26, background: "#ffffff", boxShadow: "0 16px 40px rgba(13,29,54,0.14)", border: `1.5px solid ${C.gold}` }}>
          عدم وجود الألم <span style={{ color: C.red }}>مو دليل</span> على سلامة السن
        </div>
      </div>
      <div style={{ position: "absolute", top: 1590, width: 1080, textAlign: "center", fontFamily: sans, fontWeight: 600, fontSize: 22, letterSpacing: 6, color: C.gold }}>EP 07</div>
    </AbsoluteFill>
  );
};
