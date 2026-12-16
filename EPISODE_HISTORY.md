# Episode History

The studio's memory: one entry per episode, newest first. Read it before inventing a new episode,
so you don't repeat a concept or a mistake.

---

## Ep01: Selective caries removal («ترك التسوس… عن قصد؟!»)

**Status:** delivered, awaiting the owner's approval to merge (PR #2).

| Item | Value |
|---|---|
| Compositions | `DentalEp01` (current), `DentalEp01V1` (backup: first voice, original timing) |
| Voice | `public/episodes/ep01/Dt_Sidi_New_Voice_Final.m4a` (41.5 s); first take `Dt_Sidi_Voice_Clean_Fast.m4a` (39.9 s) |
| Length | 42.27 s (1268 frames): voice plus the outro tail |
| Latest render | Run 49885866430, artifact `DentalEp01-run12.mp4` |
| Dialect | Levantine-flavoured Arabic (شوف هون، هيك، لهيك، مو) |

### Concept and hook
- **Concept:** a single cinematic molar cross-section that lives through the whole procedure,
  moving from danger to strategy to seal to a living pulp to the verdict. The camera does the
  storytelling.
- **Hook:** the paradox headline «ترك التسوس… عن قصد؟!» with the handpiece already touching
  deep caries on frame 0, plus an impact and a warning sting.
- **Structure:**
  1. hook → «ليش؟»;
  2. anatomy labels;
  3. the full-removal danger (pulp exposure, red alarm, shake);
  4. **rewind**;
  5. selective removal (periphery clean, affected layer left);
  6. liner, composite and cure (sealed);
  7. bacteria starved (nutrients blocked, activity meter falls);
  8. vital pulp and tertiary dentin (root canal ghost struck out);
  9. caution card;
  10. verdict card (✕ amount removed / ✓ tooth preserved);
  11. outro.

### What worked (keep as quality benchmark)
- The **rewind** pattern break at the stakes moment: desaturate, scanlines, reverse.
- **Morphing cavity keyframes** read clearly as clinical steps.
- Labels that **follow the camera** (`project()`) with clamping.
- **Verdict card** with ✕ strike-through and a gold ✓: a strong, clear takeaway.
- **Karaoke subtitles** with gold key words.
- Procedural SFX with every hit tied to a visual.
- The **story-clock + time-warp** architecture: re-voicing changed only timing; all 27 beats
  landed with 0 ms error.
- The **portrait outro** (`DtSidiOutro`).

### Mistakes found in QC (don't repeat)
- **Anatomy:**
  - the pulp chamber was drawn oversized at first;
  - the furcation showed a black hole until the bone filled the full width.
- **Hook:** the instrument was missing on frame 0.
- **Text and labels:**
  - the headline overflowed the frame width;
  - labels drifted offscreen at zoom (fixed by clamping to x 300–780, y 560–1360).
- **Bacteria:** at first cluttered and unreadable; now they are fewer and confined to the band.
- **Restoration:**
  - the composite was overexposed;
  - the curing light made a blue blob instead of a cone.
- **Rendering:**
  - a CSS 3D tilt and an always-on identity filter softened close-ups (both removed);
  - the finale was static (fixed with camera keys plus a gold rim);
  - the outro's floor-fade layer ended in a hard edge (fixed with a gradient fading at both ends);
  - text-shadow on gradient-clipped text made the name look silver (fixed with
    `filter: drop-shadow`).
- **Time warp:** per-word anchors produced 0.36–9× speed extremes. Use line starts plus story
  beats, with Fritsch–Butland tangents (final range 0.42–3.3×).

### Technical limits met
- In the sandbox, remotion.media, Google Fonts and the artifact blob store are blocked; see
  `CLAUDE.md`.
- Whisper:
  - It runs only on GitHub Actions.
  - PyAV decode broke, so decode with ffmpeg.
  - It mishears Levantine words. Ep01 corrections:
    - شوفهم → شوف هون
    - وبيترى → وبيترك
    - العاجل → العاج
    - بحشفة → بحشوة
  - Words kept as heard: ينقطع، بينظف، لأن.
- Git tags can't be pushed. Back up with compositions plus commits (`2cc7de3` = the first
  version).

### Owner feedback and approvals
- Wants the voice untouched: no speed, pitch or quality changes. Re-voicing must keep 100 % of
  the visuals.
- Asked for a premium portrait outro: midnight navy, gold/blue light, «Dt Sidi / Dental
  Education / معلومات ونصائح لصحة الفم والأسنان», احفظ — شارك — تابع. Built as `DtSidiOutro` and
  now part of the identity.
- Wants a permanent studio with original concepts per episode (this documentation system).
