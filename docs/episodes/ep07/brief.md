# Ep07 creative brief: التسوّس تحت الحشوة (secondary caries)

**Voice:** `public/episodes/ep07/voice_ep07.m4a` (36.07 s, unchanged; longest pause 0.64 s, so none
removed) · **Dialect:** Levantine (برّه، لهيك، مو، يساعدونا).

**Owner direction for this episode (explicit, overrides the default dark 3D look for Ep07 only):**
- 2D medical illustration on a light, softly graded background.
- Clear anatomical lines; harmonious enamel, dentin, pulp and gingiva colours; light shading for depth.
- Zoom, morphing and smooth transitions between the outside view and the section.
- Short, elegant Arabic headlines with coloured key words.
- No 3D models, no cartoon characters, no dark backgrounds.
- The drawings themselves animate, and every motion explains the sentence being spoken.
- The owner's reference video is a style reference only (not committed, not copied); every drawing here is original.

## 1. Narration analysis
- **Summary:** a filling can look perfect while new caries grows under its margin, painlessly, so only
  periodic exams and radiographs find it in time.
- **The one idea:** no pain and a filling do not mean a healthy tooth.
- **Rhythm:** a calm reassurance broken by «بينما تحتها» (3.9 s), the question «بس كيف» (6.7 s), a slow
  mechanism (8.3–14.9 s), «والمفاجأة» (14.9 s), two verdicts (19.5 s, 23.5 s), the solution (27.5 s),
  and the reminder (31.8 s).
- **Accuracy notes:**
  - Secondary caries (caries adjacent to restorations, CARS) is new primary caries at the
    tooth–restoration margin. It is most frequent at the **gingival (cervical) margin of Class II
    restorations**, where biofilm stagnates.
  - It has an **outer lesion** on the tooth surface next to the margin, and a **wall lesion** along the
    interface. Wider marginal gaps and ditches favour it. It is not "the filling rotting".
  - Early dentin caries is often painless. Pain comes late, as pulpal inflammation.
  - Detection: clinical exam of the margins plus **bitewing radiographs**. Under a radiopaque composite
    the lesion shows as a radiolucency below the gingival margin. The radiograph is a drawn simulation
    («محاكاة توضيحية»).
  - Prevention: periodic exams, radiographs when needed, fluoride toothpaste and interdental cleaning.

## 2. Three directions

### A: "The perfect surface" — outside → section reveal (chosen)
- One mesio-distal lower molar with an MO (Class II) composite.
- The hook is the polished outside view. A scan line then cuts it open into the section, and the lesion is
  already waiting under the margin.
- After that, one continuous camera travels on the same drawing: margin macro, gap, biofilm,
  demineralisation, spread in dentin, calm pulp, explorer, bitewing, healthy finale.
- Morphing point-array shapes (`smoothPath`/`lerpPts`) drive the gap and the lesion.

### B: "Two teeth" — split screen, an outwardly identical pair, one sound and one decayed underneath
- Strong comparison, but it halves the stage and the anatomy becomes small on a phone.

### C: "Time-lapse calendar" — months flip while the margin degrades
- Good for "مع مرور الوقت", but it is a gimmick for the rest and repeats the clock idea.

## 3. Scores (1–5)

| | Impact | Accuracy | Retention | Originality vs history | Total |
|---|---|---|---|---|---|
| A | 5 | 5 | 5 | 5 (first light 2D episode, first outside→section scan cut) | 20 |
| B | 4 | 4 | 4 | 3 | 15 |
| C | 3 | 4 | 3 | 3 | 13 |

## 4. Decision
**Chosen:** A.

**Why:** one drawing and one camera keep the viewer oriented. The reveal *is* the message: it looks
healthy, and it isn't.

**Library and new assets:**
- From the library: `smoothPath`, `lerpPts`, `pointInPoly`, fonts, SFX and the ep01 molar section
  (`OUTER`, `DENTIN`, `PULP`, bone and gum) as the anatomical base.
- New, in `src/episodes/ep07/`:
  - the Class II restoration;
  - the marginal gap and the outer and wall lesion keyframes;
  - the light palette;
  - light subtitles and a light brand mark;
  - a light version of the outro (same portrait, text and icons). The approved navy `DtSidiOutro` is
    unchanged.
