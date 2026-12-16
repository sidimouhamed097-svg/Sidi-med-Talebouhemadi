import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

/** A diagonal anamorphic light streak that sweeps across the frame. */
export const LightSweep: React.FC<{ start: number; duration?: number }> = ({
  start,
  duration = 40,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.quad),
  });
  if (p <= 0 || p >= 1) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen" }}>
      <div
        style={{
          position: "absolute",
          top: -400,
          left: interpolate(p, [0, 1], [-900, 1500]),
          width: 380,
          height: 2800,
          transform: "rotate(18deg)",
          background:
            "linear-gradient(90deg, transparent, rgba(246,227,180,0.35), rgba(255,255,255,0.55), rgba(246,227,180,0.35), transparent)",
          filter: "blur(30px)",
          opacity: Math.sin(p * Math.PI),
        }}
      />
    </AbsoluteFill>
  );
};
