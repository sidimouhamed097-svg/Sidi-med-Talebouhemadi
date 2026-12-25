/**
 * Ep06 · write shots.json (one Blender scene state per video frame) from the master timeline.
 * Build: esbuild scripts/ep06/make-shots.ts --bundle --platform=node --format=cjs --outfile=<out.cjs>
 * Run:   node <out.cjs> <out.json> [from] [to] [--every n]   (frames, end exclusive)
 */
import * as fs from "fs";
import { stateAt } from "../../src/episodes/ep06/timeline06";
import { PLATE_FRAMES } from "../../src/episodes/ep06/frames";
import { orbit } from "../../src/studio/cinema3d";
import { A } from "../../src/episodes/ep06/anchors06";
import { B } from "../../src/episodes/ep06/transcript";

const out = process.argv[2] ?? "shots.json";
const from = Number(process.argv[3] ?? 0);
const to = Math.min(PLATE_FRAMES, Number(process.argv[4] ?? PLATE_FRAMES));
const ev = process.argv.indexOf("--every");
const every = ev > 0 ? Number(process.argv[ev + 1]) : 1;
const shots: unknown[] = [];
for (let f = 0; f < PLATE_FRAMES; f++) {
  const st = f >= from && f < to && (f - from) % every === 0 ? stateAt(f / 30) : null;
  shots.push(st ? { name: `f${String(f).padStart(4, "0")}`, ...st } : null);
}
fs.writeFileSync(out, JSON.stringify(shots));
// the Instagram cover plate (Cover06): both first molars, the source 26 glowing, the treated 36 in pain
const cv = stateAt(B.source + 0.6)!;
fs.writeFileSync(out.replace(/\.json$/, "") + ".cover.json", JSON.stringify([{ ...cv, name: "cover_plate", cam: orbit([0.02, -0.05, -0.05], 4, 2, 6.4, 36, 4.0, A.c26), secU: 1, secL: 1, pulpGlow: 1 }]));
console.log("shots", shots.filter(Boolean).length, "of", PLATE_FRAMES);
