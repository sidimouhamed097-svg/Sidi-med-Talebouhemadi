/**
 * Dt Sidi character: shared types.
 *
 * The rig is a frontal, semi-realistic vector portrait of Dr. Sidi, drawn entirely in code
 * (no photo pixels). Local units: head centre at (0,0), face ≈ 268 wide, chin at y ≈ 208,
 * neck base at y ≈ 300. Every feature is driven by these parameters, so any episode can act
 * him out (pain, relief, surprise, concern, talking) with the same face in every scene.
 */
export type Expr = {
  pain?: number; // knit brows, grimace, forehead lines (0..1)
  squeeze?: number; // eyes squeezed shut (pain pulse)
  open?: number; // resting lid openness (0..1, default 0.85)
  blink?: number; // 0 open … 1 closed (overrides openness; use blinkAt())
  smile?: number;
  surprise?: number;
  concern?: number;
  mouthOpen?: number; // jaw drop / speech
  gazeX?: number; // −1 left … 1 right (screen)
  gazeY?: number; // −1 up … 1 down
};

export type Pose = {
  yaw?: number; // −1 … 1: head turned to screen-left … screen-right (≈ ±25°)
  tilt?: number; // degrees, roll around the neck
  nod?: number; // −1 chin up … 1 chin down
};

export type Light = {
  night: number; // 1 = cool moonlight from the left; 0 = warm daylight
  phone?: number; // cool screen glow from below
  sweat?: number; // forehead sweat beads
  key?: "left" | "right"; // side of the key light (default left)
};

/** Clothing presets. Colours are base tones; the renderer shades them. */
export type Outfit = {
  name: string;
  body: string; // main garment colour
  collar: "crew" | "turtleneck" | "vneck";
  inner?: string; // turtleneck under a V-neck (scrubs)
  sleeve: string; // long-sleeve colour for arms/hands
};

export const OUTFITS = {
  /** Night: soft long-sleeve sleep shirt. */
  sleep: { name: "sleep", body: "#2d3442", collar: "crew", sleeve: "#2a3140" },
  /** Morning at home: blue knit, an echo of his clinic turtleneck. */
  home: { name: "home", body: "#3f5d8e", collar: "crew", sleeve: "#3a5684" },
  /** Clinic: navy scrubs over a blue turtleneck (as in his portrait). */
  clinic: { name: "clinic", body: "#1b2233", collar: "vneck", inner: "#4c6fa8", sleeve: "#1b2233" },
} satisfies Record<string, Outfit>;
