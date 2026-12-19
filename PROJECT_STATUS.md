# Project Status: Dt Sidi Studio

_Last updated: 2026-12-18 (Ep03 «ليش التلبيسة بعد علاج العصب؟», 3D documentary style; new default direction)._

> **Summary in Arabic:**
> - The studio is ready to make new episodes: the owner uploads a voice recording and asks for
>   the next episode.
> - The first episode (DentalEp01) is finished, and so is the closing sequence with the
>   portrait.
> - Everything is in PR #2, waiting for the owner's approval to merge.

## Compositions (`src/Root.tsx`)

| Id | Status | Length | Notes |
|---|---|---|---|
| `DentalEp04` | ✅ delivered (local render) | 46.06 s / 1382 f | Turkish episode «Röntgen Temiz, Peki Neden Ağrıyor?»: illustrative radiograph computed from the 3D molar (aligned overlay), radiograph→3D split, inflamed pulp, macro crack, clinical tests with SVG instruments, diagnosis synthesis. **Needs WebGL** (`--gl=swangle`) |
| `DentalEp03TR` | ✅ delivered (local render) | 41.0 s / 1230 f | Ep03 with Turkish subtitles + on-screen text (`lang="tr"`, `src/episodes/ep03/strings.ts`); Arabic voice unchanged. Arabic `DentalEp03` verified pixel-identical after the refactor |
| `Cover03` | ✅ delivered | still | Ep03 Instagram cover (3D crown above the prepared tooth); render with `npx remotion still Cover03 out/Cover03.png --gl=swangle` |
| `DentalEp03` | ✅ owner liked it; delivered (local render) | 41.0 s / 1230 f | Premium scientific documentary: procedural 3D molar (three.js via `@remotion/three`) + 2D clinical sections. **Needs WebGL**: render with `--gl=swangle` (sandbox) or `angle`. No private assets |
| `DentalEp02` | ✅ approved + delivered (local render) | 42.45 s / 1273 f | Ep02 with `cast="image"`: the owner's approved 3D character renders as 2.5D plates (`src/episodes/ep02/ImageCast.tsx`). **Needs `public/episodes/ep02/cast/*.webp`, which are NOT in git** (owner's choice: private). Render it in the session, not on GitHub |
| `DentalEp02V1` | 🔒 backup | 42.45 s / 1273 f | Ep02 with the first generic character (`cast="generic"`); the first delivery. Cloud-renderable |
| `DtSidiCharacter` / `DtSidiConcepts` / `DtSidiConceptA/B/C` | ❌ rejected studies | — | Code-drawn Dt Sidi characters (sculpted-light rig, then 3 concepts). The owner rejected code-drawn faces; kept only as reference, don't reuse |
| `DentalEp01` | ✅ delivered (awaiting merge) | 42.27 s / 1268 f | Ep01, new voice + `DtSidiOutro` |
| `DentalEp01V1` | 🔒 backup | 39.9 s / 1197 f | Ep01 first voice, original timing, old end card. Pixel-identical to the first delivery |
| `DtSidiOutro` | ✅ approved identity | 3 s / 90 f | Preview of the reusable outro |
| `StudioIntro` | ✅ setup test | 10 s / 300 f | First test video; keep |

## Infrastructure (working; extend, don't rewrite)

### `.github/workflows/render-video.yml`
- **Triggers:**
  - push / PR on `src/**`, `public/**`, package or config files;
  - manual dispatch with `composition` (default `DentalEp01`, or `all`) and `props`.
- **Matrix:** for automatic runs it is `["StudioIntro","DentalEp01","DentalEp02V1"]`. **Add each new episode
  id here** — unless it uses the owner's private character images (not in git), like `DentalEp02`.
- **Steps:**
  1. `npm ci`
  2. typecheck
  3. render `out/<Id>-run<N>.mp4`
  4. thumbnail
  5. ffprobe summary in the log
  6. upload the MP4 plus thumbnail as **unzipped** artifacts (`archive: false`, 30-day
     retention)

