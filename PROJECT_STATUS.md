# Project Status: Dt Sidi Studio

_Last updated: 2026-12-28 (Ep07 «التسوّس تحت الحشوة», light 2D)._ _Previous: 2026-12-25 (Ep06 «الألم المُحال»: referred pain; skull + gingiva/bone + procedural histology sections; CI pipeline `ep06-blender.yml`)._

> **Summary in Arabic:**
> - The studio is ready to make new episodes: the owner uploads a voice recording and asks for
>   the next episode.
> - The first episode (DentalEp01) is finished, and so is the closing sequence with the
>   portrait.
> - Everything is in PR #2, waiting for the owner's approval to merge.

## Compositions (`src/Root.tsx`)

| Id | Status | Length | Notes |
|---|---|---|---|
| `DentalEp05` | ✅ delivered (CI run 50678272748, artifact 17396039906; expires ≈ 2027-01-20) | 42.7 s / 1281 f | Arabic; first permanent molar at age six. Hybrid: Blender/Cycles plates (licensed Dundee teeth, realistic jaw section) + Remotion HUD. Plates are built in CI, so the composition needs `public/episodes/ep05/frames/` (git-ignored) to render locally |
| `DentalEp05Preview` | ✅ approved direction | 5 s / 150 f | First 150 frames of Ep05; the approval preview (`docs/episodes/ep05/preview/`) |
| `DentalEp06` | ✅ delivered: run 51837376870, MP4 artifact 17878984630, cover artifact 17879009033 (`ep06-blender.yml`, triggered by `scripts/ep06/request.json`) | 40.1 s / 1204 f | Arabic; referred pain (felt in 36, source 26). Blender plates: Dundee teeth, CC BY skull (Ruslan Gadzhiev), procedural gingiva/bone/sections. Plates are built in CI (`public/episodes/ep06/frames/` is git-ignored) |
| `DentalEp07` | ✅ delivered: run 52368685187, MP4 artifact 18080617343 | 38.1 s / 1143 f | Arabic; secondary caries under a filling «التسوّس تحت الحشوة». Owner-directed light 2D medical illustration (no 3D, no dark backgrounds): MO-composite molar section, outside→section scan cut, morphing gap/biofilm/lesion, simulated bitewing, light outro copy `OutroLight07` |
| `DentalEp06Preview` | helper | 5 s / 150 f | First 150 frames of Ep06 |
| `Cover06` | still | 1080×1920 | Instagram cover; needs `public/episodes/ep06/cover_plate.png` (CI). Run 51837376870 artifact 17879009033 is cover v1 (section close-up, superseded); cover v2 (hook framing, `make-shots.ts`) was rendered locally at 96 samples and delivered in chat |

**Ep06 pipeline notes:** a full run is about 64 runner-hours of Cycles at 32 samples (~4 h wall clock on 20 runners). Held frames (identical consecutive states) are copied, not re-rendered; `scripts/ep06/plan_chunks.py` balances chunks with `scripts/ep06/cost_profile.json` (measured per frame). Auto `Render video` runs on PR pushes re-render StudioIntro/Ep01/Ep02V1 and may be cancelled during Ep06 runs.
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

### Cinematic 3D library (permanent standard since Ep05): `studio3d/` + `src/studio`

Read `studio3d/README.md` first. **Reuse; don't rebuild.**

