import { OUTRO_START } from "./transcript";
/** total length: the voice (40.9 s) runs under the 3 s branded outro that starts on «مدى الحياة» */
export const EP05_FRAMES = Math.round((OUTRO_START + 3) * 30);
/** frames that have a rendered 3D plate (the outro has none) */
export const PLATE_FRAMES = Math.round((OUTRO_START + 0.5) * 30);
