/**
 * DtSidiCharacter: the reusable, personalised character system of Dr. Sidi.
 * - `DtSidiCharacter`: the full upper-body component, with breathing, idle motion, arm gestures and outfits.
 * - Presets: `EXPRESSIONS`, `POSES`, `SHOTS` (+ `shotTransform`), `OUTFITS`.
 * - Parts: `DtSidiHead` (sculpted-light face), `DtSidiHand`, `DtSidiSleeve`, `DtSidiTorso`.
 * - `blinkAt(t, seed)`: natural blinking.
 * - Preview composition: `DtSidiCharacter`, which renders `DtSidiCharacterSheet`.
 */
export { DtSidiCharacter, EXPRESSIONS, POSES, SHOTS, shotTransform } from "./DtSidiCharacter";
export type { ArmPose, DtSidiCharacterProps, Shot } from "./DtSidiCharacter";
export { DtSidiHead } from "./DtSidiHead";
export { DtSidiHand, DtSidiSleeve, DtSidiTorso } from "./DtSidiBody";
export { DtSidiCharacterSheet, CHARACTER_SHEET_FRAMES } from "./DtSidiCharacterSheet";
export { DTSIDI, blinkAt } from "./palette";
export { OUTFITS } from "./types";
export type { Expr, Light, Outfit, Pose } from "./types";
