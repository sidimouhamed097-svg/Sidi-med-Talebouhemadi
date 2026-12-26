import React, { useLayoutEffect, useMemo } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

/**
 * Ep03 3D studio: a dark macro-photography set for one tooth specimen.
 * Soft studio environment for reflections, warm key from upper left, teal rim from behind,
 * cool fill from below. Transparent canvas: the navy backdrop and typography are HTML layers.
 */

export type Cam3 = { pos: [number, number, number]; look: [number, number, number]; fov?: number };

const Env: React.FC<{ intensity: number }> = ({ intensity }) => {
  const { gl, scene } = useThree();
  const tex = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    return pm.fromScene(new RoomEnvironment(), 0.04).texture;
  }, [gl]);
  useLayoutEffect(() => {
    scene.environment = tex;
    scene.environmentIntensity = intensity;
  }, [scene, tex, intensity]);
  return null;
};

const CamRig: React.FC<{ cam: Cam3 }> = ({ cam }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...cam.pos);
    camera.lookAt(new THREE.Vector3(...cam.look));
    if ((camera as THREE.PerspectiveCamera).isPerspectiveCamera && cam.fov) {
      (camera as THREE.PerspectiveCamera).fov = cam.fov;
      (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
    }
  }, [camera, cam]);
  return null;
};

export const Stage3D: React.FC<{ cam: Cam3; width?: number; height?: number; children: React.ReactNode; env?: number; key3?: number }> = ({
  cam,
  width = 1080,
  height = 1920,
  children,
  env = 0.55,
}) => (
  <ThreeCanvas width={width} height={height} style={{ position: "absolute", inset: 0 }} camera={{ position: cam.pos, fov: cam.fov ?? 20, near: 0.05, far: 50 }} gl={{ antialias: true, alpha: true }}>
    <Env intensity={env} />
    <CamRig cam={cam} />
    <directionalLight position={[-2.5, 3.2, 3]} intensity={2.3} color="#fff3e2" />
    <directionalLight position={[2.6, 1.2, -3]} intensity={2.4} color="#7fe0d6" />
    <directionalLight position={[0.5, -3, 2]} intensity={0.45} color="#9fb6ff" />
    <ambientLight intensity={0.12} />
    {children}
  </ThreeCanvas>
);

/** Natural tissue: vertex-coloured, satin enamel. */
export const TissueMat: React.FC<{ opacity?: number; over?: boolean }> = ({ opacity = 1, over }) => (
  <meshPhysicalMaterial polygonOffset={!!over} polygonOffsetFactor={over ? -1 : 0} polygonOffsetUnits={over ? -2 : 0} vertexColors roughness={0.42} metalness={0} clearcoat={0.55} clearcoatRoughness={0.35} sheen={0.25} sheenColor="#fff4e0" transparent={opacity < 1} opacity={opacity} depthWrite={opacity > 0.6} />
);
/** Glass-ceramic (lithium disilicate look): glossier, a little brighter. */
export const CeramicMat: React.FC<{ opacity?: number; tint?: string }> = ({ opacity = 1, tint }) => (
  <meshPhysicalMaterial vertexColors={!tint} color={tint ?? "#ffffff"} roughness={0.18} clearcoat={1} clearcoatRoughness={0.08} sheen={0.3} sheenColor="#ffffff" transparent={opacity < 1} opacity={opacity} depthWrite={opacity > 0.6} />
);
/** Ghost of lost structure: translucent teal shell. */
export const GhostMat: React.FC<{ opacity: number }> = ({ opacity }) => (
  <meshPhysicalMaterial color="#5fd0c4" emissive="#1f6f68" emissiveIntensity={0.6} roughness={0.3} transparent opacity={opacity} depthWrite={false} side={THREE.DoubleSide} />
);

export const Geo: React.FC<{ g: THREE.BufferGeometry; children: React.ReactNode; position?: [number, number, number]; rotation?: [number, number, number]; scale?: number }> = ({
  g,
  children,
  position,
  rotation,
  scale,
}) => (
  <mesh geometry={g} position={position} rotation={rotation} scale={scale}>
    {children}
  </mesh>
);

/** Screen position (1080×1920) of a model-space point, for HTML labels that follow the 3D view. */
export const project3 = (cam: Cam3, p: [number, number, number], rotY = 0, offset: [number, number, number] = [0, 0, 0]): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov ?? 20, 1080 / 1920, 0.05, 50);
  c.position.set(...cam.pos);
  c.lookAt(new THREE.Vector3(...cam.look));
  c.updateMatrixWorld();
  const v = new THREE.Vector3(...p).applyAxisAngle(new THREE.Vector3(0, 1, 0), rotY).add(new THREE.Vector3(...offset)).project(c);
  return [((v.x + 1) / 2) * 1080, ((1 - v.y) / 2) * 1920];
};

/** Interpolate cameras (component-wise). */
export const lerpCam = (a: Cam3, b: Cam3, k: number): Cam3 => {
  const l = (x: number[], y: number[]) => x.map((v, i) => v + (y[i] - v) * k) as [number, number, number];
  return { pos: l(a.pos, b.pos), look: l(a.look, b.look), fov: (a.fov ?? 20) + ((b.fov ?? 20) - (a.fov ?? 20)) * k };
};
