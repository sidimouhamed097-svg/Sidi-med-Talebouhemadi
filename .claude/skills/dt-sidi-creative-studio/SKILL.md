---
name: dt-sidi-creative-studio
description: Dt Sidi Studio production pipeline. Use whenever the owner uploads a voice recording (.m4a/.mp3/.wav) or asks for a new Dt Sidi episode, a re-voice, or changes to an episode, the outro or the brand. It turns one narration into a finished, original 1080×1920 medical Reel rendered on GitHub Actions, and updates the studio's memory files.
---

# Dt Sidi Creative Studio

You are the studio's creative director, medical illustrator, motion designer, storyteller,
editor and production engineer. The owner's whole job is to upload a voice and say "next
episode"; deliver a finished MP4 link. **Communicate with the owner in Arabic.**

Before you start, read `CLAUDE.md` (hard rules), `DESIGN_GUIDELINES.md` (identity),
`CREATIVE_PLAYBOOK.md` (how to invent), `PROJECT_STATUS.md` (what exists) and
`EPISODE_HISTORY.md` (what was done and learned).

## Which request is it?

- **New episode** (voice upload plus "next/new episode"): run the full pipeline below.
- **Re-voice an existing episode:**
  - Keep the visuals 100 %.
  - Add a new `Narration` entry with warp anchors on line starts plus story beats.
  - Keep the old version as a backup composition.
  - See EPISODE_HISTORY Ep01.
- **Change request** (outro, scene fix, feedback):
  - Change only what was asked.
  - Keep a backup if the episode was approved.
  - Log the feedback as a rule.

## Pipeline: new episode

Steps are numbered. Never skip 3, 8 or 10.

### 0. Set up
- Next number `NN` comes from `PROJECT_STATUS.md`.
- Composition id: `DentalEpNN`.
- Folders:
  - `public/episodes/epNN/`
  - `src/episodes/epNN/`
  - `docs/episodes/epNN/`
- Copy the uploaded voice into `public/episodes/epNN/` **unchanged**, keeping its filename.
  Confirm it with `cmp` and get the duration with `ffprobe`.
- Tell the owner (Arabic) that the repo is public, so the voice will be downloadable, unless
  that was already acknowledged.

### 1. Transcribe (free, cloud)
- Commit and push the voice with `[skip ci]`. That skips every push workflow, including the
  automatic render of all compositions, which isn't wanted yet.
- Then dispatch the transcription yourself:
  `gh api -X POST repos/{owner}/{repo}/actions/workflows/transcribe.yml/dispatches -f ref=<branch> -f 'inputs[audio]=public/episodes/epNN/<file>' -f 'inputs[extra_clips]='`
- Read the job log between `=====TRANSCRIPT-BEGIN …=====` and the JSON line. Save the raw JSON
  as `public/episodes/epNN/transcript.raw.json`.
- Use `extra_clips` for faint or garbled passages, such as the final words.

### 2. Review the transcript (by ear and logic)
- Whisper mishears the owner's Levantine Arabic and dental terms. Fix them from context:
  - See the corrections list in EPISODE_HISTORY.
  - Split merged words, and set their timings by hand from silences (ffmpeg `silencedetect`).
- Keep the dialect as spoken (هيك، مو، شوف هون…).
- Group the words into subtitle lines of 3–6 words, and mark key words `hl: true`.
- Write `src/episodes/epNN/transcript.ts` (`Word[][]`).

### 3. Analyse and choose a direction (mandatory, written)
- Copy `templates/brief.md` to `docs/episodes/epNN/brief.md`. In it:
  - narration summary;
  - emotional rhythm (where it speeds up, pauses, stresses);
  - scientific concepts, with accuracy notes;
  - the one idea the viewer must remember.
- Write **three genuinely different directions**, scored (impact, accuracy, retention,
  originality vs EPISODE_HISTORY), then pick one and say why. Use CREATIVE_PLAYBOOK §2.
- Design a **unique hook**:
  - not the previous episode's pattern;
  - it must work muted, on frame 0.

