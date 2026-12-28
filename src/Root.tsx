import React from "react";
import { Composition, Still } from "remotion";
import { StudioIntro } from "./StudioIntro";
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from "./constants";
import { DentalEp01 } from "./episodes/ep01/DentalEp01";
import { NARRATIONS, narrationFrames } from "./episodes/ep01/narration";
import { DentalEp02, EP02_FRAMES } from "./episodes/ep02/DentalEp02";
import { DentalEp03, EP03_FRAMES } from "./episodes/ep03/DentalEp03";
import { Cover03 } from "./episodes/ep03/Cover03";
import { DentalEp04, EP04_FRAMES } from "./episodes/ep04/DentalEp04";
import { DentalEp05 } from "./episodes/ep05/DentalEp05";
import { EP05_FRAMES } from "./episodes/ep05/frames";
import { DentalEp06 } from "./episodes/ep06/DentalEp06";
import { DentalEp07, EP07_FRAMES } from "./episodes/ep07/DentalEp07";
import { Cover06 } from "./episodes/ep06/Cover06";
import { Cover07 } from "./episodes/ep07/Cover07";
import { EP06_FRAMES } from "./episodes/ep06/frames";
import { DtSidiOutro, OUTRO_SECONDS } from "./components/brand/DtSidiOutro";
import { CHARACTER_SHEET_FRAMES, DtSidiCharacterSheet } from "./characters/dtsidi";
import { CONCEPT_BOARD_FRAMES, ConceptBoard, ConceptHero } from "./characters/concepts";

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
    {/* Episode 1: selective caries removal (duration = narration + branding outro) */}
    <Composition
      id="DentalEp01"
      component={DentalEp01}
      durationInFrames={narrationFrames(NARRATIONS.v2)}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ narration: "v2" as const }}
    />
    {/* Backup: the first version with the first narration, unchanged */}
    <Composition
      id="DentalEp01V1"
      component={DentalEp01}
      durationInFrames={narrationFrames(NARRATIONS.v1)}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ narration: "v1" as const }}
    />
    {/* Episode 2: «اختفاء الألم لا يعني الشفاء» (voice + outro tail) */}
    <Composition
      id="DentalEp02"
      component={DentalEp02}
      durationInFrames={EP02_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
    {/* Ep03 «ليش التلبيسة بعد علاج العصب؟»: premium scientific documentary (3D needs --gl=swangle/angle) */}
    <Composition id="DentalEp03" component={DentalEp03} durationInFrames={EP03_FRAMES} fps={30} width={1080} height={1920} />
    {/* Ep03 with Turkish subtitles and on-screen text (Arabic voice unchanged) */}
    <Composition id="DentalEp03TR" component={DentalEp03} durationInFrames={EP03_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ lang: "tr" as const }} />
    <Composition id="DentalEp04" component={DentalEp04} durationInFrames={EP04_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DentalEp05" component={DentalEp05} durationInFrames={EP05_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DentalEp05Preview" component={DentalEp05} durationInFrames={150} fps={30} width={1080} height={1920} />
    {/* Ep06 «الألم المُحال» (Blender plates: .github/workflows/ep06-blender.yml) */}
    <Composition id="DentalEp06" component={DentalEp06} durationInFrames={EP06_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DentalEp06Preview" component={DentalEp06} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="DentalEp07" component={DentalEp07} durationInFrames={EP07_FRAMES} fps={30} width={1080} height={1920} />
    <Still id="Cover06" component={Cover06} width={1080} height={1920} />
    <Still id="Cover07" component={Cover07} width={1080} height={1920} />
    {/* Ep03 Instagram cover (still) */}
    <Still id="Cover03" component={Cover03} width={1080} height={1920} />
    {/* Ep02 backup: the first version with the generic character (before the Dt Sidi cast) */}
    <Composition
      id="DentalEp02V1"
      component={DentalEp02}
      durationInFrames={EP02_FRAMES}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ cast: "generic" as const }}
    />
    {/* Reusable animated Dt Sidi character: model sheet / preview */}
      {/* Character redesign, round 2: three art directions side by side (preview only). */}
      <Composition id="DtSidiConcepts" component={ConceptBoard} durationInFrames={CONCEPT_BOARD_FRAMES} fps={30} width={1920} height={1080} />
      {(["A", "B", "C"] as const).map((k) => (
        <Composition key={k} id={`DtSidiConcept${k}`} component={ConceptHero} defaultProps={{ which: k }} durationInFrames={CONCEPT_BOARD_FRAMES} fps={30} width={1080} height={1350} />
      ))}
      <Composition
      id="DtSidiCharacter"
      component={DtSidiCharacterSheet}
      durationInFrames={CHARACTER_SHEET_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
    {/* Reusable Dt Sidi branding outro (preview; episodes embed it directly) */}
    <Composition
      id="DtSidiOutro"
      component={DtSidiOutro}
      durationInFrames={OUTRO_SECONDS * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{}}
    />
    </>
  );
};
