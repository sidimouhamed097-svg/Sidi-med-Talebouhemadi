import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { arabic, arabicDisplay, sans, serif } from "../../studio";
import { C } from "../../studio/hud3d";

/**
 * Ep06 Instagram cover (1080×1920). The plate (public/episodes/ep06/cover_plate.png) is the cover
 * state of scripts/ep06/make-shots.ts rendered by Blender in the ep06 workflow. Everything that matters
 * sits inside the 3:4 grid crop (y 240–1680) and the 4:5 feed crop (y 285–1635).
 */
export const Cover06: React.FC = () => (
  <AbsoluteFill style={{ background: C.navy }}>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 62% at 50% 56%, ${C.navy2} 0%, ${C.navy} 60%, #02060d 100%)` }} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 60%, rgba(217,179,108,0.10) 0%, rgba(217,179,108,0) 42%)" }} />
    <Img src={staticFile("episodes/ep06/cover_plate.png")} style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,9,18,0.86) 0%, rgba(4,9,18,0.2) 30%, rgba(4,9,18,0) 60%, rgba(4,9,18,0.8) 100%)" }} />

    <div style={{ position: "absolute", left: 64, top: 300 }}>
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 50, color: "#ffffff", letterSpacing: 1.2 }}>Dt Sidi</div>
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 4 }}>
        <div style={{ width: 26, height: 1.5, background: C.gold }} />
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 15, letterSpacing: 4.5, color: C.goldSoft }}>DENTAL EDUCATION</div>
      </div>
    </div>

    <div dir="rtl" style={{ position: "absolute", top: 430, width: 1080, textAlign: "center" }}>
      <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 52, color: C.ivory }}>العصب انعالج… والألم لسا موجود؟</div>
      <div style={{ fontFamily: arabicDisplay, fontWeight: 800, fontSize: 150, lineHeight: 1.25, color: C.ivory, textShadow: "0 8px 44px rgba(0,0,0,0.65)" }}>
        الألم <span style={{ color: C.goldSoft }}>المُحال</span>
      </div>
      <div style={{ fontFamily: serif, fontStyle: "italic", fontSize: 40, color: C.ivoryDim }}>Referred pain</div>
    </div>

    <div dir="rtl" style={{ position: "absolute", top: 1440, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ fontFamily: arabic, fontWeight: 700, fontSize: 44, color: C.ivory, padding: "14px 40px 20px", borderRadius: 26, background: "rgba(6,12,24,0.66)", border: `1.5px solid ${C.gold}` }}>
        السن اللي بيوجعك <span style={{ color: C.goldSoft }}>مو دايماً</span> هو المشكلة
      </div>
    </div>
    <div style={{ position: "absolute", top: 1585, width: 1080, textAlign: "center", fontFamily: sans, fontWeight: 600, fontSize: 22, letterSpacing: 6, color: C.goldSoft }}>EP 06</div>
  </AbsoluteFill>
);
