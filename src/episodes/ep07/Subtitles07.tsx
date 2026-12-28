import React from "react";
import { Easing, interpolate } from "remotion";
import { arabic } from "../../fonts";
import { ramp } from "../ep01/timeline";
import type { Word } from "../ep01/transcript";

const KEY = "#c96f12";
const INK = "#0d1d36";

/** Ep07 light karaoke subtitles (copied from Subtitles06): navy words on a white card; key words in amber. */
export const Subtitles07: React.FC<{ t: number; lines: Word[][]; hide?: number }> = ({ t, lines, hide = 0 }) => {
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
        dir="rtl"
        style={{
          maxWidth: 980,
          padding: "14px 38px 20px",
          borderRadius: 26,
          background: "rgba(255,255,255,0.95)",
          border: "1px solid #dbe3ec",
          boxShadow: "0 16px 40px rgba(13,29,54,0.14)",
          transform: `translateY(${(1 - enter) * 22}px)`,
          textAlign: "center",
          fontFamily: arabic,
          fontWeight: 700,
          fontSize: 60,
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
                  color: spoken ? (w.hl ? KEY : INK) : "rgba(13,29,54,0.38)",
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
