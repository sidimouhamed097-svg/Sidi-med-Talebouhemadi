# Ep02 creative brief: when the pain disappears («اختفاء الألم لا يعني الشفاء»)

**Voice:** `public/episodes/ep02/Dt_Sidi_Episode02_Voice_Pro.m4a` (41.1 s, AAC mono 48 kHz).
**Dialect notes:** Levantine (يوجعك، لحالك، مو، لهيك، لسّه، دايماً، يصرّخ).

## 1. Narration analysis
- **Summary:**
  - Severe night pain that suddenly vanishes feels like healing.
  - Sometimes it means the pulp has died: bacteria remain, spread through the root canals and
    can cause periapical inflammation or an abscess.
  - Don't wait for the tooth to "scream" again.
- **The one idea:** silence is not health. When pain disappears, that's sometimes a sign that
  the problem has progressed.
- **Emotional rhythm:**
  - 0–4 s: suffering (empathy);
  - the 4.5–5.45 s pause («وفجأة…»): suspense;
  - 6.5–8.5 s: relief (warm);
  - 9.04 s «بس»: the twist (cold);
  - 14.6–23 s: escalating danger, then decline;
  - 23.7 s: eerie silence;
  - 25.5–33 s: the hidden threat spreads (rising menace);
  - 33.7–37.3 s: the lesson (firm);
  - 37.9–40.8 s: call to action.
- **Science and accuracy notes:**
  - **Pulpitis:** deep caries reaches the pulp → inflammation → vasodilation and oedema inside
    rigid dentin walls → pressure → severe throbbing pain, often worse lying down at night.
  - **Necrosis:** the blood supply fails. The pulp turns grey-brown from the crown towards the
    roots, nerve fibres stop conducting, and the pain can stop.
  - **Infection:** bacteria colonise the necrotic canal system, exit through the apical foramen
    and cause apical periodontitis: bone resorption seen as a radiolucent halo, and possibly an
    abscess (a pus collection).
  - **Nuance (on screen):** necrosis is *one* possible reason pain stops, not the reason in
    every case. Only an examination can tell.
  - **Anatomy to draw right:** lower first molar with two roots and their canals, enamel,
    dentin, pulp chamber plus horns, artery, vein and nerve entering at the apex, PDL, lamina
    dura, trabecular bone, gingiva.

## 2. Three directions

### A: «الإشارة الصامتة» The Silent Signal *(chosen)*
- **Concept:**
  - Pain is a *signal*. A glowing pain-signal monitor (an ECG-like trace) is the episode's
    through-line, from the character's night agony to the tooth's nerve.
  - When the pulp dies, the trace **flatlines**: silence that looks like peace but is death.
  - A second trace, "infection", keeps rising under the silence.
- **Hook:** frame 0 is an extreme close-up of a man in bed at 03:17, eyes squeezed and a hand
  pressed to his jaw. A red throb pulses in his cheek in time with a heartbeat. The pain trace
  is spiking.
- **Techniques:**
  - character animation with a frontal face rig and expressions;
  - cinematic night and morning lighting;
  - an X-ray lens transition from the face into the jaw;
  - a 2.5D anatomical **block diagram** (tooth in bone, in perspective);
  - microscopic bacteria;
  - a signal monitor HUD;
  - kinetic typography for the verdict.
- **Mechanism:** shown inside the block: the pulp goes red and swollen, then grey and dark,
  the nerve pulses fade out, bacteria travel down the canals, and an apical lesion and
  abscess form.
- **Risks:** a character drawn in SVG must not look primitive (needs a careful rig and
  lighting). Lots of scenes in 41 s means a tight edit.

### B: «ملف القضية» The Case File
- **Concept:** a detective/CSI story. Morning relief is stamped "CASE CLOSED"; then the dentist
  reopens the case with evidence: an X-ray film, a periapical radiolucency, a timeline board.
- **Hook:** a crime-scene-tape style "3:17 AM, victim can't sleep".
- **Risks:**
  - It's gimmicky and text-heavy, which drifts toward slides.
  - Less anatomical beauty.
  - The detective tone fights the empathy of the opening.

### C: «البيت والإنذار» The House and the Alarm
- **Concept:** a visual metaphor. The tooth is a house and the nerve is its alarm system.
  Intruders (bacteria) cut the alarm wires; the house goes quiet while they move into the
  foundations (bone).
- **Hook:** an alarm siren blaring in a dark house at night.
- **Risks:**
  - The metaphor needs constant translation back to anatomy, and medical accuracy is diluted.
  - The owner asked for a real character and real anatomy.

## 3. Scores (1–5)

| | Impact | Accuracy | Retention | Originality vs Ep01 | Total |
|---|---|---|---|---|---|
| A | 5 | 5 | 5 | 5 | **20** |
| B | 3 | 4 | 4 | 4 | 15 |
| C | 4 | 3 | 4 | 4 | 15 |

## 4. Decision

**Chosen:** A, "The Silent Signal".

**Why:**
- It turns the narration's central irony (silence ≠ health) into one readable visual: the
  flatline.
- It's empathetic first, then scientific.
- It satisfies every story point requested: night pain, morning relief, twist, face-to-tooth
  dive, pulpitis, necrosis, spread, abscess, the message.

**Different from Ep01:**

| | Ep01 | Ep02 |
|---|---|---|
| Story | Procedure story | Patient story |
| Opening | Paradox headline | Character hook |
| Anatomy | Front cross-section | Perspective bone block |
| Palette | Gold clinical | Moonlight, sunrise and X-ray teal |
| Stakes device | Rewind | Signal monitor plus flatline |

**Reused from the library:** `DtSidiOutro`, `Brand`, `Subtitles`, fonts, `smoothPath`/`lerpPts`,
`ramp`/`kf`.

**New assets:**
- character rig (frontal face with expressions, hand, body poses);
- bedroom at night and in the morning;
- X-ray lens and jaw X-ray;
- molar-in-bone block (vessels, nerve, canals, trabecular bone, PDL, apical lesion, abscess);
- signal monitor;
- Ep02 SFX: heartbeat, throb, scan, zap, beep, flatline, birds…
