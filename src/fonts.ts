import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Fonts are bundled in /public/fonts (SIL Open Font License), so rendering
// never depends on an external font service.
export const serif = "Playfair Display";
export const sans = "Inter";
/** Arabic body / subtitles. */
export const arabic = "IBM Plex Sans Arabic";
/** Arabic display headlines. */
export const arabicDisplay = "Noto Kufi Arabic";

const ARABIC_RANGE =
  "U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC";
const LATIN_RANGE =
  "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-200B,U+2012-204E,U+2050-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD";

// Latin Extended (Turkish ğ ş İ …), only used by translated versions; latin text is unaffected.
const LATIN_EXT_RANGE =
  "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF";

const faces: { family: string; file: string; weight: string; unicodeRange?: string }[] = [
  { family: serif, file: "playfair-display-latin-400-normal.woff2", weight: "400" },
  { family: serif, file: "playfair-display-latin-700-normal.woff2", weight: "700" },
  { family: serif, file: "playfair-display-latin-ext-400-normal.woff2", weight: "400", unicodeRange: LATIN_EXT_RANGE },
  { family: serif, file: "playfair-display-latin-ext-700-normal.woff2", weight: "700", unicodeRange: LATIN_EXT_RANGE },
  { family: sans, file: "inter-latin-300-normal.woff2", weight: "300" },
  { family: sans, file: "inter-latin-500-normal.woff2", weight: "500" },
  { family: sans, file: "inter-latin-700-normal.woff2", weight: "700" },
  { family: sans, file: "inter-latin-ext-300-normal.woff2", weight: "300", unicodeRange: LATIN_EXT_RANGE },
  { family: sans, file: "inter-latin-ext-500-normal.woff2", weight: "500", unicodeRange: LATIN_EXT_RANGE },
  { family: sans, file: "inter-latin-ext-700-normal.woff2", weight: "700", unicodeRange: LATIN_EXT_RANGE },
  { family: arabic, file: "ibm-plex-sans-arabic-arabic-500-normal.woff2", weight: "500", unicodeRange: ARABIC_RANGE },
  { family: arabic, file: "ibm-plex-sans-arabic-arabic-700-normal.woff2", weight: "700", unicodeRange: ARABIC_RANGE },
  { family: arabic, file: "ibm-plex-sans-arabic-latin-500-normal.woff2", weight: "500", unicodeRange: LATIN_RANGE },
  { family: arabic, file: "ibm-plex-sans-arabic-latin-700-normal.woff2", weight: "700", unicodeRange: LATIN_RANGE },
  { family: arabicDisplay, file: "noto-kufi-arabic-arabic-800-normal.woff2", weight: "800", unicodeRange: ARABIC_RANGE },
  { family: arabicDisplay, file: "noto-kufi-arabic-latin-800-normal.woff2", weight: "800", unicodeRange: LATIN_RANGE },
];

for (const f of faces) {
  loadFont({
    family: f.family,
    url: staticFile(`fonts/${f.file}`),
    weight: f.weight,
    format: "woff2",
    unicodeRange: f.unicodeRange,
  }).catch((err) => {
    console.error(`Failed to load font ${f.file}`, err);
  });
}
