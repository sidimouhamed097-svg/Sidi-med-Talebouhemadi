import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Cam3, Stage3D } from "../ep03/Stage3D";
import { placeOf } from "./arch3d";
import { ArchScene, CariesScene, MolarScene, SectionScene } from "./Scene05";

// LAB-TEMP: camera/asset tuning for Ep05 (one shot per frame). Removed before delivery.
const C = placeOf("C").pos;
const M = placeOf("6").pos;
const cx = (C[0] + M[0]) / 2;
const cz = (C[2] + M[2]) / 2;
const secCam: Cam3 = { pos: [cx + 0.63 * 13, 3.2, cz + 0.78 * 13], look: [cx, -0.7, cz], fov: 24 };
const SHOTS: { cam: Cam3; node: React.ReactNode }[] = [
  { cam: { pos: [0, 9.5, 6.5], look: [0, -0.2, -0.45], fov: 34 }, node: <ArchScene age={6.3} /> },
  { cam: { pos: [-1.0, 2.3, 3.7], look: [1.8, 0.1, -1.3], fov: 30 }, node: <ArchScene age={5.8} glow6={0.6} /> },
  { cam: secCam, node: <SectionScene age={3} open={0} /> },
  { cam: secCam, node: <SectionScene age={6.2} open={1} glowGerms={0.6} /> },
  { cam: { pos: [0.3, 6.6, 2.6], look: [0, 0.55, 0], fov: 20 }, node: <MolarScene plaque={1} /> },
  { cam: { pos: [0.3, 6.6, 2.6], look: [0, 0.55, 0], fov: 20 }, node: <MolarScene flow={1} cured={1} /> },
  { cam: { pos: [-6.5, 0.6, 0.5], look: [0, 0.3, 0], fov: 20 }, node: <CariesScene caries={1} /> },
  { cam: { pos: [2.5, 2.2, 6.5], look: [0, -0.2, 0], fov: 20 }, node: <MolarScene rotY={-0.4} flow={0.5} /> },
];
export const Lab05: React.FC = () => {
  const f = useCurrentFrame();
  const s = SHOTS[f % SHOTS.length];
  return (
    <AbsoluteFill style={{ background: "#07111f" }}>
      <Stage3D cam={s.cam}>{s.node}</Stage3D>
    </AbsoluteFill>
  );
};
