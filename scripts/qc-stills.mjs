// Render QC stills of a composition at given times (seconds), then tile them.
// Usage: node scripts/qc-stills.mjs <compositionId> <outDir> <scale> t1 t2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [id, outDir, scale, ...times] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const browserExecutable = process.env.REMOTION_BROWSER || null;
// 3D episodes (WebGL): REMOTION_GL=swangle in the sandbox (no GPU)
const chromiumOptions = process.env.REMOTION_GL ? { gl: process.env.REMOTION_GL } : {};
const composition = await selectComposition({ serveUrl, id, browserExecutable, chromiumOptions });
for (const t of times) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(t) * composition.fps));
  const output = path.join(outDir, `f${String(frame).padStart(4, "0")}.png`);
  await renderStill({ serveUrl, composition, frame, output, scale: Number(scale), browserExecutable, chromiumOptions, timeoutInMilliseconds: 120000 });
  console.log("rendered", t, "->", output);
}