### `.github/workflows/transcribe.yml`
- Free faster-whisper large-v3 run on GitHub Actions.
- It transcribes the `.m4a` files changed by a push; there is also a manual dispatch with
  `audio` and `extra_clips`.
- Dispatch input `language` (default `ar`; `tr` for Turkish voices) → `TRANSCRIBE_LANG`.
- It prints the transcript JSON in the log and uploads the "transcripts" artifact.

### Scripts
- `scripts/transcribe.py`: transcription, run by the workflow.
- `scripts/qc-stills.mjs`: QC stills.
- `scripts/generate_sfx.py`, `scripts/generate_outro_sfx.py`, `scripts/generate_sfx_ep02.py`: procedural SFX.
- `scripts/generate_sfx_ep04.py`: lightbox, scan, spray, tap, pulse (`public/sfx/ep04/`).
- `scripts/ep04/radiograph-density.ts` + `radiograph.py`: computes an ILLUSTRATIVE periapical radiograph from the procedural molar SDF (aligned to the 3D camera `CAM_ALIGN`, 380 px/unit). Reusable for any radiograph↔3D story.
- `scripts/prepare_portrait.py`: portrait background removal plus a gentle clean-up.

### Render settings (`remotion.config.ts`)
JPEG frames at quality 95, H.264 CRF 18, yuv420p, AAC 320k.

## Asset library

Import new episodes from **`src/studio`** (re-exports; the source stays where approved episodes
use it).

### Brand
- `DtSidiOutro` / `OUTRO_SECONDS`: closing sequence.
  - Put it in a `<Sequence>` that starts on the final words.
- `Brand`: corner mark; it takes `hide` for the outro handover.
- Portrait: `public/brand/dt-sidi-portrait.png`.

### Typography and HUD
- `Headline`: kinetic Arabic headline with an English chip; takes `from`, `to`, `accent`,
  `size`.
- `Subtitles`: word-level karaoke from a `Word[][]` with `hl` key words.
- `Label`: an anatomical label that follows a camera point with clamping, Arabic plus English,
  with an optional strike.
- `ACCENT`: palette (ice, gold, red, amber, teal, green, violet).
- Fonts: `arabic`, `arabicDisplay`, `serif`, `sans`.

### Sync and timing
- Episodes are authored on a story clock; voices map onto it through `makeClock` (time warp).
  `narrationFrames` gives the duration including the outro tail.
- `ramp`, `kf`, `window01`: eased timing helpers.

### Illustration
- `MolarSection`: molar cross-section geometry.
  - Outer, dentin, pulp (horns), lesion, infected zone.
  - Cavity stages: none, access, selective, periphery, complete.
  - Tertiary dentin, bone, gingiva.
