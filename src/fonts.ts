import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Fonts are bundled in /public/fonts (SIL Open Font License), so rendering
// never depends on an external font service.
export const serif = "Playfair Display";
export const sans = "Inter";

const faces: { family: string; file: string; weight: string }[] = [
  { family: serif, file: "playfair-display-latin-400-normal.woff2", weight: "400" },
  { family: serif, file: "playfair-display-latin-700-normal.woff2", weight: "700" },
  { family: sans, file: "inter-latin-300-normal.woff2", weight: "300" },
  { family: sans, file: "inter-latin-500-normal.woff2", weight: "500" },
  { family: sans, file: "inter-latin-700-normal.woff2", weight: "700" },
];

for (const f of faces) {
  loadFont({
    family: f.family,
    url: staticFile(`fonts/${f.file}`),
    weight: f.weight,
    format: "woff2",
  }).catch((err) => {
    console.error(`Failed to load font ${f.file}`, err);
  });
}
