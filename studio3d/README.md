# studio3d: the Dt Sidi cinematic 3D library

Since Episode 05, every Dt Sidi episode that shows anatomy uses this **hybrid pipeline**:

1. Licensed, professionally sculpted models are prepared once into render-ready meshes.
2. Blender/Cycles renders photoreal transparent plates (PNG) in parallel on GitHub Actions.
3. Remotion composites the plates with the typography, subtitles, the untouched voice and SFX.

**Reuse what's here, don't rebuild it.** An episode adds only:
- its own shot timeline (what the camera sees, and when);
- any new anatomy it needs.

## What's in the library

| Path | What it holds |
|---|---|
| `models/dundee/` | University of Dundee, School of Dentistry scans (CC BY 4.0). Teeth: 71–75 (primary), 34, 35, 36 (permanent). `orient.json` holds per-model orientation fixes. `ATTRIBUTION.md` holds the sources and the **required caption credit**. |
| `blender/look.py` | Render settings: Cycles, OIDN, AgX Medium High Contrast, transparent film, 1080×1920. Also the navy world, the **approved soft studio light rig** (warm key, teal rim, cool fill), a physical DOF camera, `aim_camera(cam, shot)` and `render_shots(...)`. |
| `blender/materials.py` | **Approved materials:** `mat_enamel` (SSS + wet clear-coat), `mat_gum` (stippled mucosa, subtle vessels, SSS), `mat_bone`, `mat_section` (vertex-coloured cut faces), `mat_plaque`, `mat_sealant`, `mat_glow` (fresnel highlight shell). |
| `blender/meshlib.py` | `MeshLib`: each PLY is imported once per job and instanced per frame. `place(..., separate=True)` gives overlays their own data copy. |
| `blender/teeth.py` | Turns a sculpted GLB into the studio tooth frame: <ul><li>load, PCA orient, scale to the real crown width;</li><li>enamel/cervical/root colours;</li><li>root-growth stages (`clip_below`);</li><li>sectioned teeth with layered cut faces (`cap` + `layers`: enamel, DEJ, dentin, pulp chamber and canals);</li><li>occlusal groove maps and centre lines;</li><li>surface-following layers (`heightfield`: plaque, sealant).</li></ul> |
| `src/studio/cinema3d.ts` | Shared camera language for Blender and Remotion: `Cam`, `orbit`, `blendCam`, `project` (pins text to 3D points), easing helpers. |
| `src/studio/hud3d.tsx` | HUD over plates: palette `C` (navy, ivory, gold hero, teal development), `Kicker`, `Title`, `Pin` (leader line to the anatomy), `Note`, `AR` (Arabic-Indic digits). |
| `src/episodes/ep05/SubtitlesAR.tsx` | Arabic word-by-word subtitles. Exported from `src/studio`. |

**Conventions**
- 1 unit = 11 mm.
- three.js space (y up) in TypeScript; Blender (x, −z, y) in Python. The conversion is `look.to_b`.
- Tooth frame: Blender +Z occlusal, +X distal for a right-side tooth, −Y buccal.

## Reference implementation (Ep05): copy and adapt per episode

| File | What it does |
|---|---|
| `scripts/ep05/prep_dundee.py` | Model table (crown widths and heights in mm) → all the tooth meshes and stages the episode needs. |
| `scripts/ep05/prep_section.py` | Realistic jaw cross-section sheets: <ul><li>bone: trabecular Voronoi, graded cortex, lamina dura;</li><li>PDL, follicles, the neurovascular canal;</li><li>gum: epithelium and connective tissue, papillae.</li></ul> |
| `scripts/ep05/render.py` | The episode's scene builders (arch, section, molar, caries) on top of the library. |
| `src/episodes/ep05/timeline05.ts` → `scripts/ep05/make-shots.ts` | The single source of truth for every frame's 3D state. |
| `.github/workflows/ep05-blender.yml` | <ul><li>meshes job;</li><li>plates matrix (6 frames per job);</li><li>compose (Remotion) → MP4 artifact.</li></ul> Push `scripts/epNN/request.json` to start it. |

## Quality standard (permanent)

**Models and accuracy**
- Use professionally sculpted, licensed anatomical models (CC BY or CC0), credited in the caption.
- Never use crude procedural teeth for hero shots.
- Check anatomy against references: crown widths, cusp count, root count, eruption order.

**Lighting and render**
- Cycles at 64 samples, full resolution, with OIDN.
- AgX look and the soft studio rig.
- Real depth of field (fstop 0.4–1.4, fov 20–30 for macro shots).

**Highlighting and camera**
- Highlight with a fresnel glow shell (gold = the hero structure, teal = development), never with flat colour.
- Camera moves are slow and motivated: orbit 6–12°/s, push-ins, macro occlusal views lit from the buccal side.

**Workflow**
- Approval gate: send 3 full-res stills, then a 5-second motion preview at final quality.
- The full render runs only after the owner approves.

## Running locally (sandbox)

```bash
python -m venv bvenv && bvenv/bin/pip install bpy==5.3.1 scipy pillow
bvenv/bin/python scripts/ep05/prep_dundee.py studio3d/models/dundee <procMeshes> <out>
bvenv/bin/python scripts/ep05/prep_section.py <out>
bvenv/bin/python scripts/ep05/render.py <out> shots.json plates --res 0.4 --samples 20 --frames 300:301
```

Timing: res 0.4 at 20 samples takes ≈ 6 s/frame; full res at 64 samples takes ≈ 150 s/frame.
Use the CI matrix for anything longer than a few frames.

## Finding more models

- Sketchfab API (the environment holds the credential): search `downloadable=true` with license `cc-by` or `cc0`.
- Prefer the **@DundeeDental** collection, a teaching set covering all permanent and primary teeth.
- Rejected: Z-Anatomy/BodyParts3D (CC BY-SA, adult, low detail, no occlusal grooves).
