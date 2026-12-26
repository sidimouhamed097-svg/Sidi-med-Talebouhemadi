/**
 * Dt Sidi Studio kit: the reusable building blocks for new episodes.
 *
 * New episodes import from here, not from another episode's folder, so the library
 * can grow (and pieces can be promoted out of episodes) without touching episodes
 * that are already approved. This file only re-exports; it changes no rendering.
 * Catalogue with notes: PROJECT_STATUS.md, "Asset library".
 */

// Brand
export { DtSidiOutro, OUTRO_SECONDS } from "../components/brand/DtSidiOutro";
export type { DtSidiOutroProps } from "../components/brand/DtSidiOutro";
// Corner brand, kinetic Arabic headline, camera-following label, karaoke subtitles,
// screen-space helpers and the colour accents (from Ep01's HUD)
export { ACCENT, Brand, Headline, Label, Subtitles, W, H } from "../episodes/ep01/Hud";

// Fonts (bundled locally; Arabic + Latin)
export { arabic, arabicDisplay, sans, serif } from "../fonts";

// Light, transitions and texture
export { LightSweep } from "../components/LightSweep";
export { CinematicTransition } from "../components/Transition";
export { FilmOverlay } from "../components/FilmOverlay";

// Transcript words (subtitles) and narration-sync clock (time warp)
export type { Word } from "../episodes/ep01/transcript";
export { makeClock, narrationFrames } from "../episodes/ep01/narration";
export type { Narration } from "../episodes/ep01/narration";

// Shape tools: morphable point arrays drawn as smooth paths
export { lerpPts, smoothPath, pointInPoly, floorPoint } from "../episodes/ep01/geometry";
export type { Pt } from "../episodes/ep01/geometry";
// Anatomy: molar cross-section (outer, dentin, pulp, lesion, cavity stages, bone, gingiva)
export * as MolarSection from "../episodes/ep01/geometry";
// Timing helpers: eased ramps, keyframes, windows
export { kf, ramp, window01 } from "../episodes/ep01/timeline";

// Cinematic 3D standard (since Ep05): Blender/Cycles plates + Remotion HUD.
// Cameras shared by both halves (orbit, blendCam, project) and the HUD pinned to anatomy
// (Kicker, Title, Pin, Note, palette C). The Blender side lives in studio3d/ (see its README).
export * as Cinema3D from "./cinema3d";
export * as Hud3D from "./hud3d";
// Arabic word-by-word subtitles used over 3D plates
export { SubtitlesAR } from "../episodes/ep05/SubtitlesAR";
