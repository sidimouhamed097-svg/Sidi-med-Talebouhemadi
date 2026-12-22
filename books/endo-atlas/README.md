# Endodonti Görsel Klinik Atlası (Endodontic Visual Clinical Atlas)

A separate project from the video studio. It is a Turkish, A4, print-ready atlas that is about
90 % figures. It shares only the anatomical model library and the Blender modules in `studio3d/`
and changes nothing in the Remotion episodes.

## Status

Three sample pages are waiting for the owner's design approval:

| Page | Chapter | Model |
|---|---|---|
| 1 | Bölüm 1, pulpa ve kök kanalı anatomisi | Dundee maxillary first molar with MB2 |
| 2 | Bölüm 5, giriş kavitesi (5 steps) | the same tooth, access computed from its pulp |
| 3 | Bölüm 8, manuel ve döner alet preparasyonu (6 steps) | GIDPTD mandibular molar, MB canal |

The remaining chapters (15 in total) follow after approval.

## Rules for this book

- **Language and length:**
  - All text is in Turkish.
  - Use short numbered captions; never long theory paragraphs.
- **Figures:**
  - Use real, licensed 3D anatomy only (`studio3d/models/*/ATTRIBUTION.md`).
  - No primitive, cartoon or "plastic" drawings.
  - Every 3D image is labelled **"3B görselleştirme, gerçek hasta görüntüsü değildir"**.
  - Synthetic images are never presented as patient cases.
  - Clinical photographs and radiographs may be used only with a verified licence or with the
    owner's own consent. None are in the book yet.
- **Sources:**
  - Each page lists its references.
  - Cite only sources that were actually checked.
  - Cohen's *Pathways of the Pulp* and Ingle's *Endodontics* were **not** accessible while
    drafting, so they are not cited as read. The author checks the text against them before
    print.
  - Never copy figures from books.
- **Labels:** each label's leader line ends on a projected 3D landmark (anchor JSON from the
  render). Labels are never placed by eye.

## Pipeline

```bash
S=<scratch>
# 1) models → volumes / SDFs
bvenv/bin/python books/endo-atlas/scripts/prep_u26.py studio3d/models/dundee/u26_mb2.glb $S/atlas05 --step 0.05
python           books/endo-atlas/scripts/relabel_u26.py $S/atlas05   # MB root = buccal root with two canals
bvenv/bin/python books/endo-atlas/scripts/prep_gidptd.py studio3d/models/gidptd/molar_mand_canals.glb $S/l36 --step 0.05
# 2) figures (Cycles; PNG + anchor JSON)
bvenv/bin/python books/endo-atlas/scripts/render_p1.py $S/atlas05 $S/r/p1 --samples 128
bvenv/bin/python books/endo-atlas/scripts/render_p2.py $S/atlas05 $S/r/p2 --samples 96
bvenv/bin/python books/endo-atlas/scripts/render_p3.py $S/l36     $S/r/p3 --samples 96
# 3) pages → PDF
python books/endo-atlas/scripts/build_pages.py $S/r books/endo-atlas
NODE_PATH=$(npm root -g) node books/endo-atlas/scripts/build_pdf.mjs \
  books/endo-atlas/build/atlas_sample.html books/endo-atlas/build/Endodonti_Atlasi_ornek.pdf books/endo-atlas/build
```

`bvenv` is a Python venv with `bpy`, scipy, scikit-image and pillow.

## Lessons

- **u26 root naming:** "the closest pair of apices = MB" mislabelled this specimen, because the
  DB canal forks apically. Name the MB root by its canal count in cross-section
  (`relabel_u26.py`).
- **Cleared tooth:**
  - Remesh from the SDF; the source mesh has an internal crown seam.
  - Keep the absorption density low (≈0.05). High density turns the edges orange through
    total internal reflection.
- **Prepared canal:** show it as opaque blue dye. The original canal shows red only where the
  shape missed it. A translucent blue envelope reads as brown.
- **Instruments:** a 21 mm hand file is 16 mm of blade plus about 5 mm of shank. Frame the
  whole file, from handle to apex.

## v2 sample pages: ENDODONTİ KLİNİK ATLASI

The v2 redesign follows the owner's feedback that v1 was academically good but not commercial quality.
The v1 files are kept as the backup (`build/Endodonti_Atlasi_ornek.pdf`, `build_pages.py`, `render_p*.py`).

- **Title and authors:** ENDODONTİ KLİNİK ATLASI · Dt. Sidi Mohamed Taleb Bouhemadi · Dt. Muaz Alhomsi
- **PDF:** `build/Endodonti_Klinik_Atlasi_ornek_v2.pdf`, built from `build/atlas_v2.html`
- **Figures:** `figures/v2/`. Each figure is written at its native resolution, and the build prints its
  effective dpi at the printed size. All figures are at least 300 dpi; the lowest is 320.
- **Licensed real images:** in `sources/licensed/`. Licences and credits are in `sources/licensed/ATTRIBUTION.md`.

Rebuild:

```bash
S=<scratch dir>
python books/endo-atlas/scripts/render2_p1.py $S/atlas05 $S/v2/p1   # u26: ghost views, sections, DRR
python books/endo-atlas/scripts/render2_p2.py $S/atlas05 $S/v2/p2   # access steps with bur/explorer models
python books/endo-atlas/scripts/render2_p3.py $S/l36 $S/v2/p3       # shaping: ghost close-ups, WL DRR, sections
python books/endo-atlas/scripts/render2_tools.py $S/v2/tools          # instruments to scale
python3 books/endo-atlas/scripts/build_pages2.py $S/v2 books/endo-atlas
NODE_PATH=$(npm root -g) node books/endo-atlas/scripts/build_pdf.mjs \
  books/endo-atlas/build/atlas_v2.html books/endo-atlas/build/Endodonti_Klinik_Atlasi_ornek_v2.pdf
```

