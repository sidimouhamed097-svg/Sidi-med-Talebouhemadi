/**
 * Ep05 · write shots.json (one Blender scene state per video frame) from the master timeline.
 * Build: esbuild scripts/ep05/make-shots.ts --bundle --platform=node --format=cjs --outfile=<out.cjs>
 * Run:   node <out.cjs> <out.json> [from] [to]   (frames, end exclusive)
 */
import * as fs from "fs";
import { stateAt } from "../../src/episodes/ep05/timeline05";
import { EP05_FRAMES } from "../../src/episodes/ep05/frames";

const out = process.argv[2] ?? "shots.json";
const from = Number(process.argv[3] ?? 0);
const to = Math.min(EP05_FRAMES, Number(process.argv[4] ?? EP05_FRAMES));
const shots: unknown[] = [];
for (let f = 0; f < EP05_FRAMES; f++) {
  const st = f >= from && f < to ? stateAt(f / 30) : null;
  shots.push(st ? { name: `f${String(f).padStart(4, "0")}`, ...st } : null);
}
fs.writeFileSync(out, JSON.stringify(shots));
console.log("shots", shots.filter(Boolean).length, "of", EP05_FRAMES);
