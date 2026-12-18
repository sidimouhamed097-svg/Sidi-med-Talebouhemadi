import { LINES, Word } from "./transcript";
import { LINES_V2, WARP_V2 } from "./transcript2";
import { OUTRO_SECONDS } from "../../components/brand/DtSidiOutro";

/**
 * Narration versions of DentalEp01. The visuals are authored on the first
 * narration's clock ("story time"); another recording is synchronised by a
 * smooth, monotone time warp between matching words, so every animation,
 * subtitle and sound effect keeps its design and only its timing moves.
 */
export type NarrationId = "v1" | "v2";

export type Narration = {
  voice: string;
  seconds: number;
  lines: Word[][];
  /** [story time, narration time] anchors (increasing in both). */
  warp: [number, number][];
  /** Dt Sidi branding outro: starts on the final words (narration seconds), replaces the end card. */
  outro?: { start: number; seconds: number };
};

/** Video length: the whole narration, plus the outro's tail if it runs past the voice. */
export const narrationFrames = (n: Narration, fps = 30) =>
  Math.round(Math.max(n.seconds, n.outro ? n.outro.start + n.outro.seconds : 0) * fps);

export const NARRATIONS: Record<NarrationId, Narration> = {
  // Backup: first recording, original timing (identity warp).
  v1: {
    voice: "episodes/ep01/Dt_Sidi_Voice_Clean_Fast.m4a",
    seconds: 39.9,
    lines: LINES,
    warp: [
      [0, 0],
      [39.9, 39.9],
    ],
  },
  // Current: Dt_Sidi_New_Voice_Final.m4a (41.5 s).
  v2: {
    voice: "episodes/ep01/Dt_Sidi_New_Voice_Final.m4a",
    seconds: 41.5,
    lines: LINES_V2,
    warp: WARP_V2,
    // enters on «بأفضل حالة ممكنة» (39.28 s); the voice ends at 41.5 s, the outro at 42.28 s
    outro: { start: 39.28, seconds: OUTRO_SECONDS },
  },
};

/**
 * Monotone cubic interpolation with harmonic-mean tangents (Fritsch–Butland):
 * smooth speed that stays within the neighbouring segments' speeds and never
 * runs backwards.
 */
const monotone = (pts: [number, number][]) => {
  const n = pts.length;
  const xs = pts.map((p) => p[0]);
  const ys = pts.map((p) => p[1]);
  const d = xs.slice(0, -1).map((x, i) => (ys[i + 1] - ys[i]) / (xs[i + 1] - x));
  const m = xs.map((_, i) =>
    i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]),
  );
  return (x: number) => {
    if (x <= xs[0]) return ys[0] + (x - xs[0]) * m[0];
    if (x >= xs[n - 1]) return ys[n - 1] + (x - xs[n - 1]) * m[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const hh = xs[i + 1] - xs[i];
    const u = (x - xs[i]) / hh;
    const h00 = 2 * u ** 3 - 3 * u ** 2 + 1;
    const h10 = u ** 3 - 2 * u ** 2 + u;
    const h01 = -2 * u ** 3 + 3 * u ** 2;
    const h11 = u ** 3 - u ** 2;
    return h00 * ys[i] + h10 * hh * m[i] + h01 * ys[i + 1] + h11 * hh * m[i + 1];
  };
};

export const makeClock = (n: Narration) => ({
  /** narration time → story time */
  toStory: monotone(n.warp.map(([s, v]) => [v, s] as [number, number])),
  /** story time → narration time */
  toNarration: monotone(n.warp),
});
