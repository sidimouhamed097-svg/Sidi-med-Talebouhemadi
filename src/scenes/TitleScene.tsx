import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../constants";
import { sans, serif } from "../fonts";

/** Scene 1 – letter-by-letter title reveal with a growing golden rule. */
export const TitleScene: React.FC<{ title: string; subtitle: string }> = ({ title, subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = title.split(" ");
  let letterIndex = 0;

  const lineWidth = interpolate(frame, [20, 60], [0, 560], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.65, 0, 0.35, 1),
  });
  const subOpacity = interpolate(frame, [45, 70], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const subY = interpolate(frame, [45, 75], [30, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const eyebrow = interpolate(frame, [5, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
      <div
        style={{
          fontFamily: sans,
          fontWeight: 500,
          fontSize: 30,
          letterSpacing: 14,
          color: COLORS.gold,
          opacity: eyebrow,
          marginBottom: 50,
          transform: `translateY(${(1 - eyebrow) * -20}px)`,
        }}
      >
        PRESENTING
      </div>

      {words.map((word, w) => (
        <div key={`${w}-${word}`} style={{ display: "flex", justifyContent: "center", overflow: "hidden", padding: "0 20px" }}>
          {word.split("").map((char) => {
            const i = letterIndex++;
            const s = spring({ frame: frame - 8 - i * 2.5, fps, config: { damping: 200, mass: 0.8 } });
            return (
              <span
                key={i}
                style={{
                  fontFamily: serif,
                  fontWeight: 700,
                  fontSize: 150,
                  lineHeight: 1.08,
                  color: COLORS.ivory,
                  display: "inline-block",
                  opacity: s,
                  transform: `translateY(${(1 - s) * 140}px) rotate(${(1 - s) * 8}deg)`,
                  textShadow: "0 10px 60px rgba(232,194,122,0.25)",
                }}
              >
                {char}
              </span>
            );
          })}
        </div>
      ))}

      <div
        style={{
          width: lineWidth,
          height: 3,
          margin: "56px 0 44px",
          background: `linear-gradient(90deg, transparent, ${COLORS.gold}, transparent)`,
        }}
      />
      <div
        style={{
          fontFamily: sans,
          fontWeight: 300,
          fontSize: 46,
          color: COLORS.goldSoft,
          opacity: subOpacity,
          transform: `translateY(${subY}px)`,
          maxWidth: 820,
        }}
      >
        {subtitle}
      </div>
    </AbsoluteFill>
  );
};
