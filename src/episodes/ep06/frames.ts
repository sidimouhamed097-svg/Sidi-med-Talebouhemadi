import { OUTRO_START } from "./transcript";
/** total length: the voice (38.6 s) runs under the 3 s branded outro that starts on «بحاجة للعلاج» */
export const EP06_FRAMES = Math.round((OUTRO_START + 3) * 30);
/** frames that have a rendered 3D plate (the outro has none) */
export const PLATE_FRAMES = Math.round((OUTRO_START + 0.5) * 30);
