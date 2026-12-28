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

---

## Ep02 · `DentalEp02` · «اختفاء الألم لا يعني الشفاء» (Pain gone ≠ healed)

- **Voice:** `public/episodes/ep02/Dt_Sidi_Episode02_Voice_Pro.m4a`, byte-identical, 41.1 s.
- **Render:** run 50073853981, artifact 17124719616 (`DentalEp02-run13.mp4`).
  ffprobe: h264 1080×1920 at 30/1, 1273 frames; aac 48 kHz stereo.
- **Length:** 42.43 s / 1273 f; the outro starts on «مرّة ثانية» (39.44 s).
- **Concept:** «الإشارة الصامتة» (The Silent Signal), chosen over "Case File" and "House and
  Alarm" (see `docs/episodes/ep02/brief.md`). Pain is shown as a **signal** on a monitor.
  The signal falling silent is the twist, not good news.

### Structure
1. **Hook (frame 0):**
   - A cartoon-cinematic man at night, awake in bed, hand pressed on his jaw.
   - The eyes are squeezed, sweat beads, and a red throb glows over the hand with an inset red
     vignette pulse.
   - Moonlight comes from the window, the bedside clock shows 3:00, and the "Pain signal"
     monitor spikes.
2. **Night → morning:** sunrise flare at «اختفى»; the room turns warm and he smiles («الحمد لله»).
3. **Twist at «بس»:**
   - The frame freezes with a cold grade and heartbeat.
   - An **X-ray lens opens on his jaw** and shows the periapical radiolucency.
   - The lens grows to full screen; «≠ الشفاء».
4. **Into the tooth:**
   - A 2.5D anatomical block (lower first molar in bone, gum, IAN), «⟲ قبل أسابيع…».
   - Caries deepens → pulpitis (red pulp, fast nerve impulses, fast heartbeat).
   - Necrosis front travels down → the nerve stops and the monitor goes **flat**, with an irony
     inset «الحمد لله… راحت».
   - UV reveals bacteria filling the canals and leaving the apices → apical periodontitis →
     abscess.
   - A monitor second trace, "Infection", climbs while pain is flat.
5. **Nuance chip:** «موت العصب أحد الأسباب المحتملة لاختفاء الألم — وليس كلّها».
6. **Message:** a flatline broken by a gold/red ≠: «اختفاء الألم ≠ الشفاء».
7. **Action:** in the morning room he books a dental check (phone card ✓ تم الحجز) → `DtSidiOutro`.

### New techniques (reusable; see PROJECT_STATUS library)
- An SVG **viewBox camera** (`kit.ts`): sharp zooms and `toScreen()` for screen-space callouts.
- A **character rig** driven by expression parameters (pain, squeeze, smile, surprise,
  concern…). It has blurred facial modelling and light grades for moon, sun, phone and cold.
- **X-ray mode on the same anatomical model**, so the lens transition is seamless.
- A necrosis front built from a userSpaceOnUse gradient plus a clip, with sampled polylines for
  blood cells, impulses and bacteria.
- A pain/infection **Monitor** with an integrated-phase ECG trace.

### Mistakes found in QC (don't repeat)
- First character pass:
  - rectangular window light;
  - a glove-like hand;
  - visible shading circles on the cheeks;
  - a floating hand-on-chest;
  - an ugly phone in hand.
  Fixes: blurred modelling, a smooth hand outline plus a sleeve, the phone off-screen with only
  its glow.
- First tooth pass:
  - the pulp chamber was too wide and boxy;
  - the bone looked like leopard spots;
  - the UV was muddy;
  - the abscess looked like a cartoon;
  - the premolar had two roots.
  Fixes: narrower pulp with horns, blob trabeculae, UV drawn before the bacteria, an organic
  abscess, a single-root premolar.
- The hook pain was weak at first: the throb glow sat under the hand. It now draws over the hand,
  with a red vignette and a squeezed grimace.
- Callouts collided or clipped (the X-ray lesion label vs the thesis, apical periodontitis at the
  left edge). Always check callouts at their screen position.
