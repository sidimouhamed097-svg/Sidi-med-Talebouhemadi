import React from "react";
import { Composition } from "remotion";
import { StudioIntro } from "./StudioIntro";
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from "./constants";

export const RemotionRoot: React.FC = () => {
  return (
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
  );
};
