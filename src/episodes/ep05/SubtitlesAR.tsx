import React from "react";
import { Easing, interpolate } from "remotion";
import { arabic } from "../../fonts";
import { ramp } from "../ep01/timeline";
import type { Word } from "../ep01/transcript";

const GOLD = "#e2c27f";

/** Ep05 Arabic karaoke subtitles: words light up on their spoken time; key words in muted gold. */
export const SubtitlesAR: React.FC<{ t: number; lines: Word[][]; hide: number }> = ({ t, lines, hide }) => {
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
    <div style={{ position: "absolute", top: 1508, left: 0, width: 1080, display: "flex", justifyContent: "center", opacity: enter * (1 - hide) }}>
      <div
        dir="rtl"
        style={{
          maxWidth: 940,
          padding: "12px 34px 18px",
          borderRadius: 26,
          background: "linear-gradient(180deg, rgba(8,14,28,0.72), rgba(5,10,20,0.78))",
          border: "1px solid rgba(226,194,127,0.22)",
          boxShadow: "0 18px 50px rgba(0,0,0,0.55)",
          transform: `translateY(${(1 - enter) * 22}px)`,
          textAlign: "center",
          fontFamily: arabic,
          fontWeight: 700,
          fontSize: 50,
          lineHeight: 1.45,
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
                  color: spoken ? (w.hl ? GOLD : "#ffffff") : "rgba(255,255,255,0.4)",
                  transform: `translateY(${interpolate(k, [0, 0.5, 1], [0, -5, 0])}px)`,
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