- `lerpPts`, `smoothPath`, `pointInPoly`, `floorPoint`.
- Episode-specific (copy and evolve; don't import across episodes without promoting first):
  - `ep01/Tooth.tsx`: full 2.5D molar renderer (enamel rods, tubules, pulp vessels, bacteria,
    liner, composite, cure, nutrients, RCT ghost).
  - `ep01/Instruments.tsx`: handpiece, excavator, curing light.
  - `ep01/DentalEp01.tsx`: `ActivityMeter`, `CautionCard`, `VerdictCard`, `Backdrop`.

- `ep02/` (episode-specific; promote when reused):
  - `kit.ts`: viewBox camera (`Cam`, `viewBox`, `toScreen`), `mix`, seeded `rng`, polyline `sampler`.
  - `Character.tsx`: frontal character rig (`Head` with expression params and light grades,
    `Hand`, `Sleeve`, `Torso`).
  - `Bedroom.tsx`: `NightBed` (overhead bed, moonlight, clock) and `MorningRoom`
    (sunlit room), plus `PhoneCard` (booking UI).
  - `anatomy.ts` + `MolarBlock.tsx`: 2.5D lower first molar in a bone block (gum, IAN,
    trabeculae, PDL, lamina dura). Its states run from caries, pulpitis and necrosis through
    bacteria, apical lesion and abscess; it has UV and **x-ray** modes with neighbouring teeth.
  - `Monitor.tsx`: pain/infection signal monitor (ECG trace, flatline).

### Light and transitions
`LightSweep`, `CinematicTransition`, `FilmOverlay`.

### Sound (`public/sfx/`)
whoosh, drill, tick, impact, scrape, rewind, cure, fill, chime, warning, outro.
`ep02/`: heartbeat, throb, release, timelapse, birds, scan, beep, zap, flatline, uv, ooze,
rumble, message, tap, confirm.

### 3D (Ep03, `src/episodes/ep03/`)
- `tooth3d.ts`:
  - procedural molar SDF meshed with marching cubes;
  - states: intact, section, caries, MOD + access, gutta-percha, crown prep, crown, onlay,
    direct filling;
  - soft vertex-colour tissues.
- `Stage3D.tsx`: lit 3D stage with transparent background, tissue, ceramic and ghost materials,
  `project3` for labels, `lerpCam`.
- `Section2D.tsx`: bucco-lingual clinical section with cusp flexure, stress map, crack and fragment
  split, bone and gingiva, crowned mode with the ferrule.
- `Hud03.tsx`: documentary HUD (`Callout`, `Heading`, `Pill`, `Chapter`, `Brand03`).
- Dependencies: `@remotion/three`, `three`, `@react-three/fiber`. Render with `--gl=swangle`
  locally; `qc-stills.mjs` reads `REMOTION_GL`.

### Ep04 additions (`src/episodes/ep04/`)
- `tooth04.ts`: `inflamedSection()`, `hitSurface()`, `snap()`, `crackPath()` (mesio-distal crack on the molar).
- `Instruments.tsx`: SVG mouth mirror, cotton pliers (frosted pellet), bite stick.
- `SubtitlesTR.tsx`: LTR karaoke subtitles (Inter latin-ext).
- Fonts: Playfair Display latin-ext 400/700 (Turkish ğ, ı, ş in the serif).

### Wishlist (build when a story needs it, then promote to the library)
- Incisor and premolar cross-sections.
- Gingiva and periodontium detail.
- Biofilm micro-scene.
- Enamel crystal (de)mineralisation.
- Before/after split component.
- Myth ✕ stamp.
- Step-diagram card.

## Episodes

| # | Composition | Topic | Status |
|---|---|---|---|
| 01 | `DentalEp01` | Selective caries removal | Delivered; PR #2 open (draft), not merged |
| 02 | `DentalEp02` | Pain gone ≠ healed (necrosis, apical periodontitis) | Approved; final MP4 rendered locally and sent as a file (approved character) |
| 03 | `DentalEp03` | Why a crown after root canal treatment (structure loss, cusp fracture, ferrule, options) | Owner liked it; + Cover03 + Turkish `DentalEp03TR` delivered |
| 04 | `DentalEp04` | Clean radiograph, but why does it hurt? (pulpitis, cracks, clinical tests) — Turkish voice | Rendered locally and sent as a file; awaiting feedback |

**Next episode:** `ep05` (default style: premium scientific documentary, DESIGN_GUIDELINES §0). Follow the skill `dt-sidi-creative-studio` when the owner uploads a
voice.

## Open items

- PR #2 (Ep01 + outro + studio system) is waiting for the owner's decision to merge.
- The repo is public, so the voice files and portrait are publicly downloadable. The owner may
  choose to make it private.
- The first Ep02 MP4 (generic character, = `DentalEp02V1`) is from run 50073853981 (artifact
  17124719616), and expires around 2027-01-16. The final Ep02 (approved character) was rendered in
  the session and sent to the owner directly.
- **Character images are private.** The owner's 3D character renders live only in the session
  (`public/episodes/ep02/cast/`, listed in `.git/info/exclude`). A new session doesn't have them: ask
  the owner to re-upload them (or to allow committing them) before re-rendering `DentalEp02` or
  using the character in a new episode. Processing recipe: EPISODE_HISTORY Ep02 «Character v3».
- Artifacts expire after 30 days. The last Ep01 MP4 (run 49885866430) expires around
  2027-01-15.
