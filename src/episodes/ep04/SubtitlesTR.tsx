import React from "react";
import { Easing, interpolate } from "remotion";
import { ramp, sans } from "../../studio";
import type { Word } from "../../studio";

const GOLD = "#e2c27f";

/** Turkish karaoke subtitles (LTR): words light up on their spoken time; key words in muted gold. */
export const SubtitlesTR: React.FC<{ t: number; lines: Word[][]; hide: number }> = ({ t, lines, hide }) => {
  const idx = lines.findIndex((line, i) => {
    const a = line[0].start - 0.12;
    const next = lines[i + 1];
    const b = next ? Math.min(next[0].start - 0.12, line[line.length - 1].end + 0.9) : line[line.length - 1].end + 0.5;
    return t >= a && t < b;
  });
  if (idx < 0) return null;
  const line = lines[idx];
  const a = line[0].start - 0.12;
  const enter = ramp(t, a, a + 0.22, Easing.out(Easing.cubic));
  return (
    <div style={{ position: "absolute", top: 1500, left: 0, width: 1080, display: "flex", justifyContent: "center", opacity: enter * (1 - hide) }}>
      <div
        style={{
          maxWidth: 960,
          padding: "14px 34px 18px",
          borderRadius: 28,
          background: "rgba(5,10,20,0.64)",
          border: "1.5px solid rgba(255,255,255,0.13)",
          boxShadow: "0 18px 50px rgba(0,0,0,0.5)",
          transform: `translateY(${(1 - enter) * 24}px)`,
          textAlign: "center",
          fontFamily: sans,
          fontWeight: 700,
          fontSize: 46,
          lineHeight: 1.35,
        }}
      >
        {line.map((w, i) => {
          const spoken = t >= w.start - 0.03;
          const k = ramp(t, w.start - 0.05, w.start + 0.12);
          return (
            <React.Fragment key={i}>
              <span
                style={{
                  display: "inline-block",
                  color: spoken ? (w.hl ? GOLD : "#ffffff") : "rgba(255,255,255,0.42)",
                  transform: `translateY(${interpolate(k, [0, 0.5, 1], [0, -5, 0])}px)`,
                  borderBottom: `3px solid ${w.hl && spoken ? GOLD : "transparent"}`,
                }}
              >
                {w.w}
              </span>
              {i < line.length - 1 ? " " : null}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};
