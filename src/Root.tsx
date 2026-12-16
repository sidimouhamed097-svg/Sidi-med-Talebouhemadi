import React from "react";
import { Composition } from "remotion";
import { StudioIntro } from "./StudioIntro";
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from "./constants";
import { DentalEp01 } from "./episodes/ep01/DentalEp01";
import { DURATION as EP01_DURATION } from "./episodes/ep01/timeline";

export const RemotionRoot: React.FC = () => {
  return (
    <>
    <Composition
      id="StudioIntro"
      component={StudioIntro}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      defaultProps={{
        title: "AI VIDEO STUDIO",
        subtitle: "Cinematic stories, crafted anywhere",
        tagline: "Made on iPhone",
      }}
    />
    {/* Episode 1: selective caries removal (duration = narration length) */}
    <Composition
      id="DentalEp01"
      component={DentalEp01}
      durationInFrames={EP01_DURATION}
      fps={30}
      width={1080}
      height={1920}
    />
    </>
  );
};
