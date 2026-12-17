import React, { createContext, useContext } from "react";
import { DtSidiHand, DtSidiHead, DtSidiSleeve, DtSidiTorso, OUTFITS } from "../../characters/dtsidi";
import type { Pose } from "../../characters/dtsidi";
import { Expr, Hand, Head, Light, Sleeve, Torso } from "./Character";
import type { Pt } from "../../studio";

/**
 * Who plays the patient in Ep02.
 * - "dtsidi": the personalised Dt Sidi character (current).
 * - "generic": the first, generic man (kept for the backup composition DentalEp02V1).
 */
export type CastKind = "dtsidi" | "generic";
export const CastCtx = createContext<CastKind>("generic");

type HeadProps = { expr: Expr & { blink?: number }; light: Light; pose?: Pose; id: string; scene: "night" | "morning" };
export const CastHead: React.FC<HeadProps> = ({ expr, light, pose, id, scene }) => {
  const cast = useContext(CastCtx);
  if (cast === "generic") return <Head expr={expr} light={light} id={id} />;
  // the shirt starts higher on this rig: trim the neck just under the collar line
  return (
    <g>
      <clipPath id={`${id}neckcut`}>
        <rect x={-400} y={-500} width={800} height={772} />
      </clipPath>
      <g clipPath={`url(#${id}neckcut)`}>
        <DtSidiHead expr={expr} light={light} pose={pose} id={id} key={scene} />
      </g>
    </g>
  );
};

export const CastTorso: React.FC<{ night: number; id: string; scene: "night" | "morning" }> = ({ night, id, scene }) => {
  const cast = useContext(CastCtx);
  if (cast === "generic") return <Torso night={night} id={id} />;
  return (
    <g transform="translate(0 -36)">
      <DtSidiTorso outfit={scene === "night" ? OUTFITS.sleep : OUTFITS.home} night={night} id={id} />
    </g>
  );
};

export const CastHand: React.FC<{ night: number; press?: number; id: string }> = ({ night, press, id }) => {
  const cast = useContext(CastCtx);
  if (cast === "generic") return <Hand night={night} press={press} />;
  return <DtSidiHand night={night} press={press} id={id} />;
};

export const CastSleeve: React.FC<{ from: Pt; to: Pt; w0: number; w1: number; color: string; scene: "night" | "morning" }> = ({ scene, color, ...p }) => {
  const cast = useContext(CastCtx);
  if (cast === "generic") return <Sleeve {...p} color={color} />;
  return <DtSidiSleeve {...p} color={scene === "night" ? OUTFITS.sleep.sleeve : OUTFITS.home.sleeve} />;
};
