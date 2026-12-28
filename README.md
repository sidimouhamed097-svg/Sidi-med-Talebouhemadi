# 🎬 Dt Sidi Studio

A creative medical-video production studio for **Dt Sidi**: original Arabic dental-education Reels
synced to Dr. Sidi's own voice. **Workflow:** upload a voice recording and ask for the next
episode; Claude runs the whole production and delivers the MP4 link.

| Studio file | Purpose |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Hard rules, commands, sandbox limits |
| [`.claude/skills/dt-sidi-creative-studio/SKILL.md`](.claude/skills/dt-sidi-creative-studio/SKILL.md) | Step-by-step production pipeline (+ brief / storyboard / QC templates) |
| [`DESIGN_GUIDELINES.md`](DESIGN_GUIDELINES.md) | Permanent brand identity: type, colour, motion, sound, layout |
| [`CREATIVE_PLAYBOOK.md`](CREATIVE_PLAYBOOK.md) | How each episode gets an original concept |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | Compositions, infrastructure, asset library, open items |
| [`EPISODE_HISTORY.md`](EPISODE_HISTORY.md) | What each episode did, what worked, mistakes and lessons |

Reusable building blocks for new episodes are exported from `src/studio`.

## Technical base

The studio runs entirely from an iPhone. Videos are written in **React + TypeScript** with [Remotion](https://www.remotion.dev) and rendered to MP4 for free by **GitHub Actions**.

| Setting | Value |
|---|---|
| Resolution | 1080 × 1920 (vertical, 9:16) |
| Frame rate | 30 fps |
| Test video | `StudioIntro`, 10 s (300 frames) |
| Output | H.264 MP4 + PNG thumbnail |

## Project layout

```
src/
  index.ts              Remotion entry point
  Root.tsx              Registers compositions (size, fps, duration, default props)
  StudioIntro.tsx       10-second test video: timeline of the three scenes
  constants.ts          Resolution, fps, colour palette
  fonts.ts              Loads the bundled fonts
  components/           Background, film overlay, light sweep, cinematic transition
  scenes/               TitleScene, PillarsScene, FinaleScene
public/fonts/           Playfair Display + Inter (SIL Open Font License)
.github/workflows/
  render-video.yml      Renders the MP4 and uploads it as an artifact
```

## Episodes

### `DentalEp01`: selective caries removal (42.3 s)

A dental educational reel synced to the narration `public/episodes/ep01/Dt_Sidi_New_Voice_Final.m4a`
(used byte-for-byte, 41.5 s). The Dt Sidi branding outro enters on the final words
(«بأفضل حالة ممكنة», 39.28 s) and runs 3 s, so the video ends 0.8 s after the voice.

The visuals are authored once on a "story clock". Each recording is synchronised by a smooth
monotone time warp between its words and the story beats (`src/episodes/ep01/narration.ts`), so a
new voice only changes timing, never the design. **`DentalEp01V1`** is the backup: the first
version with the first narration (`Dt_Sidi_Voice_Clean_Fast.m4a`, 39.9 s), unchanged.

| File | Role |
|---|---|
| `src/episodes/ep01/transcript.ts` | Reviewed word-level transcript of the first narration (story clock) |
| `src/episodes/ep01/transcript2.ts` | Reviewed transcript of the new narration + time-warp anchors |
| `src/episodes/ep01/narration.ts` | Narration versions and the time warp |
| `src/episodes/ep01/timeline.ts` | Beat sheet, camera keyframes, clinical state over time |
| `src/episodes/ep01/geometry.ts` | Molar cross-section anatomy (morphable shapes) |
| `src/episodes/ep01/Tooth.tsx` | 2.5D tooth renderer: enamel, dentin tubules, pulp, lesion, bacteria, restoration |
| `src/episodes/ep01/Instruments.tsx` | Handpiece, spoon excavator, curing light |
| `src/episodes/ep01/Hud.tsx` | Brand, kinetic Arabic headlines, labels, karaoke subtitles |
| `public/sfx/` | Procedural sound effects (`scripts/generate_sfx.py`) |

### Reusable branding outro: `DtSidiOutro`

`src/components/brand/DtSidiOutro.tsx`, about 3 s, with a preview composition `DtSidiOutro`. It shows
the portrait cut-out on midnight navy with gold and blue light, then "Dt Sidi / Dental Education /
معلومات ونصائح لصحة الفم والأسنان", then the احفظ — شارك — تابع icons, plus its own sound
(`public/sfx/outro.wav`). To use it in a new episode:

```tsx
<Sequence from={Math.round(lastWordsStart * fps)} durationInFrames={OUTRO_SECONDS * fps}>
  <DtSidiOutro />
</Sequence>
```

- **Portrait:** `public/brand/dt-sidi-portrait.png`, made by `scripts/prepare_portrait.py`. Background
  removal uses the free BiRefNet-portrait model via rembg, plus a gentle natural clean-up; the face
  is never altered.
- **Sound:** `scripts/generate_outro_sfx.py`.

Tools: `scripts/transcribe.py` (+ the **Transcribe narration** workflow, free faster-whisper) and
`scripts/qc-stills.mjs` (renders QC frames). Arabic fonts: IBM Plex Sans Arabic and Noto Kufi Arabic (OFL).

## Rendering in the cloud (GitHub Actions)

The workflow **Render video** runs:

* automatically on every push or pull request that changes `src/`, `public/` or the config (all compositions, in parallel), and
* manually from **Actions → Render video → Run workflow**, where you can choose the composition and pass JSON props, e.g.
  `{"title":"MY BRAND","subtitle":"Spring collection","tagline":"Shop now"}`

Each run uploads the **MP4 file itself** (not a ZIP) and a thumbnail as artifacts, kept for 30 days. A summary table of the video's properties appears on the run page.

GitHub Actions is free for public repositories. Private repositories get a free monthly minute allowance. One render takes about 2–3 minutes.

## Running locally (optional, needs a computer)

```bash
npm install
npm run dev        # Remotion Studio preview in the browser
npm run render     # -> out/studio-intro.mp4
npm run still      # -> out/thumbnail.png (frame 150)
npm run typecheck
```

---

<div dir="rtl">

## 📱 الاستخدام من الآيفون

### تشغيل الريندر
1. افتح تطبيق **GitHub** أو موقع github.com في Safari.
2. ادخل إلى المستودع ثم **Actions** ثم **Render video**.
3. اضغط **Run workflow** واختر الفرع، ويمكنك تغيير النصوص عبر حقل `props`، ثم اضغط **Run workflow**.

### تنزيل الفيديو
1. بعد اكتمال التشغيل (علامة ✅ خضراء)، افتح صفحة التشغيل في **Safari** وأنت مسجّل الدخول إلى حسابك، لأن تنزيل الـ Artifacts غير متاح عادةً من داخل تطبيق GitHub.
2. انزل إلى قسم **Artifacts** واضغط على اسم ملف ‎.mp4‎.
3. يُحفظ الملف في تطبيق **الملفات (Files)** داخل مجلد التنزيلات. افتحه للمشاهدة، ثم اضغط زر المشاركة ثم **حفظ الفيديو** لإضافته إلى الصور.

</div>
