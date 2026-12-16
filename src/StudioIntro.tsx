import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { Background } from "./components/Background";
import { FilmOverlay } from "./components/FilmOverlay";
import { LightSweep } from "./components/LightSweep";
import { CinematicTransition } from "./components/Transition";
import { FinaleScene } from "./scenes/FinaleScene";
import { PillarsScene } from "./scenes/PillarsScene";
import { TitleScene } from "./scenes/TitleScene";

export type StudioIntroProps = {
  title: string;
  subtitle: string;
  tagline: string;
};

/*
 * Timeline (30 fps, 300 frames = 10 s). Scenes overlap by 15 frames so the
 * cinematic transitions cross-dissolve between them.
 *   0 – 110   Title
 *  95 – 215   Pillars
 * 200 – 300   Finale
 */
export const StudioIntro: React.FC<StudioIntroProps> = ({ title, subtitle, tagline }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Background />

      <Sequence from={0} durationInFrames={110} name="Title">
        <CinematicTransition enter={[0, 20]} exit={[95, 110]}>
          <TitleScene title={title} subtitle={subtitle} />
        </CinematicTransition>
      </Sequence>

      <Sequence from={95} durationInFrames={120} name="Pillars">
        <CinematicTransition enter={[0, 18]} exit={[105, 120]}>
          <PillarsScene />
        </CinematicTransition>
      </Sequence>

      <Sequence from={200} durationInFrames={100} name="Finale">
        <CinematicTransition enter={[0, 18]}>
          <FinaleScene tagline={tagline} />
        </CinematicTransition>
      </Sequence>

      <LightSweep start={80} duration={40} />
      <LightSweep start={190} duration={36} />
      <FilmOverlay />
    </AbsoluteFill>
  );
};
