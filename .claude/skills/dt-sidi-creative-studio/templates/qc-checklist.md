# QC checklist (every episode, before the cloud render)

## Science
- [ ] Anatomy proportions are correct: pulp size and horns, enamel/dentin thickness, roots,
  bone, gingiva.
- [ ] Procedure steps are in the right order, with instruments at correct angles.
- [ ] No claim on screen goes beyond what the narration says.

## Picture
- [ ] Frame 0 is a hook: action already happening, no fade from black.
- [ ] No static frame longer than about 1 s; the finale moves.
- [ ] Close-ups are sharp: no filters or 3D transforms on the zoomed world layer.
- [ ] No hard edges from overlay layers; gradients fade at both ends.
- [ ] Biology and particles are readable, not clutter.
- [ ] Colour meanings are consistent (DESIGN_GUIDELINES §3), with one strong accent per
  scene.

## Text
- [ ] Headlines fit the width (≤ 900 px) and are short.
- [ ] Labels stay on screen (clamped) and don't cover the key anatomy.
- [ ] Subtitles are correct Arabic, RTL, synced word by word, and key words are highlighted.
- [ ] Nothing important sits in the platform UI zones (DESIGN_GUIDELINES §1).
- [ ] "Dt Sidi" corner mark is visible, with no other logo.

## Sync and sound
- [ ] Every beat lands on its word (±1 frame).
- [ ] Null test passes: gain 1.0, lag 0, effects ≤ −17 dB, voice never cut.
- [ ] No music.

## Brand close
- [ ] `DtSidiOutro` enters on the final words, and the last frame is the complete outro.

## Delivery
- [ ] Cloud render verified from the log: h264 1080×1920 30/1, frame count, aac 48 kHz stereo.
- [ ] Direct MP4 link delivered in Arabic.
- [ ] EPISODE_HISTORY and PROJECT_STATUS updated.