| Piece | What it gives |
|---|---|
| `studio3d/models/dundee/` | Licensed Dundee tooth scans (CC BY 4.0): primary 71–75, permanent 34, 35, 36. Also `orient.json` and `ATTRIBUTION.md` (with the caption credit). |
| `studio3d/blender/look.py` | Cycles/AgX render settings, the soft studio light rig, the DOF camera, `aim_camera`, `render_shots`. |
| `studio3d/blender/materials.py` | Enamel, gum, bone, section, plaque, sealant and glow materials. |
| `studio3d/blender/meshlib.py` | `MeshLib`: cached PLY imports and placement. |
| `studio3d/blender/teeth.py` | GLB → oriented, scaled, coloured tooth. Root stages, layered sections (`cap`/`layers`), groove maps, heightfield layers. |
| `src/studio/cinema3d.ts` | `Cam`, `orbit`, `blendCam`, `project`. Exported as `Cinema3D`. |
| `src/studio/hud3d.tsx` | Palette `C`, `Kicker`, `Title`, `Pin`, `Note`, `AR`. Exported as `Hud3D`. |
| `SubtitlesAR` | Exported from `src/studio`. |
| `studio3d/models/dundee/u26_mb2.glb` | Dundee maxillary first molar with MB2 (CC BY 4.0). Used by the endo atlas. |
| `studio3d/models/gidptd/` | Universitat de València (GIDPTD) teeth with the canal space (CC BY 4.0): mandibular molar, mandibular and maxillary premolar, mandibular incisor. |
| `studio3d/blender/voxel.py` | Mesh → voxels (ray parity), exact SDF (`sdf_from_mesh`), marching-cubes meshes (`sdf_mesh`, `to_mesh`), trilinear `sample`. |
| `studio3d/blender/materials_clinical.py` | Cleared tooth (index-matched transmission), dyed pulp, cut tissue, steel, plastic, rubber. |
| `studio3d/blender/instruments.py` | ISO 3630-1 K-files and NiTi rotary files swept along a canal path, handles, latch, rubber stop, `tube_sdf` (prepared canal). |

Reference episode scripts to copy and adapt:
- `scripts/ep05/prep_dundee.py`, `prep_section.py` (realistic jaw section), `render.py`, `make-shots.ts`;
- the workflow `.github/workflows/ep05-blender.yml`. It runs on a push of `scripts/ep05/request.json`, because
  `workflow_dispatch` returns 404 off the default branch.
- Timing: 6 frames per job ≈ 20 min; the full episode ≈ 200 jobs, ≈ 3–4 h.

**Environment:** the session environment allows `api.sketchfab.com`, `sketchfab.com` and
`media.sketchfab.com`. The Sketchfab API token is a network secret, injected by the proxy, so it is never in chat or git.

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

## Books (separate projects; never touch the video episodes)

