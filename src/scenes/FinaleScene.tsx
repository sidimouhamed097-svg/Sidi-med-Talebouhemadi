import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../constants";
import { sans, serif } from "../fonts";

/** Scene 3 – rotating ring emblem, tagline and fade to black. */
export const FinaleScene: React.FC<{ tagline: string }> = ({ tagline }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const ring = spring({ frame: frame - 5, fps, config: { damping: 14, stiffness: 70 } });
  const dash = interpolate(frame, [5, 60], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const textS = spring({ frame: frame - 30, fps, config: { damping: 200 } });
  const fadeOut = interpolate(frame, [durationInFrames - 18, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const circumference = 2 * Math.PI * 170;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: fadeOut }}>
      <div style={{ position: "relative", width: 400, height: 400, transform: `scale(${0.6 + ring * 0.4})`, opacity: ring }}>
        <svg width={400} height={400} style={{ transform: `rotate(${frame * 1.2 - 90}deg)` }}>
          <defs>
            <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={COLORS.gold} />
              <stop offset="100%" stopColor={COLORS.teal} />
            </linearGradient>
          </defs>
          <circle
            cx={200}
            cy={200}
            r={170}
            fill="none"
            stroke="url(#ringGrad)"
            strokeWidth={6}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={circumference * dash}
          />
        </svg>
        {/* Play glyph */}
        <svg width={400} height={400} style={{ position: "absolute", inset: 0 }}>
          <polygon points="170,135 170,265 280,200" fill={COLORS.ivory} opacity={textS} />
        </svg>
      </div>

      <div
        style={{
          marginTop: 90,
          fontFamily: serif,
          fontStyle: "normal",
          fontWeight: 400,
          fontSize: 96,
          color: COLORS.ivory,
          opacity: textS,
          transform: `translateY(${(1 - textS) * 40}px)`,
          letterSpacing: interpolate(textS, [0, 1], [24, 2]),
        }}
      >
        {tagline}
      </div>
      <div
        style={{
          marginTop: 30,
          fontFamily: sans,
          fontWeight: 500,
          fontSize: 30,
          letterSpacing: 12,
          color: COLORS.gold,
          opacity: interpolate(frame, [50, 70], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        }}
      >
        REMOTION · REACT · TYPESCRIPT
      </div>
    </AbsoluteFill>
  );
};
