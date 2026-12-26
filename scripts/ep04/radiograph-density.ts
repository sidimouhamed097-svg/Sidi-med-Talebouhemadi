/**
 * Ep04: projected tissue thickness of the procedural molar (+ two neighbours) along the view axis,
 * for an ILLUSTRATIVE periapical-style radiograph that lines up with the 3D section camera.
 * Output: Float32 planes [enamel, dentin, pulp, toothMask] (W×H each) to argv[2].
 * Grid: model x ∈ [-1, 1], y ∈ [0.95, -1.75], RES px per model unit (screen = 2×RES/... see Ep04 docs).
 */
import fs from "node:fs";
import { toothSdf, pulpSdf } from "../../src/episodes/ep03/tooth3d";

const RES = Number(process.argv[3] ?? 190);
const X0 = -1.0, X1 = 1.0, Y0 = 0.95, Y1 = -1.75;
const W = Math.round((X1 - X0) * RES), H = Math.round((Y0 - Y1) * RES);
const DZ = 0.018;
const sstep = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const enamelT = (y: number) => 0.11 * sstep(0.04, 0.38, y);
const teeth = [
  { dx: 0, flip: 1, dy: 0 },
  { dx: -1.17, flip: -1, dy: 0.02 },
  { dx: 1.17, flip: -1, dy: -0.03 },
];
const planes = new Float32Array(W * H * 4);
for (let j = 0; j < H; j++) {
  const y = Y0 - (j + 0.5) / RES;
  for (let i = 0; i < W; i++) {
    const x = X0 + (i + 0.5) / RES;
    let en = 0, de = 0, pu = 0;
    for (const tt of teeth) {
      const lx = (x - tt.dx) * tt.flip;
      const ly = y - tt.dy;
      if (Math.abs(lx) > 0.72 || ly > 0.88 || ly < -1.48) continue;
      for (let z = -0.6; z <= 0.6; z += DZ) {
        const t = toothSdf(lx, ly, z);
        if (t > 0) continue;
        if (t + enamelT(ly) > 0) en += DZ;
        else if (pulpSdf(lx, ly, z) < 0) pu += DZ;
        else de += DZ;
      }
    }
    const k = j * W + i;
    planes[k] = en;
    planes[W * H + k] = de;
    planes[2 * W * H + k] = pu;
    planes[3 * W * H + k] = en + de + pu > 0 ? 1 : 0;
  }
}
fs.writeFileSync(process.argv[2], Buffer.from(planes.buffer));
console.log(JSON.stringify({ W, H, RES }));
