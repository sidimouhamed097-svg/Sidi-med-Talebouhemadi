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