- Effects over speech: the impacts at «بس», the abscess and «مو دليل» were trimmed. The final mix
  has the voice ×1.000 per channel, lag 0, effects −22.9 dB overall.

### Transcript corrections (whisper → spoken)
يجعك→يوجعك · للوب→للبّ · الالتهاب شديد→التهاب شديد · يختفى→يختفي · للأنسج→للأنسجة ·
مدلل→مو دليل · الصرخ→يصرّخ · تعجه→تعالجه · أن→إنّ. Word starts were snapped to silence
ends (whisper attaches pauses to the next word).

### Accuracy notes
- Necrosis is presented as **one possible** reason pain disappears.
- Apical periodontitis and abscess are shown as possible consequences.
- The call to action is a dental examination, not self-diagnosis.

### Character v3: the owner's approved 3D renders (final)
- **History:** the generic man (v1) was delivered first. The owner asked for a personal character.
  A code-drawn SVG rig (v2: "sculpted light" height map, then 3 stylised concepts) was **rejected**
  as unnatural, exaggerated and flat. **Rule: never draw the owner's face in code/SVG again.**
- The owner then generated his own Pixar-style 3D character images (turnaround + 6 shots: night
  toothache in bed, smiling in bed, neutral close-up, eyes-closed relief close-up, phone in bed,
  presenting gesture) and approved using them directly.
- **Pipeline (all free, local):**
  1. rembg `birefnet-general`, one image per process (one model load per process; two in a row
     ran out of memory).
  2. Bed shots: rembg removes pillows/blanket, so the wall was flood-filled instead (OpenCV,
     tolerance 1–3, seeded from the top and sides) and merged with the person mask. Where a pillow
     matches the wall colour, restore it with a hand polygon.
  3. Blink frames: transplant the closed eyelids from the eyes-closed render onto the open-eye plate
     (per-eye similarity from the eye corners, `cv2.seamlessClone`, ellipse ≈ 0.64 × 0.33 of the eye
     width). Shown for blink frames only (`blinkAt`/`blinkOnce`).
  4. Export WebP q92 with alpha; keep out of git (`.git/info/exclude`).
- **Animation (`ImageCast.tsx`):** plates with breathing (scale at the hips), sway, throb kick;
  one camera over all bed plates with a blurred bedroom backdrop at 0.45 depth and dust at 1.4
  depth; grade by CSS filter + multiply/screen overlays (moonlit night → sunrise time-lapse → warm
  morning → cold twist). **Bug met:** CSS transforms scale about the element centre; camera layers
  need `transformOrigin: "0 0"`.
- **Final:** rendered locally (1273 f, h264 1080×1920 30/1, aac 48 kHz stereo, 42.45 s). Null test:
  voice gain 0.998 (AAC), lag 0, effects −22.8 dB.
- **Owner feedback:** approved character and animation; wants personal images kept off the public
  repo, and the MP4 delivered as a file.

- **Speed request (owner, after delivery):** «زيد سرعته اشوي». Delivered a 1.1× copy made from the
  final MP4 with ffmpeg (`setpts=PTS/1.1`, `atempo=1.1`: voice pitch preserved): 1157 f, 38.59 s.
  The normal-speed master stays. This is an owner-requested exception to the «never change the
  voice speed» rule. For future episodes, ask whether he wants a faster final pace.

## Ep03 · `DentalEp03` · «ليش التلبيسة بعد علاج العصب؟» (Why a crown after root canal treatment)

- **Voice:** `public/episodes/ep03/Dt_Sidi_Episode03_Voice_Pro.m4a`, 40.6 s, mono, unchanged.
- **Composition:** 41.0 s / 1230 f. The outro starts at «تابعني» 37.05 and holds to the end, so the
  voice is never cut.
- **Owner's brief:** premium scientific medical documentary.
  - No cartoon characters, avatars or fictional patients.
  - Photorealistic 3D where possible, navy / ivory / teal.
  - References verified (AAE), shown discreetly at the end and listed in full in the caption.
- **Docs:** brief, storyboard and the caption with references are in `docs/episodes/ep03/`.