| Book | Folder | Status |
|---|---|---|
| ENDODONTİ KLİNİK ATLASI (Turkish, A4; authors Dt. Sidi Mohamed Taleb Bouhemadi, Dt. Muaz Alhomsi) | `books/endo-atlas/` | **v3 approved by the owner as the minimum standard; full book in production, chapter by chapter.** Contents: `book/toc.py` → `TOC.md` (20 chapters, visual codes MCT/SIM/KLN/SEM). Batch 1 delivered: front matter + Ch. 1.1–1.6 + chapter references + licence archive, `build/Endodonti_Klinik_Atlasi_Bolum1_taslak_1-6.pdf` (pipeline: `prep_single.py` → `specimen.py` → `render_ch1.py` → `build_ch1.py`; specimens 11, 43, 34, Melbourne Dental School micro-CT, CC BY 4.0). References: `book/references.json` (PubMed-verified DOIs). **Batch 2 (scope expanded by the owner):** new subtitle "Klinik Püf Noktaları, Komplikasyonlar ve İleri Tedavi Teknikleri"; TOC v2 (23 chapters incl. giriş kavitesi/kanal bulma, basamak, kırık eğe, advanced topics and Ch. 23 "İleri Endodontik Püf Noktaları ve El Yapımı Klinik Teknikler"); standards for the whole book: evidence badges (KANIT: YÜKSEK/ORTA/DÜŞÜK), EĞİTİM MODELİ vs patient separation, 7-field clinical-pearls spread per chapter, 6-step visual sequence; handmade devices only on training models. Delivered `build/Endodonti_Klinik_Atlasi_taslak_parti2.pdf` (front matter v2 + Ch. 1.1–1.6 + Ch. 1 pearls + 23.1 manual loop technique). Pipeline: `render_loop.py` (original 3D syringe/cannula/wire loop, transparent resin block, NiTi fragment) → `build_b2.py` + `b2_pages.py`. `build_ch1.py` and the batch-1 PDF are kept unchanged. **Batch 3:** Ch. 1 complete: 1.7 maxillary molar MB root/MB2 (ghost canals, sections, DRR 0°/20°, pulp-floor map with MB2 search zone, Krasner–Rankow laws, 6-step MB2 search), 1.8 radix entomolaris + C-shaped canals (SEM schematics, licensed CBCT), 1.9 calcification/PCO (simulated pulp narrowing on the micro-CT molar, `render_ch1b.py`). Delivered `build/Endodonti_Klinik_Atlasi_taslak_parti3.pdf` (`build_b3.py` + `b3_pages.py`). **Batch 4:** Ch. 2 complete: 2.1 history/examination (pain-history table, original 3D bite test, licensed CC BY case of an odontogenic cutaneous sinus tract), 2.2 pulp tests (original 3D cold test right/wrong, EPT, Mainkar meta-analysis dot plot, 6-step cold test, pitfalls), 2.3 AAE terminology + diagnostic flow, 2.4 AAE case difficulty, referral, non-odontogenic pain red flags (Nixdorf), Ch. 2 pearls and references. Delivered `build/Endodonti_Klinik_Atlasi_taslak_parti4.pdf` (`build_b4.py` + `b4_pages.py`, renders `render_ch2.py`). **Batches 5–6 (owner: one cumulative PDF, 10-field standard per technique):** every clinical technique now carries the 10-field block `std10` (mechanism, early signs, prevention, instruments, staged visuals, right/wrong, common mistakes, indications/risk/referral, case, evidence limits); a status page (roman vi) lists completed and remaining chapters. Ch. 5 complete (5.1 depth landmarks, 5.2–5.3 drop/fall-through vs orifice, 5.4 calcified chamber + licensed guided-endo case, 5.5–5.6 floor reading/missed canal/MB2, 5.7 furcation perforation prevention, 5.8 access outlines; renders `render_ch5.py`, pages `b5_pages.py`). Ch. 9 ledge complete (9.1 formation, 9.2 signs + licensed ex vivo micro-CT, 9.3 prevention, 9.4–9.5 precurved K-file bypass with lab-vs-clinic note, 9.6 prognosis/referral flow; original 3D training-block plates `render_ch9.py`, pages `b6_pages.py`). Cumulative build `build_b6.py` → `build/Endodonti_Klinik_Atlasi_kumulatif.pdf` (Ch. 1, 2, 5, 9, 23.1). Next order: 8 → 10 → 23.2–23.9 → 15 → 16 → 22, then 3, 4, 6, 7, 11–14, 17–21. v3 sample PDF and v1/v2 kept as backups. |

## Episodes

| # | Composition | Topic | Status |
|---|---|---|---|
| 01 | `DentalEp01` | Selective caries removal | Delivered; PR #2 open (draft), not merged |
| 02 | `DentalEp02` | Pain gone ≠ healed (necrosis, apical periodontitis) | Approved; final MP4 rendered locally and sent as a file (approved character) |
| 03 | `DentalEp03` | Why a crown after root canal treatment (structure loss, cusp fracture, ferrule, options) | Owner liked it; + Cover03 + Turkish `DentalEp03TR` delivered |
| 04 | `DentalEp04` | Clean radiograph, but why does it hurt? (pulpitis, cracks, clinical tests) — Turkish voice | Rendered locally and sent as a file; awaiting feedback |
| 05 | `DentalEp05` | The first permanent molar at age six (eruption without a predecessor, grooves, sealant) | Delivered (CI render, 1281 f, voice null test −20 dB) |
| 06 | `DentalEp06` | Referred pain «الألم المُحال» (felt in the treated 36, source = inflamed 26; trigeminal convergence; exam before treatment) | CI render; voice null test gain 1.0, lag 0, SFX −32 dB |
| 07 | `DentalEp07` | Secondary caries under a filling «التسوّس تحت الحشوة» (looks sound outside; caries at the gingival margin, painless; periodic exams and bitewings) | Voice null test lag 0, gain 1.0, SFX −27.6 dB |

**Next episode:** `ep08`. Use the default style (DESIGN_GUIDELINES §0) at the permanent 3D standard (§0b, `studio3d/`). Follow the skill `dt-sidi-creative-studio` when the owner uploads a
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