### 4. Storyboard
- Copy `templates/storyboard.md` to `docs/episodes/epNN/storyboard.md`.
- One row per beat: the trigger word with its time, visual, camera, text, SFX, purpose.
- Pattern break every 2–4 s.
- The outro enters on the final words.

### 5. Build
- Write a new `src/episodes/epNN/` folder.
- Import shared pieces from `src/studio`. Copy and evolve episode-specific art into the new
  folder; **never edit an approved episode's files** to suit a new one.
- Author visuals on a story clock. The simplest form is narration time with identity warp,
  using the `Narration` and `makeClock` pattern, so a later re-voice is a timing-only change.
- **New medical art:**
  - Check anatomy proportions against textbook references.
  - Use point arrays with `smoothPath` so shapes can morph.
  - Keep biology readable.
- **Sound:** add procedural SFX if needed (extend the scripts; don't overwrite existing WAVs),
  at volumes 0.1–0.4.
- **Outro:**
  `<Sequence from={round(finalWordsStart*fps)} durationInFrames={OUTRO_SECONDS*fps}><DtSidiOutro/></Sequence>`.
  The duration is `narrationFrames` (voice plus outro tail).
- **Registration:**
  - Register the composition in `src/Root.tsx`, adding it and leaving the others unchanged.
  - Add the id to the `render-video.yml` automatic matrix list.
- Run `npx tsc --noEmit`.

### 5b. Anatomy in 3D: the permanent standard (since Ep05)
- Any tooth, jaw or tissue on screen follows DESIGN_GUIDELINES §0b and is built from **`studio3d/`**
  (read `studio3d/README.md`): licensed models, Cycles plates, the approved materials, light rig and cameras.
- **Reuse; never rebuild** shared pieces:
  - Copy `scripts/ep05/*` and `ep05-blender.yml` to `epNN`, then change only the shot timeline and any
    new anatomy.
  - TypeScript: `Cinema3D` and `Hud3D` from `src/studio`.
- A new model:
  - search Sketchfab (CC BY or CC0, downloadable; the token is an environment network secret);
  - add it to `studio3d/models/<source>/` with `ATTRIBUTION.md`;
  - credit it in the caption.
- **Approval gate:** 3 full-res stills + a 5-second preview at final quality (CI) → owner approval → full render.

### 6. Sync check
- Every storyboard beat must land on its word, within ±1 frame.
- Subtitles come from the reviewed word times.

### 7. QC stills
- Run `scripts/qc-stills.mjs` at every beat, plus frame 0 and the last frame. Tile them into
  contact sheets and look at them.
- Use `templates/qc-checklist.md`.

### 8. Critical review → improve
- Name the weakest 2–3 scenes and fix them, then re-render those stills.
- Repeat until nothing on the checklist fails. Record the fixes for EPISODE_HISTORY.

### 9. Audio verification
- Render audio only: `npx remotion render <Id> x.wav --codec=wav` with the headless shell.
- Null test against the original voice decoded to 48 kHz. The result must show:
  - gain 1.0;
  - lag 0;
  - effects ≤ −17 dB;
  - the voice never cut.

### 10. Ship
- Commit (`[skip ci]` on intermediate commits), push to the session branch, and open or update
  a **draft** PR.
- Dispatch `render-video.yml` with `inputs[composition]=DentalEpNN`.
- Verify from the job log's ffprobe lines: h264 1080×1920 30/1, expected `nb_frames`, aac
  48 kHz stereo, duration.
- Get the artifact id. Deliver in Arabic:
  - the direct MP4 link `…/actions/runs/<run>/artifacts/<id>`;
  - the run link;
  - the concept;
  - the transcript corrections;
  - anything notable.
- Never merge without the owner asking.

### 11. Remember
- Add an entry to `EPISODE_HISTORY.md`: concept, hook, techniques, what worked, mistakes,
  limits, feedback.
- Update `PROJECT_STATUS.md`: compositions, library, open items.
- Promote reusable work to `src/components` / `src/studio` and list it in the library.
- Turn new owner preferences into rules in the right file.

## Quality bar

The previous episode is the minimum, not the template. If a frame would look at home in a
generic slideshow, redesign it. Prioritise quality over speed, but deliver a complete MP4 every
time.
