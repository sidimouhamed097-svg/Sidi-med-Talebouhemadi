import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

type Props = {
  /** Local frame range in which the scene fades/zooms in */
  enter: [number, number];
  /** Local frame range in which the scene fades/zooms out (omit to stay) */
  exit?: [number, number];
  children: React.ReactNode;
};

/**
 * Cinematic cross-dissolve: scenes enter with a de-blur + gentle push-in and
 * leave with a blur + scale-up, so overlapping scenes blend into each other.
 */
export const CinematicTransition: React.FC<Props> = ({ enter, exit, children }) => {
  const frame = useCurrentFrame();
  const ease = Easing.bezier(0.22, 1, 0.36, 1);
  const opts = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease } as const;

  const inP = interpolate(frame, enter, [0, 1], opts);
  const outP = exit ? interpolate(frame, exit, [0, 1], opts) : 0;

  const opacity = inP * (1 - outP);
  const blur = (1 - inP) * 24 + outP * 24;
  const scale = interpolate(inP, [0, 1], [1.08, 1]) * interpolate(outP, [0, 1], [1, 1.12]);

  return (
    <AbsoluteFill style={{ opacity, filter: `blur(${blur}px)`, transform: `scale(${scale})` }}>
      {children}
    </AbsoluteFill>
  );
};
