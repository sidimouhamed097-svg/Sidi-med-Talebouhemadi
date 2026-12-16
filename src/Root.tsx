import React from "react";
import { Composition } from "remotion";
import { StudioIntro } from "./StudioIntro";
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from "./constants";
import { DentalEp01 } from "./episodes/ep01/DentalEp01";
import { NARRATIONS } from "./episodes/ep01/narration";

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
      durationInFrames={Math.round(NARRATIONS.v2.seconds * 30)}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ narration: "v2" as const }}
    />
    {/* Backup: the first version with the first narration, unchanged */}
    <Composition
      id="DentalEp01V1"
      component={DentalEp01}
      durationInFrames={Math.round(NARRATIONS.v1.seconds * 30)}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ narration: "v1" as const }}
    />
    </>
  );
};
