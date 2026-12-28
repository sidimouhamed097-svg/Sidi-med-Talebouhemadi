# Dt Sidi Creative Playbook

How the studio invents each episode. The design guidelines say what Dt Sidi **looks and sounds**
like; this file says how to **think** so that every episode feels new.

## 1. Philosophy

- **Every episode has its own concept.** It needs a governing visual idea that could only belong
  to this topic. "Tooth cross-section + headlines + subtitles" is a toolkit, not a concept.
- **Previous episodes are a benchmark, not a template.** Each one must beat the last on at least
  one axis: illustration fidelity, a camera idea, a metaphor, or pacing.
- **Science first.** A beautiful but inaccurate shot is a failure. When unsure, simplify, but
  never falsify.
- **Restraint is premium.** One strong idea per scene beats five effects.
- **Default direction (from Ep03, owner's choice): premium scientific medical documentary.**
  - Invent each episode's concept inside that frame: clinical 3D, sections, biomechanics,
    restorative materials.
  - No cartoon characters or avatars. See DESIGN_GUIDELINES §0.
  - "Three directions" still applies. Directions differ in visual idea and storytelling, not in
    switching to cartoons.
- **The voice leads.** Find the emotion and rhythm in the recording; the picture breathes with
  it.

## 2. The three-directions method (mandatory, every episode)

After transcribing and understanding the narration, write **three distinct creative directions**
in `docs/episodes/epNN/brief.md`. Use the template in the skill. Each direction has:

- a one-line concept and a governing visual idea;
- a hook (the first 1.5 s);
- the main techniques it would use (see §5);
- how it shows the key scientific mechanism;
- risks: accuracy, legibility, build complexity, similarity to past episodes.

**Score each direction from 1 to 5 on:**
1. visual impact;
2. scientific accuracy;
3. viewer retention (hook, pattern breaks, payoff);
4. originality versus `EPISODE_HISTORY.md`.

Pick the highest total; break ties on accuracy. Record the reason. Directions must truly differ,
for example "inside the tissue (micro)" vs "patient story (macro)" vs "visual metaphor".

## 3. Hooks (first 1.5 seconds)

The hook must work **muted** and **on frame 0**. Start in the middle of the action, never with a
logo or a fade from black.

Proven and candidate patterns:

| Pattern | Example |
|---|---|
| Paradox headline + action already happening | "ترك التسوس… عن قصد؟!" with the handpiece touching caries on frame 0 (Ep01) |
| Extreme macro, then reveal | Start inside a dentinal tubule, then pull back to the whole tooth |
| Myth stamped false | A common belief appears, then a red ✕ stamps it |
| Countdown or consequence | "6 months later…" before showing the cause |
| Patient moment | Close-up of a wince when drinking cold water, freeze-frame, then a label |
| Split-screen before/after | Two outcomes run in parallel; viewers wait to see which wins |
| Impossible camera | Fly through enamel into the pulp in one move |

**Rule:** don't use the same hook pattern in two consecutive episodes.

## 4. Storyboard discipline

- Write a **timestamped storyboard** (`docs/episodes/epNN/storyboard.md`) from the reviewed
  word timings. Each beat is anchored to the **word** that triggers it.
- **Pattern break every 2–4 s:** a camera move, a scale change, a new layer, a card, or a
  colour shift.
- Peak moments (danger, reveal, payoff) get the strongest visual and the cleanest frame.
- Reserve the last 3 s for the established Dt Sidi outro, entering on the final words.
- Before building, check that each beat:
  - can be understood muted;
  - is legible at phone size;
  - is accurate.

## 5. Technique menu (choose what serves the story)

| Technique | Good for | Notes / existing assets |
|---|---|---|
| 2.5D anatomical cross-section | Caries, pulp, restorations, endo, perio | `ep01/Tooth.tsx`, `geometry.ts` (molar) |
| Morphing shapes | Stages of disease or treatment | `lerpPts` + `smoothPath` |
| Microscopic view | Bacteria, biofilm, enamel demineralisation, tubules | Point-in-polygon containment; keep counts readable |
| Instruments in action | Procedures | `ep01/Instruments.tsx` (handpiece, excavator, curing light) |
| Patient scenario / character | Symptoms, habits, emotions | Build original stylised but dignified characters; no cartoon gags |
| Visual metaphor | Abstract ideas (sealing = cutting supply lines) | One metaphor per episode, clearly mapped |
| Before/after or split screen | Outcomes, choices | Clear labels ✓/✕, same framing on both sides |
| Interactive-looking diagram | Steps, decision trees | Glass cards, meters, toggles; looks like a UI, not a slide |
| Kinetic typography | Key claims, myths, numbers | ≤ 4 words; synced to the spoken word |
| Data / meters | "Activity drops", "risk rises" | `ActivityMeter` pattern from Ep01 |
| Rewind / time manipulation | "What if we had…?" | Ep01 rewind: desaturate, scanlines, reverse motion |
| Camera fly-through | Spatial understanding | Keyframed camera with `project()` for labels |

**Rule:** don't force every technique into every video. Two or three primary techniques per
episode is usually right.

## 6. Retention craft

- Ask the question early, then answer it visibly (Ep01: «ليش؟» → the reveal).
- Put a mid-video "stakes" moment (danger, mistake, rewind) around 35–50 % of the runtime.
- Payoff: show the result (healthy pulp, the saved tooth) before the outro.
- Add a caution or nuance when the science needs it (Ep01: «بس انتبه»). It builds trust.
- Close on a clear verdict card or image, then the outro.

## 7. Critical review (before render)

Render QC stills at every beat (`scripts/qc-stills.mjs`) and review them as a harsh art director.
Check:
- anatomy proportions;
- legibility at phone size;
- overlaps;
- empty or static frames;
- softness or blur;
- clutter;
- colour discipline;
- safe zones;
- the hook on frame 0;
- that the outro enters on the final words.

Fix the weak scenes and re-check. Do at least one improvement pass; Ep01 needed several. Log
what you fixed in `EPISODE_HISTORY.md`.

## 8. Learning loop

- After each episode, record in `EPISODE_HISTORY.md`:
  - concept and hook;
  - techniques;
  - what worked;
  - mistakes;
  - technical limits;
  - owner feedback.
- Owner feedback becomes a rule:
  - visual or brand preferences go in `DESIGN_GUIDELINES.md`;
  - creative preferences go in this file;
  - process rules go in the skill.
- Anything built for one episode that another could use is promoted to `src/studio/` or
  `src/components/` and listed in `PROJECT_STATUS.md` (asset library).
