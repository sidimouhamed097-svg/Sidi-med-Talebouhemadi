import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";

/** Vignette, animated grain and cinematic letterbox bars. */
export const FilmOverlay: React.FC = () => {
  const frame = useCurrentFrame();

  // Letterbox bars open at the start and close at the end
  const bar = interpolate(frame, [0, 30, 270, 300], [260, 90, 90, 260], {
    easing: Easing.inOut(Easing.cubic),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Grain: shift a noise texture by a deterministic random offset every frame
  const gx = Math.floor(random(`gx-${frame}`) * 200);
  const gy = Math.floor(random(`gy-${frame}`) * 200);

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,0.75) 100%)",
        }}
      />
      <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: "overlay" }}>
        <svg width="100%" height="100%">
          <filter id="grain">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={frame % 12} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect
            x={-gx}
            y={-gy}
            width="120%"
            height="120%"
            filter="url(#grain)"
          />
        </svg>
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: bar, background: "#000" }} />
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: bar, background: "#000" }} />
    </AbsoluteFill>
  );
};
