# Dt Sidi Design Guidelines

Permanent identity rules for every Dt Sidi episode. The **concept** of each episode changes; the
**identity** below does not, unless the owner approves a change, and then this file is updated.

## 0. Default direction (owner, Ep03): premium scientific medical documentary

From Ep03 on, every episode defaults to this style unless the owner asks otherwise.

- **No cartoon characters,** animated avatars, fictional animated patients or childish
  illustration. No exaggerated effects.
- **Professional clinical and anatomical visualisation:**
  - photorealistic or procedural 3D teeth where possible (`src/episodes/ep03/tooth3d.ts`,
    `Stage3D`);
  - anatomically accurate sections;
  - macro camera moves.
- **Palette:** dark navy (#07111f / #0d1d36), ivory (#f3ecdf) and a subtle teal (#5fc9bc).
  - Amber and a muted red appear only for stress and fracture.
- **Typography:** minimal and sophisticated.
  - Atlas-style callouts: an Arabic term with a small Latin caption.
  - Small teal kickers over Arabic headings.
- **Illustrative content is labelled** as illustrative («محاكاة توضيحية»).
  - Radiograph-style images only if they are clearly labelled illustrative.
  - Never invented cases, radiographs or statistics.
- **Credibility:** every claim is checked against reliable literature (AAE, peer-reviewed).
  - A discreet reference line before the end.
  - Full references in the caption (`docs/episodes/epNN/caption.md`).
- **Brand:** "Dt Sidi — DENTAL EDUCATION" (`Brand03`). The owner's real portrait appears **only**
  in the outro, with the signature «لأنو من حقك تفهم علاجك».

## 0b. Permanent 3D quality standard (owner-approved, Ep05)

From Ep05 on, any anatomy on screen meets this bar. The owner approved it as the standard for **all** future
episodes. It is built from the shared library `studio3d/` (README there), never rebuilt per episode.

**Models**
- Professionally sculpted, legally licensed models only (University of Dundee @DundeeDental, CC BY 4.0).
- Credit them in the caption.
- Procedural geometry only for what no licensed model covers (gum, bone, arches). It must reach the same realism.

**Render**
- Blender/Cycles plates: 64 samples, OIDN, AgX Medium High Contrast, full 1080×1920.
- Remotion only composites them: HUD, subtitles, voice, SFX.

**Materials**
- Library materials: subsurface enamel with a wet clear-coat, stippled gum with subtle vessels, trabecular bone.
- Cut faces are layer-coloured: enamel, DEJ, dentin, pulp, PDL, lamina dura, follicle, neurovascular canal.

**Light and camera**
- The soft studio rig: warm key, teal rim, cool fill.
- Real depth of field.
- Hero shots are lit from the buccal side.
- Slow, motivated moves: orbit, push-in, macro occlusal.

**Highlighting**
- A fresnel glow shell: gold for the hero structure, teal for development.
- Never a flat colour wash.

**Text pinned to anatomy**
- HUD pins use the same camera as the plates (`src/studio/cinema3d.ts` `project`), so leader lines land on the structure.

**Approval gate**
- Before a full render, send 3 full-resolution stills and a 5-second motion preview at final quality.
- Wait for the owner's approval.

## 1. Format

- 1080×1920 portrait, 30 fps, H.264 (yuv420p, CRF 18) + AAC 320 kbps, 48 kHz stereo.
  `remotion.config.ts` already sets these.
- **Duration = the narration**, plus the branding outro tail when it runs past the voice.
  - The voice is never trimmed, sped up or stretched; the visuals adapt to it.
- **Safe zones** (Instagram/TikTok UI):
  - Keep key content between y ≈ 170 and y ≈ 1700.
  - Keep the right edge (x > 960, y 900–1700) free of essential text, because of the platform's
    action buttons.

## 2. Brand

- **Corner mark:** "Dt Sidi" in white Playfair Display 700, 50 px, top-left at (64, 78), with a
  thin white fade line under it.
  - It is visible for the whole episode and hands over to the outro.
  - No other logo or watermark, ever.
- **Closing sequence:** `DtSidiOutro` (`src/components/brand/DtSidiOutro.tsx`), about 3 s,
  entering on the narration's **final words**. It is approved and established; reuse it as-is
  unless the owner asks for changes.
  - Real portrait (`public/brand/dt-sidi-portrait.png`) on midnight navy, with a soft blue glow
    and a gold ring.
  - "Dt Sidi" in white, then "DENTAL EDUCATION", then «معلومات ونصائح لصحة الفم والأسنان».
  - Icons احفظ — شارك — تابع, drawn on one by one.
  - Its own subtle sound (`public/sfx/outro.wav`).
- **Portrait:**
  - Never alter facial features, glasses, beard, skin tone or scrubs.
  - Never cartoonize.
  - Edits are limited to background removal, edge clean-up and gentle light/contrast.
  - Reprocess with `scripts/prepare_portrait.py`.

## 3. Colour

| Token | Value | Use |
|---|---|---|
| Midnight navy | `#03081a` → `#0b1a3d` | Brand/outro backgrounds |
| Clinical dark | `#03060b` | Episode base |
| Ice | `ACCENT.ice` (cool blue-white) | Enamel, neutral labels, light |
| Gold | `#d8b878` / `ACCENT.gold` | Premium accents, "the key idea", rims |
| Red | `ACCENT.red` | Danger, pulp, exposure, errors (✕) |
| Amber | `ACCENT.amber` | Warning, caries |
| Teal / Green | `ACCENT.teal` / `ACCENT.green` | Treatment, health, success (✓) |
| Violet | `ACCENT.violet` | Bacteria / microbiology |

Rules:
- Colour carries meaning; keep it consistent across episodes.
- Use at most one strong accent per scene.
- Glows are soft. Never use saturated neon blobs; the "blue cure blob" was rejected.

## 4. Typography

| Role | Font | Notes |
|---|---|---|
| Arabic headlines, CTA | Noto Kufi Arabic 800 (`arabicDisplay`) | Kinetic, short (≤ 4 words) |
| Arabic body, subtitles, labels | IBM Plex Sans Arabic 500/700 (`arabic`) | Always `direction: rtl` |
| Latin display (brand) | Playfair Display 700 (`serif`) | "Dt Sidi" only, plus elegant titles |
| Latin UI chips | Inter 500/600 (`sans`) | Small English medical term chips |

- Fonts are bundled locally in `public/fonts`, loaded in `src/fonts.ts`, with unicode ranges so
  Arabic and Latin each use the right face. Never load web fonts at runtime.
- **Headlines:**
  - At most about 900 px wide; they must never overflow, which has happened before.
  - Pair each with a small English chip (e.g. "Selective caries removal") for credibility.
- **Subtitles:**
  - Word-level karaoke from the reviewed transcript, about 3–6 words per line.
  - Key words are highlighted in gold with an underline (`hl: true`).
  - Write them exactly as spoken, in the owner's dialect, but correct transcription errors.
- **Gradient-clipped text:** never combine `background-clip: text` with `text-shadow`, because
  the shadow shows through and the text turns silver. Use `filter: drop-shadow()` instead.

## 5. Medical illustration

- **Accuracy:**
  - Anatomy proportions must be right: pulp-chamber size, horn positions, enamel/dentin
    thickness, root and furcation with bone, gingiva.
  - Check against textbook cross-sections before animating.
- **Style:** premium 2.5D SVG.
  - Layered gradients, enamel rods and dentin tubule texture, rim/key light.
  - Depth through parallax and light, not cartoon outlines.
- **Morphing:** shapes are point arrays drawn as smooth Catmull-Rom paths (`smoothPath`), so
  keyframes can morph (`lerpPts`), e.g. cavity stages.
- **Biology:**
  - Bacteria and particles must be **countable and readable**, not clutter.
  - Constrain them to their anatomical region (point-in-polygon).
- **Instruments:**
  - Realistic silhouettes (handpiece, excavator, curing light) with correct angles of approach.
  - When the hook calls for it, the instrument is already in frame on frame 0.

## 6. Motion

- **Camera:** keyframed and eased, focusing on the region the narration names.
  - Labels follow the camera through `project()`, with on-screen clamping.
- **Depth:** use background parallax.
  - Avoid CSS 3D transforms and always-on filters on the world layer: Chrome rasterises them
    before the zoom and softens close-ups. Filter only when the effect is active.
- **Easing:**
  - Use `Easing.bezier(0.22, 1, 0.36, 1)` or out-cubic for entrances; light back-easing only for
    small UI pops.
  - No linear moves, bounces or spins for their own sake.
- **Every scene moves:** the camera drifts, light breathes, and the finale has motion.
  Static frames are a defect.
- **Transitions:** dissolves, light sweeps, focus pulls and match cuts on anatomy.
  Avoid gimmicky wipes.
- **Taste limits:**
  - No childish animation, no excessive particles, no lens-flare spam.
  - Premium means restraint.

## 7. Sound

- No music.
- **Procedural SFX** (`scripts/generate_sfx.py`, `generate_outro_sfx.py`): whoosh, drill, tick,
  impact, scrape, rewind, cure, fill, chime, warning, outro.
- **Levels:** effects are at least 17 dB under the voice overall; individual hits at volume
  0.1–0.4.
- **Sync:** place effects on visual events, which are themselves synced to words.
  - Don't cover consonants of key words with impacts.
- **Verify** with an audio null test:
  - render audio (`--codec=wav`);
  - subtract the voice;
  - the gain must be 1.0, the lag 0 samples, and the residual ≤ −17 dB.

## 8. Layout grid (portrait)

| Zone | y range | Content |
|---|---|---|
| Brand | 60–140 | Corner mark (top-left) |
| Headline | 160–330 | Kinetic headline + chip |
| Stage | 330–1450 | Main illustration / camera world |
| Cards | 1080–1450 | Overlay cards (comparisons, verdicts, meters), when needed |
| Subtitles | ~1500–1650 | Karaoke subtitles, with a legibility scrim |
