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
// the Instagram cover plate (Cover06), from the hook: the real skull, the translucent 26 with its inflamed
// pulp glowing mid-frame (between the title and the pill), the treated 36 below it. (v1, a close-up of the
// two section sheets, read cluttered at full size.)
const cv = stateAt(1.2)!;
const coverTarget: [number, number, number] = [(A.c26[0] + A.c36[0]) / 2, (A.c26[1] + A.c36[1]) / 2 + 1.25, (A.c26[2] + A.c36[2]) / 2 - 0.2];
fs.writeFileSync(out.replace(/\.json$/, "") + ".cover.json", JSON.stringify([{ ...cv, name: "cover_plate", cam: orbit(coverTarget, 28, 8, 14, 32, 5.0, A.c26), skull: 1, gum: 0, ghost26: 1, pulpGlow: 1 }]));
console.log("shots", shots.filter(Boolean).length, "of", PLATE_FRAMES);
