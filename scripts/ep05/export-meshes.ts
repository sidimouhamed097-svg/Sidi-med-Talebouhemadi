/**
 * Ep05 · export the procedural anatomy (SDF → marching cubes, src/episodes/ep05/arch3d.ts) as welded,
 * vertex-coloured binary PLY meshes for the Blender/Cycles renderer (scripts/ep05/render.py).
 * Axes are converted to Blender's Z-up: (x, y, z)three → (x, -z, y)blender.
 * Build: esbuild scripts/ep05/export-meshes.ts --bundle --platform=node --format=cjs --outfile=<out.cjs>
 * Run:   node <out.cjs> <outDir>
 */
import * as fs from "fs";
import * as path from "path";
import * as THREE from "three";
import { boneGeo, germCutGeo, germGeo, GERMS, gumGeo, gumSectionGeo, molarCut, PLACES, plaqueGeo, sealantGeo, toothGeo, ToothId } from "../../src/episodes/ep05/arch3d";

const outDir = process.argv[2] ?? "out/ep05-meshes";
fs.mkdirSync(outDir, { recursive: true });

const writePly = (name: string, g: THREE.BufferGeometry) => {
  const pos = g.getAttribute("position") as THREE.BufferAttribute;
  const col = g.getAttribute("color") as THREE.BufferAttribute;
  const map = new Map<string, number>();
  const verts: number[] = [];
  const cols: number[] = [];
  const idx: number[] = [];
  for (let v = 0; v < pos.count; v++) {
    const x = pos.getX(v), y = pos.getY(v), z = pos.getZ(v);
    const k = `${Math.round(x * 2e5)},${Math.round(y * 2e5)},${Math.round(z * 2e5)}`;
    let i = map.get(k);
    if (i === undefined) {
      i = verts.length / 3;
      map.set(k, i);
      verts.push(x, -z, y);
      cols.push(col.getX(v), col.getY(v), col.getZ(v));
    }
    idx.push(i);
  }
  const faces: number[] = [];
  for (let f = 0; f < idx.length; f += 3) if (idx[f] !== idx[f + 1] && idx[f] !== idx[f + 2] && idx[f + 1] !== idx[f + 2]) faces.push(idx[f], idx[f + 1], idx[f + 2]);
  const nV = verts.length / 3;
  const nF = faces.length / 3;
  const header = `ply\nformat binary_little_endian 1.0\nelement vertex ${nV}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nelement face ${nF}\nproperty list uchar int vertex_indices\nend_header\n`;
  const buf = Buffer.alloc(nV * 15 + nF * 13);
  let o = 0;
  for (let i = 0; i < nV; i++) {
    buf.writeFloatLE(verts[i * 3], o); buf.writeFloatLE(verts[i * 3 + 1], o + 4); buf.writeFloatLE(verts[i * 3 + 2], o + 8);
    const c = new THREE.Color(cols[i * 3], cols[i * 3 + 1], cols[i * 3 + 2]).convertLinearToSRGB();
    buf.writeUInt8(Math.round(Math.min(1, c.r) * 255), o + 12); buf.writeUInt8(Math.round(Math.min(1, c.g) * 255), o + 13); buf.writeUInt8(Math.round(Math.min(1, c.b) * 255), o + 14);
    o += 15;
  }
  for (let f = 0; f < nF; f++) {
    buf.writeUInt8(3, o); buf.writeInt32LE(faces[f * 3], o + 1); buf.writeInt32LE(faces[f * 3 + 1], o + 5); buf.writeInt32LE(faces[f * 3 + 2], o + 9);
    o += 13;
  }
  fs.writeFileSync(path.join(outDir, `${name}.ply`), Buffer.concat([Buffer.from(header), buf]));
  console.log(name, nV, "verts", nF, "faces");
};

// tooth placements (three.js frame; render.py converts)
fs.writeFileSync(path.join(outDir, "placements.json"), JSON.stringify({ places: PLACES, germs: GERMS }, null, 1));
const only = process.argv[3]?.split(",");
const job = (name: string, f: () => THREE.BufferGeometry) => {
  if (only && !only.some((o) => name.startsWith(o))) return;
  writePly(name, f());
};
for (const id of ["A", "B", "C", "D", "E"] as ToothId[]) {
  job(`tooth_${id}`, () => toothGeo(id, { res: 150 }));
  if (id === "C" || id === "D" || id === "E") job(`toothcut_${id}`, () => toothGeo(id, { section: true, res: 150 }));
}
for (const L of [0.03, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3]) {
  job(`m6_${L.toFixed(2)}`, () => toothGeo("6", { rootLen: L, res: 200 }));
  job(`m6cut_${L.toFixed(2)}`, () => toothGeo("6", { rootLen: L, section: true, res: 200 }));
}
for (const s of [0.95, 1.0]) {
  job(`germ_${s.toFixed(2)}`, () => germGeo(s));
  job(`germcut_${s.toFixed(2)}`, () => germCutGeo(s));
}
job("gum", gumGeo);
job("gumcut", gumSectionGeo);
job("bone_0", () => boneGeo(0));
job("bone_1", () => boneGeo(1));
for (const a of [0.25, 0.5, 0.75, 1]) job(`plaque_${a.toFixed(2)}`, () => plaqueGeo(a));
for (let i = 0; i <= 12; i++) job(`seal_${String(i).padStart(2, "0")}`, () => sealantGeo(i / 12));
for (let i = 0; i <= 6; i++) job(`caries_${i}`, () => molarCut(i / 6));
