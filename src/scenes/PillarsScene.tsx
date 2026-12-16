import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../constants";
import { sans, serif } from "../fonts";

const PILLARS = [
  { n: "01", word: "Imagine", note: "Write the idea" },
  { n: "02", word: "Animate", note: "Code the motion" },
  { n: "03", word: "Render", note: "Export in the cloud" },
];

/** Scene 2 – three staggered cards with a sliding accent bar. */
export const PillarsScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 70 }}>
      {PILLARS.map((p, i) => {
        const s = spring({ frame: frame - 12 - i * 14, fps, config: { damping: 18, stiffness: 90 } });
        const bar = interpolate(frame, [22 + i * 14, 52 + i * 14], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        return (
          <div
            key={p.n}
            style={{
              width: 820,
              display: "flex",
              alignItems: "center",
              gap: 44,
              opacity: s,
              transform: `translateX(${(1 - s) * (i % 2 === 0 ? -260 : 260)}px)`,
            }}
          >
            <div style={{ fontFamily: sans, fontWeight: 300, fontSize: 64, color: COLORS.gold, width: 120 }}>
              {p.n}
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 118, color: COLORS.ivory, lineHeight: 1 }}>
                {p.word}
              </div>
              <div
                style={{
                  height: 4,
                  width: `${bar * 100}%`,
                  margin: "22px 0 18px",
                  background: `linear-gradient(90deg, ${COLORS.gold}, ${COLORS.teal})`,
                  borderRadius: 2,
                }}
              />
              <div style={{ fontFamily: sans, fontWeight: 300, fontSize: 38, color: "rgba(247,243,234,0.7)", letterSpacing: 2 }}>
                {p.note}
              </div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