v2 lessons:

- **Ghost views.** A refractive "cleared" tooth goes black on a dark plate, and a light-box version
  hides the canals. Render two passes from the same camera, the tooth surface and the dyed canal space,
  and blend the tooth over the canal at about 30 % in the build. Use a third pass for instruments,
  because a file inside the canal mesh is otherwise invisible.
- **Simulated radiographs (`drr.py`).** These are a Beer–Lambert projection with a sensor look. Two
  unsharp masks, at 1.2 mm and 0.35 mm, make the canals readable. They are always labelled as simulations.
- **Real images.** PMC article pages may answer automated clients with reCAPTCHA, so do not try to get
  around it. The publisher's figure server (`static-content.springer.com`) serves the full-size figure of a
  CC BY article. Wikimedia's robot policy needs a contact in the User-Agent, so fetch only a few
  thumbnails, slowly.


## v3 sample pages: one micro-CT specimen, realistic tissues

The v3 redesign answers the owner's v2 feedback: keep the academic layout, the clinical photos, the sources and
the staged system, but remove the plastic, pale look of the 3D figures. v1 and v2 stay as backups.

- **PDF:** `build/Endodonti_Klinik_Atlasi_ornek_v3.pdf`, built from `build/atlas_v3.html`. Figures are in `figures/v3/`.
- **One specimen for all three pages:** "Left maxillary first permanent molar (FDI 26)", Melbourne Dental School,
  micro-CT (Bruker SkyScan), CC BY 4.0 (Sketchfab uid `f4bfb39e47bd45448a8a26a4a9a8bbb1`; the 82 MB GLB is not
  committed; download it from Sketchfab).
  - Its MB canal is a **single ribbon canal**, with no separate MB2 (two lumens for at most 0.2 mm).
  - The MB and DB orifices share one buccal groove.
  - It is scaled to the textbook mean length of 20.5 mm.
- **Tissues (`tissue3.py`):**
  - The outer surface, pulp and canals come from the micro-CT.
  - Enamel, the DEJ, the CEJ and cementum are modelled from mean thicknesses, and the pages say so.
  - Cut faces show translucent blue-grey enamel with Hunter–Schreger bands, ochre dentin with tubule streaks and
    predentin, and wet red pulp.
  - The vertex alpha carries the tissue code, which drives roughness, subsurface scattering, coat and bump.
- **Colour:** the Khronos PBR Neutral view transform replaces AgX, which washed the colours out. The studio world is
  dark with softbox bands.
- **Instruments (`mat_metal3`):** anisotropic brushed stainless steel, NiTi and tungsten carbide.
- **Stage change (pages 2–3):** in every 3D step, the tissue removed *in that step* is a cyan Fresnel "ghost". Its
  volume, computed from the specimen, is printed as a mm³ badge. Page 3 starts from page 2's access cavity
  (`u26_as_l36.py … access_sdf.npz`), and the file's coronal path is chosen so that it leaves through the access
  opening.
- **Real clinical images:**
  - Lin et al. 2021 (CC BY 4.0, patient consent stated): Figs 1a, 2a, 2g, 2i and 4.
  - Kept from v2: the micro-CT figures (Soltaninejad 2025; Sivas Yılmaz 2026) and the Commons photo.
  - Each licence was checked separately; see `sources/licensed/ATTRIBUTION.md`, which also lists the NC/ND sources
    that were rejected.

Rebuild:

```bash
S=<scratch dir>; B=books/endo-atlas/scripts
bvenv/bin/python $B/mel_merge.py f4bfb39e….glb $S/mel26.npz
python $B/mel_vox.py $S/mel26.npz $S/mel26vox.npz 1.25 0 && python $B/mel_pulp.py $S/mel26vox.npz $S/mel26sp.npz 5
python $B/prep_mel26.py $S/mel26sp.npz $S/atlas06 && python $B/relabel_mel26.py $S/atlas06
bvenv/bin/python $B/render3_p1.py $S/atlas06 $S/v3/p1 --samples 96
bvenv/bin/python $B/render3_p2.py $S/atlas06 $S/v3/p2 --samples 96           # also writes access_sdf.npz
python $B/u26_as_l36.py $S/atlas06 $S/l36u $S/v3/p2/access_sdf.npz            # page-3 canal model (opened tooth)
V3_ATLAS=$S/atlas06 bvenv/bin/python $B/render3_p3.py $S/l36u $S/v3/p3 --samples 96
bvenv/bin/python $B/render3_tools.py $S/v3/tools --samples 48
python3 $B/build_pages3.py $S/v3 books/endo-atlas
NODE_PATH=$(npm root -g) node $B/build_pdf.mjs books/endo-atlas/build/atlas_v3.html \
  books/endo-atlas/build/Endodonti_Klinik_Atlasi_ornek_v3.pdf
```

v3 lessons:

- **Pale or plastic look.** It came from three things: AgX's desaturation, a strong coat or specular veil on flat
  cut faces, and grey "cusp" tints. The fix was PBR Neutral, a low coat on cut faces, and a warmer enamel white.
- **Data checks.**
  - Name the canals *below* the furcation; above it, the canals merge.
  - Fix mesial by chirality and check it against the bucco-lingual root width.
  - Voxelise micro-CT surfaces without dilation, or thin canals close up.
- **SDF islands.** Stray 3D islands of a cutter SDF make pits in the surface. Keep only the main connected component
  of `S < 0`, and rebuild the 2D outline distance from the main piece.
- **Ribbon canals in cross-section.** A round file leaves about half of the ribbon wall untouched at the coronal
  level (`v3p3_s5.json` → `untouched_wall`). This is the teaching point of page 3.
