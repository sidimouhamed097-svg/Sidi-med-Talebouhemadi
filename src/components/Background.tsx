import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../constants";

/** Slowly drifting colour orbs over a deep gradient: the persistent "stage". */
export const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / durationInFrames;

  const orb = (
    color: string,
    size: number,
    x: number,
    y: number,
    opacity: number,
  ): React.CSSProperties => ({
    position: "absolute",
    width: size,
    height: size,
    left: x - size / 2,
    top: y - size / 2,
    borderRadius: "50%",
    background: `radial-gradient(circle, ${color} 0%, transparent 70%)`,
    opacity,
    filter: "blur(40px)",
  });

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(160deg, ${COLORS.deep} 0%, ${COLORS.ink} 55%, #000 100%)`,
      }}
    >
      <div style={orb(COLORS.violet, 1100, 200 + 260 * t, 420 + 120 * Math.sin(t * Math.PI * 2), 0.45)} />
      <div style={orb(COLORS.teal, 900, 900 - 220 * t, 1500 - 180 * t, 0.28)} />
      <div
        style={orb(
          COLORS.gold,
          700,
          540 + 140 * Math.sin(t * Math.PI * 1.5),
          960,
          interpolate(frame, [0, 60, 240, 300], [0, 0.22, 0.22, 0.4]),
        )}
      />
    </AbsoluteFill>
  );
};
