import React from "react";
import * as THREE from "three";
import { Geo } from "../ep03/Stage3D";
import { germCutGeo, GERMS, gumGeo, gumSectionGeo, boneGeo, placeOf, sealantGeo, plaqueGeo, STAGE6, toothGeo, ToothId, ORDER, molarCut } from "./arch3d";

/** Ep05 materials: wet satin enamel, moist gingiva, matte bone, glossy resin sealant. */
export const EnamelMat: React.FC<{ opacity?: number; over?: boolean }> = ({ opacity = 1, over }) => (
  <meshPhysicalMaterial
    vertexColors
    roughness={0.34}
    clearcoat={0.7}
    clearcoatRoughness={0.25}
    sheen={0.3}
    sheenColor="#fff6e6"
    polygonOffset={!!over}
    polygonOffsetFactor={over ? -1 : 0}
    polygonOffsetUnits={over ? -2 : 0}
    transparent={opacity < 1}
    opacity={opacity}
    depthWrite={opacity > 0.6}
  />
);
export const GumMat: React.FC<{ opacity?: number }> = ({ opacity = 1 }) => (
  <meshPhysicalMaterial vertexColors roughness={0.5} clearcoat={0.45} clearcoatRoughness={0.3} sheen={0.6} sheenColor="#ffb3b0" transparent={opacity < 1} opacity={opacity} depthWrite={opacity > 0.6} />
);
export const BoneMat: React.FC = () => <meshStandardMaterial vertexColors roughness={0.85} metalness={0} polygonOffset polygonOffsetFactor={1} polygonOffsetUnits={2} />;
export const SealantMat: React.FC<{ cured: number; opacity?: number }> = ({ cured, opacity = 1 }) => (
  <meshPhysicalMaterial
    color={new THREE.Color("#f6f8f2").lerp(new THREE.Color("#fdf8ec"), cured)}
    roughness={0.12 - 0.06 * cured}
    clearcoat={1}
    clearcoatRoughness={0.05}
    transmission={0.35 * (1 - cured)}
    thickness={0.05}
    emissive="#6fd8cc"
    emissiveIntensity={0.0}
    transparent
    opacity={opacity * (0.9 + 0.1 * cured)}
    polygonOffset
    polygonOffsetFactor={-1}
    polygonOffsetUnits={-2}
  />
);
export const GlowMat: React.FC<{ opacity: number; color?: string }> = ({ opacity, color = "#e2c27f" }) => (
  <meshBasicMaterial color={color} transparent opacity={opacity} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.BackSide} />
);

const PlacedTooth: React.FC<{ id: ToothId; y?: number; children: React.ReactNode }> = ({ id, y = 0, children }) => {
  const P = placeOf(id);
  return (
    <group position={[P.pos[0], P.pos[1] + y, P.pos[2]]} rotation={[0, P.rotY, 0]}>
      {children}
    </group>
  );
};

/** The whole lower arch of a 6-year-old: primary teeth + the erupting first permanent molars. */
export const ArchScene: React.FC<{ age: number; glow6?: number; dimPrimary?: number; gum?: number }> = ({ age, glow6 = 0, dimPrimary = 0, gum = 1 }) => {
  const st = STAGE6(age);
  const rootQ = Math.round(st.rootLen * 10) / 10;
  const side = (mirror: boolean) => (
    <group scale={[mirror ? -1 : 1, 1, 1]} key={mirror ? "l" : "r"}>
      {ORDER.filter((id) => id !== "6").map((id) => (
        <PlacedTooth key={id} id={id}>
          <Geo g={toothGeo(id)}>
            <EnamelMat opacity={1 - dimPrimary * 0.55} />
          </Geo>
        </PlacedTooth>
      ))}
      <PlacedTooth id="6" y={st.rise}>
        <Geo g={toothGeo("6", { rootLen: rootQ })}>
          <EnamelMat />
        </Geo>
        {glow6 > 0.01 ? (
          <Geo g={toothGeo("6", { rootLen: rootQ })} scale={1.05}>
            <GlowMat opacity={0.32 * glow6} />
          </Geo>
        ) : null}
      </PlacedTooth>
    </group>
  );
  return (
    <>
      {side(false)}
      {side(true)}
      <Geo g={gumGeo()}>
        <GumMat opacity={gum} />
      </Geo>
    </>
  );
};