### Concept: The Anatomy Lab
- **One procedural 3D lower molar,** a specimen on a dark navy set with a teal rim light. It is
  sectioned, shows decay, loses structure, is prepared and crowned.
- **Clinical 2D sections, bucco-lingual,** carry the biomechanics:
  - cyclic load from the opposing cusp, cusp wedging and the stress map;
  - the crack starts, runs down the root and the fragment separates;
  - after the crown, the load spreads through the tooth.
- **A typographic question and a firm «لا»,** then the decision factors with a 3D trio: direct
  filling, onlay, full crown.
- **Hook:** the specimen turns under the title «لماذا يحتاج السنّ تلبيسة بعد علاج العصب؟». It is
  visible on frame 0 and works muted.

### New techniques (reusable)
- **Procedural 3D teeth** (`src/episodes/ep03/tooth3d.ts`):
  - signed distance fields (smooth min/max, tapered roots, cusps, grooves, pulp with horns, canals)
    meshed with three's `MarchingCubes` over non-uniform bounds;
  - per-vertex tissue colours, anti-aliased with soft SDF coverage;
  - clinical states as SDF booleans: section, caries, MOD + access, gutta-percha, crown preparation
    with a 2 mm ferrule, ceramic crown shell, onlay, direct filling. Geometry is cached per state.
- **`Stage3D`** (`Stage3D.tsx`):
  - studio lighting: RoomEnvironment through PMREM, warm key, teal rim, cool fill;
  - transparent canvas over an HTML backdrop; tissue, ceramic and ghost materials;
  - `project3` pins HTML labels to 3D points; `lerpCam`.
- **`Section2D`:** a morphable clinical section, with cusp flexure, a crack path that splits the
  fragment through clip paths, bone and gingiva faded with a mask, a PDL line, and the crowned mode
  with the ferrule.
- **`Hud03`:** atlas-style `Callout` (dot, hairline leader, Arabic term with a Latin caption),
  documentary `Heading`, `Pill`, `Chapter` index, `Brand03` ("Dt Sidi — DENTAL EDUCATION").
- **WebGL rendering:** works locally with `--gl=swangle`. `scripts/qc-stills.mjs` reads
  `REMOTION_GL=swangle`. A full render takes about 10 min at concurrency 4.

### Accuracy notes
- **The only statistic** is Reeh et al. 1989 (in vitro relative stiffness loss: access 5 %, occlusal
  20 %, MOD 63 %), shown with its citation.
- **No radiographs, cases or invented numbers.** The 2D biomechanics are labelled «محاكاة توضيحية».
- **Ferrule** ≥ 2 mm (AAE 2004; Juloski 2012). **Cuspal coverage for posterior teeth** (AAE 2004).
- **Aquilino & Caplan 2002** is cited without effect sizes, because the study is retrospective.

### Transcript corrections
التسوز→التسوّس, دورة→دور, عد→عاد. Words after pauses were snapped to the end of the silence.

### Mistakes found in QC (don't repeat)
- **Frame 0:** the hook heading faded in from 0, so frame 0 had no title. Start hook text at
  `from = -1`.
- **3D framing:** the first framing was too close. The tooth filled the frame and covered the
  headings. At fov 20 use a camera distance of about 13–15; keep the tooth between y ≈ 450 and
  1400.
- **Crown shell:** the SDF crown shell (tooth − prep) left a 0.006 skin over the whole root, which
  showed as striped z-fighting. Cap it at the finish line (`0.058 − y`).
- **Vertex colours:** hard thresholds stair-step on the section face. Use soft coverage
  (`cover(d)`).
- **Callouts:** right-aligned callouts need about 250–400 px left of the leader end, or the text
  leaves the frame.
- **2D crowned section:** a teal "calm stress" glow over the crown made the ceramic read as teal.
  Keep the stress glow on the root.

