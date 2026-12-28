import React from "react";
import { AbsoluteFill } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../studio";
import { C } from "./palette";
import { Cam3, CeramicMat, Geo, project3, Stage3D, TissueMat } from "./Stage3D";
import { G } from "./tooth3d";

/**
 * Ep03 Instagram cover (1080×1920). Everything that matters sits inside the 3:4 grid crop
 * (y 240–1680) and the 4:5 feed crop (y 285–1635).
 * Visual: the prepared tooth with the ceramic crown lifted just above it (an "exploded" view).
 */
const CAM: Cam3 = { pos: [2.1, 4.0, 18.2], look: [0, 0.4, 0], fov: 20 };
const ROT = 0.55;
const LIFT = 0.78;

export const Cover03: React.FC = () => {
  const [mx, my] = project3(CAM, [0, 0.06, 0], ROT);
  return (
    <AbsoluteFill style={{ background: C.navy }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 55% at 50% 58%, ${C.navy2} 0%, ${C.navy} 60%, #040912 100%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 56%, rgba(95,201,188,0.16) 0%, rgba(95,201,188,0) 36%)" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 0.05 }}>
        {Array.from({ length: 13 }, (_, i) => (
          <line key={`v${i}`} x1={i * 90} y1={0} x2={i * 90} y2={1920} stroke="#9fc7d6" />
        ))}
        {Array.from({ length: 22 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 90} x2={1080} y2={i * 90} stroke="#9fc7d6" />
        ))}
      </svg>

      <Stage3D cam={CAM}>
        <group rotation={[0, ROT, 0]}>
          <Geo g={G.prep()}>
            <TissueMat />
          </Geo>
          <Geo g={G.crown()} position={[0, LIFT, 0]}>
            <CeramicMat />
          </Geo>
        </group>
      </Stage3D>

      {/* teal glow on the finish line, where the crown will seat */}
      <div
        style={{
          position: "absolute",
          left: mx - 250,
          top: my - 40,
          width: 500,
          height: 80,
          borderRadius: "50%",
          background: "radial-gradient(ellipse at center, rgba(95,201,188,0.5) 0%, rgba(95,201,188,0) 70%)",
          mixBlendMode: "screen",
        }}
      />

      {/* title */}
      <div style={{ position: "absolute", top: 262, width: 1080, textAlign: "center" }}>
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 22, letterSpacing: 7, color: C.teal }}>AFTER ROOT CANAL TREATMENT</div>
        <div style={{ margin: "18px auto 0", width: 90, height: 2, background: C.teal, opacity: 0.8 }} />
        <div style={{ marginTop: 26, fontFamily: arabicDisplay, fontWeight: 800, fontSize: 96, lineHeight: 1.3, color: C.ivory, direction: "rtl", textShadow: "0 6px 40px rgba(0,0,0,0.6)" }}>
          ليش التلبيسة
        </div>
        <div style={{ fontFamily: arabicDisplay, fontWeight: 700, fontSize: 70, lineHeight: 1.35, color: C.ivory, direction: "rtl", textShadow: "0 6px 40px rgba(0,0,0,0.6)" }}>
          بعد علاج العصب<span style={{ color: C.teal }}>؟</span>
        </div>
      </div>

      {/* footer: brand + episode */}
      <div style={{ position: "absolute", top: 1520, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 26 }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 44, color: C.ivory, direction: "ltr" }}>Dt Sidi</div>
        <div style={{ width: 1.5, height: 40, background: C.teal, opacity: 0.8 }} />
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 5, color: C.teal }}>DENTAL EDUCATION</div>
      </div>
      <div style={{ position: "absolute", top: 1592, width: 1080, textAlign: "center", fontFamily: arabic, fontWeight: 500, fontSize: 30, color: C.ivoryDim, direction: "rtl" }}>
        لأنو من حقك تفهم علاجك
      </div>
      <div style={{ position: "absolute", top: 112, right: 70, fontFamily: sans, fontWeight: 300, fontSize: 30, letterSpacing: 3, color: C.teal }}>EP 03</div>
    </AbsoluteFill>
  );
};