/** Section of the right posterior mandible: C, D, E (cut), premolar germs beneath them, the 6 in
 * its crypt / erupting distal to E. `age` drives the 6; `succ` highlights the successors. */
export const SectionScene: React.FC<{ age: number; open: number; glow6?: number; glowGerms?: number }> = ({ age, open, glow6 = 0, glowGerms = 0 }) => {
  const st = STAGE6(age);
  const rootQ = Math.max(0, Math.round(st.rootLen * 20) / 20);
  return (
    <>
      {(["C", "D", "E"] as ToothId[]).map((id) => (
        <PlacedTooth key={id} id={id}>
          <Geo g={toothGeo(id, { section: true })}>
            <EnamelMat over />
          </Geo>
        </PlacedTooth>
      ))}
      {GERMS.map((g, i) => (
        <PlacedTooth key={i} id={g.id}>
          <group position={g.off}>
            <Geo g={germCutGeo(g.s)}>
              <EnamelMat over />
            </Geo>
            {glowGerms > 0.01 ? (
              <Geo g={germCutGeo(g.s)} scale={1.12}>
                <GlowMat opacity={0.35 * glowGerms} color="#5fc9bc" />
              </Geo>
            ) : null}
          </group>
        </PlacedTooth>
      ))}
      <PlacedTooth id="6" y={st.rise}>
        <Geo g={toothGeo("6", { rootLen: rootQ, section: true, res: 120 })}>
          <EnamelMat over />
        </Geo>
        {glow6 > 0.01 ? (
          <Geo g={toothGeo("6", { rootLen: rootQ, section: true, res: 120 })} scale={1.06}>
            <GlowMat opacity={0.3 * glow6} />
          </Geo>
        ) : null}
      </PlacedTooth>
      <Geo g={boneGeo(open > 0.5 ? 1 : 0)}>
        <BoneMat />
      </Geo>
      <Geo g={gumSectionGeo()}>
        <GumMat />
      </Geo>
    </>
  );
};

/** Hero first permanent molar (its own frame): plaque, sealant flow, curing. */
export const MolarScene: React.FC<{ rotY?: number; plaque?: number; flow?: number; cured?: number; sealOpacity?: number; glow?: number }> = ({ rotY = 0, plaque = 0, flow = -1, cured = 0, sealOpacity = 1, glow = 0 }) => {
  const pq = Math.round(plaque * 4) / 4;
  const fq = Math.round(flow * 12) / 12;
  return (
    <group rotation={[0, rotY, 0]}>
      <Geo g={toothGeo("6", { rootLen: 1.3, res: 150 })}>
        <EnamelMat />
      </Geo>
      {pq > 0 ? (
        <Geo g={plaqueGeo(pq)}>
          <meshStandardMaterial vertexColors roughness={0.9} polygonOffset polygonOffsetFactor={-1} polygonOffsetUnits={-2} />
        </Geo>
      ) : null}
      {fq >= 0 ? (
        <Geo g={sealantGeo(fq)}>
          <SealantMat cured={cured} opacity={sealOpacity} />
        </Geo>
      ) : null}
      {glow > 0.01 ? (
        <Geo g={toothGeo("6", { rootLen: 1.3, res: 150 })} scale={1.04}>
          <GlowMat opacity={0.28 * glow} />
        </Geo>
      ) : null}
    </group>
  );
};

/** Bucco-lingual section through the central pit: fissure caries progression. */
export const CariesScene: React.FC<{ caries: number; rotY?: number }> = ({ caries, rotY = 0 }) => {
  const q = Math.round(caries * 6) / 6;
  return (
    <group rotation={[0, rotY, 0]}>
      <Geo g={molarCut(q)}>
        <EnamelMat />
      </Geo>
    </group>
  );
};