### Owner feedback
- The owner liked the video («الفيديو حلو») and asked for an Instagram cover: `Cover03` (a still, 1080×1920, with the key content inside the 3:4 grid crop).
- **Turkish version** (owner's request «اريدك تسوي الفيديو مترجم للتركي»): `DentalEp03TR`.
  - Same Arabic voice and timing.
  - Turkish line subtitles (`SubtitlesLine`; key words in gold) and every on-screen label
    translated (`strings.ts`).
  - Inter Latin-Extended fonts were added for ğ, ş and İ.
  - The outro takes the optional props `latin` and `labels`; its defaults are unchanged.
  - Turkish caption in `docs/episodes/ep03/caption_tr.md`.
  - **Lessons:**
    - Turkish labels are longer, so `Callout` wraps within the frame in LTR mode.
    - A translated pill may collide with others; give translations their own timing when needed.
- **New permanent direction (owner, Ep03):** premium scientific medical documentary is the default
  style for future episodes (see DESIGN_GUIDELINES §0 and CREATIVE_PLAYBOOK §1).

## Ep04 · `DentalEp04` · «Röntgen Temiz, Peki Neden Ağrıyor?» (Turkish voice)

- **Voice:** `public/episodes/ep04/Voice_Clean_Fast.m4a` (44.4 s, Turkish), transcribed with
  `transcribe.yml` `language=tr`. Corrections: perkisyon → perküsyon, ipuçlar → ipuçları, hikayeyi → hikâyeyi.
- **Concept:** "the image vs the story". An illustrative radiograph is computed from the same
  procedural molar used in 3D, so the film and the 3D cross-section line up pixel for pixel; a scan
  line dissolves one into the other, then a split view shows "outside: normal film / inside: pulpitis".
- **Hook (frame 0):** film on a lightbox + title «Röntgen temiz, peki neden ağrıyor?»; a red pain
  pulse on «ağrıyor» and a teal analysis scan that finds nothing.
- **Scenes:** radiograph → 3D reveal · split view · push into the pulp, inflamed pulp + glow ·
  split again ("Belirgin değişiklik yok", Bender & Seltzer 1961) · macro crack drawn on the 3D
  enamel + bite load (AAE) · clinical examination: duration graph, cold pellet (cotton pliers),
  percussion with the mirror handle, bite stick on one cusp, all clues glow · synthesis diagram
  (radiograph = one node; history, thermal, percussion, bite → "Doğru tanı") · Playfair statement
  «Doğru tedavi, doğru tanıyla başlar.» · Turkish outro (labels Kaydet / Paylaş / Takip et).
- **Honesty:** the film carries "TEMSİLİ GÖRÜNTÜ · ILLUSTRATIVE — gerçek hasta röntgeni değildir".
- **QC fixes:** test camera pulled back so the duration graph clears the crown; instruments now
  appear only for their own test (they looked like clutter in standby); the crack polyline was
  smoothed in screen space (snapping made it zig-zag); closing tooth moved under the statement;
  crack callout removed (low contrast on white enamel); long pills shortened to one line.
- **Audio:** null test gain 0.999, lag 0, worst window −19.3 dB (first pass −13.4 dB from a whoosh
  in a voice pause and the outro SFX → whoosh 0.035, outro `sfxVolume` 0.13).
- **Note:** the brief said "use the attached cover" but no cover was attached; the Ep03/Cover03
  direction was used.
- **Lessons:** Turkish needs latin-ext for the serif too; judge SFX in pauses, not only over speech;
  a computed radiograph from the 3D model is a strong, honest alternative to real patient films.

## Ep05 · `DentalEp05` · «الضرس الدائم الأول بعمر ٦ سنين» (the first permanent molar at age six)

**Voice and transcript**
- Voice: `public/episodes/ep05/Voice_Clean_Fast_3.m4a`. Correction: «الدرس» → «الضرس».

**Concept**
- A premium realistic 3D documentary.
- The six-year molar erupts behind the primary teeth with no predecessor, so parents mistake it for a baby tooth.
- An age ruler and lifeline show development. A jaw section shows the premolar germs and the 6 rising.
- The occlusal grooves are traced, then plaque, sealant flow and curing light, then the ١–٥ + gold ٦ count.

**Pipeline evolution (the main lesson)**
1. Procedural three.js teeth: the owner said they "look artificial".
2. Blender/Cycles plates of the same procedural meshes: better light, still artificial.
3. **Licensed sculpted models** (University of Dundee, CC BY 4.0, via the Sketchfab API) + Cycles + Remotion HUD. **Approved.**

The owner then made this the **permanent standard** for all episodes and asked for a reusable library, so
nothing is rebuilt per episode. That library is `studio3d/` (README there; DESIGN_GUIDELINES §0b).

**Approval gate that worked**
- 3 full-res composited stills, then a 5-second motion preview at final quality, built in CI.
- Only then the full render.

**Jaw section realism**
- Dense vertex-coloured section sheets (`scripts/ep05/prep_section.py`):
  - bone: trabecular Voronoi struts, cortex graded thicker at the inferior border, lamina dura, PDL;
  - follicles in the crypts;
  - the neurovascular canal, with soft fascicles and the artery and vein;
  - gum: epithelium and connective tissue, papillae.

**Mistakes (don't repeat)**
- Glow shell and tooth shared mesh data, so the glow repainted the tooth. Use `MeshLib.place(separate=True)`.
- A broad fresnel rim made the tooth look ghostly. Use Facing³.
- The closing camera was on the unlit lingual side. Keep hero shots lit from the buccal side.
- Model orientation: PCA long axis plus per-model fixes (`orient.json`).
  - Primary molars came in flipped; the incisors were turned 180°.
  - Premolars: the major axis was buccolingual.
- Section: `find_nearest` with a radius limit let sheets cover teeth. Use bbox-limited ray parity.
- The "smooth max" in Python was really a smooth *min* (wrong sign of `h`). The bone outline then spilled to the grid edge.
  Port SDF helpers exactly (`smax = -smin(-a, -b)`) and check the outline on a still.
- Dark gum colours plus dense vessels read as a maroon band. Use lighter CT/epithelium and sparse vessels.
- Pulp too large in cuts. Use stricter thresholds; root canals use a row-wise horizontal maximum.

**Infrastructure**
- `workflow_dispatch` returns 404 for workflows that are not on the default branch. Trigger with a push of `scripts/ep05/request.json`.
- Code commits use `[skip ci]`; the request is its own commit.
- Cancel the PR "Render video" runs that the push also triggers.

**Credit (caption):** «نماذج الأسنان ثلاثية الأبعاد: University of Dundee, School of Dentistry (CC BY 4.0)».


## Ep06 · `DentalEp06` · «الألم المُحال» (referred pain)
- **Voice:** `public/episodes/ep06/voice_enhanced_2.m4a`, 38.6 s, byte-for-byte (the owner's upload was already enhanced).
- **Concept:** where it hurts is not always the source. A real (CC BY) skull opens on frame 0, with the source (the glowing inflamed pulp of 26, seen through translucent enamel) and the perceived site (a hollow ring on 36) in one image.
- **Story beats:**
  - a continuous dive into a section of the treated 36 (gutta-percha, core, trabecular bone, IAN canal);
  - a pull-back and tilt to 26, then its section with the inflamed pulp;
  - clean trigeminal pathways, with V2 to the ganglion and the brain;
  - an intraoral map with rings on 27, then 36;
  - convergence on shared neurons;
  - the skull, "where the patient points";
  - an illustrative radiograph;
  - the exam (mouth mirror, cold pellet with vapour, percussion taps, results table);
  - a gold 26 finale on «أيّ سن».
- **New techniques (reusable):**
  - `scripts/ep06/prep_context.py`:
    - skull/head fitted by anatomical landmarks (ICP failed: the skull's teeth are oversized);
    - SDF gingiva and alveolar bone hugging the roots (smin of an inflated-teeth field with a narrow core);
    - one section plane per arch;
    - a procedural histology sheet: enamel gradient, dentin mantle and grain, odontoblast line, PDL, cortical lamellae, a trabecular network from band-pass noise ridges, sinus floor, IAN nerve/artery/vein, anti-aliased.
  - `render.py`:
    - clean rim-only glass (no refraction noise);
    - translucent enamel veil to show a pulp;
    - per-material `fade` mixes;
    - mouth mirror aimed between the camera and the teeth;
    - spherical-falloff refrigerant vapour.
  - HUD `Ring`: the perceived site is always a hollow ring, never linked to the source.
- **Accuracy rules learnt:**
  - Never draw pain travelling tooth to tooth.
  - Show the source in the pulp, show the perceived site as a ring, and show convergence in the nucleus.
  - Percussion after irreversible pulpitis: "قد يكون مؤلماً", not always painful.
  - A root-filled tooth does not respond to cold.
- **Mistakes found in QC (don't repeat):**
  - slab-shaped gum/bone looked like a denture;
  - a transmissive glass skull gave noisy shards (use a low-opacity bone, or none);
  - a generic base-mesh face reads artificial (the owner rejected it, so prefer real anatomy);
  - a flat SVG hand clashed with the 3D;
  - too many pins duplicated the subtitles.
- **Owner feedback:**
  1. "Too repetitive and static": diversify the shots and tissues.
  2. "Significantly better": the final pass covered the hook showing source vs perceived, replacing the face, simplified nerves, larger subtitles (`Subtitles06`, 60 px), fewer labels, and strongest emphasis on the final line.
- **Transcript corrections:** السنة→السن; الاتهاب→الالتهاب; لهي→لهيك; بيع→بأي; عليها→عليه; «برضو» (uncertain).

**Delivery (round 3):** run 51837376870 (#2), MP4 artifact 17878984630 (h264 1080×1920 30/1, 1204 frames, AAC 48 kHz stereo, 40.15 s, 19.1 MB), cover artifact 17879009033 (v1; replaced by cover v2, the hook framing with the glowing 26 pulp mid-frame, because the section close-up read cluttered at full size). 142 plate jobs, none failed. Lessons: a fixed 8-frame chunk ranged from 1 to 75 min per job; 60 frames were exact holds. Both are now handled (held-frame copy, cost-balanced chunks).

## Ep07 · `DentalEp07` · «التسوّس تحت الحشوة» (secondary caries)

- **Owner direction (explicit, this episode):**
  - Light 2D medical illustration in the style of a reference reel the owner shared (style only;
    not committed, topic and author not copied).
  - No 3D models, no cartoon characters, no dark backgrounds.
  - The drawings themselves animate in sync with the words.
- **Concept:** one original mesio-distal section of a lower molar with an MO composite, on one camera.
  - Hook: the polished outside view. A teal scan line then cuts it into the section, where the
    hidden lesion waits under the gingival margin.
  - «كيف» rewinds to a healthy margin. Then the time ticks, the marginal gap opens (morph), and
    bacteria arrive and settle as biofilm.
  - Acid follows, then the outer and wall lesion, then the spread in dentin; the pulp stays calm
    (flat trace «لا ألم»).
  - Verdict cards: «لا ألم ≠ سن سليم» and «حشوة ≠ حماية للأبد».
  - Explorer and mirror at the margin, then a simulated bitewing card (labelled) with a target ring
    and «اكتشاف مبكر».
  - Finale: the outside view with a gold rim and prevention chips, then the light outro.
- **Voice:**
  - Unchanged and whole. The owner asked to remove long pauses, but the longest pause is 0.64 s, so
    none was removed.
  - Transcript fixes: تحزب→تحسّ, مدليل→مو دليل (clip pass), والأشياء→والأشعة,
    مجرد علاجة→بمجرد علاجها.
- **Brand on light:** a navy "Dt Sidi" corner mark with a gold DENTAL EDUCATION line, and
  `OutroLight07`, a light copy of the approved outro. `DtSidiOutro` itself is unchanged.
- **QC fixes:**
  - The gap had a dark blob outside the tooth (now clipped to the tooth).
  - Bacteria showed behind the outside view (now hidden).
  - The radiograph crown was cropped (reframed).
  - The no-pain pill wrapped (now on one line).
  - The biofilm looked rectangular (now a rounded blob).
  - The final tooth touched the headline (camera lowered).
