# Prekanseröz Lezyonlar: bitirme tezi (Muaz Alhomsi, BAİBÜ Diş Hekimliği Fakültesi)

Official title, used on the cover and in official documents: **Prekanseröz Lezyonlar**. In the text, OPMD terminology and the WHO 2020/2022 classification are explained.

## Phase 1: for advisor approval
| File | Content |
|---|---|
| `build/Tez_Onerisi_ve_Arastirma_Protokolu.docx` (+ `.pdf`) | Thesis proposal and research protocol: aims, research questions, design options A/B/C, PubMed search strategy with real hit counts (24.12.2026), eligibility, RoB/GRADE, ethics-dependent original studies, visual and licence policy, detailed TOC plan, timeline, working system, verified reference archive |
| `build/Prekanseroz_Lezyonlar_ornek_sayfalar.pdf` | Sample cover + 3 sample sections (terminology and WHO table; malignant transformation charts; diagnostic adjuncts table + biopsy/referral algorithm) + references |
| `kaynaklar/kaynaklar.json` | Verified reference archive (PubMed, 24.12.2026) |
| `kaynaklar/arama_bloklari.json` | PubMed search blocks |

Rebuild:
```bash
python3 scripts/ornek_sayfalar.py kaynaklar/kaynaklar.json build/ornek_sayfalar.html
NODE_PATH=$(npm root -g) node ../../books/endo-atlas/scripts/build_pdf.mjs build/ornek_sayfalar.html build/Prekanseroz_Lezyonlar_ornek_sayfalar.pdf
NODE_PATH=$(npm root -g) node scripts/tez_onerisi.js kaynaklar/kaynaklar.json kaynaklar/arama_bloklari.json build/Tez_Onerisi_ve_Arastirma_Protokolu.docx
```

## Image / licence log
| Figure | Source | Licence |
|---|---|---|
| Şekil 2.8, 2.9 (charts) | Original, drawn from numbers in the cited meta-analyses' abstracts | Original |
| Şekil 4.4 (algorithm) | Original schematic based on ADA 2026 good-practice statements | Original |
| Real clinical / histology photos | None reproduced yet. Candidate: Zhang 2024 BMC Oral Health (PMC11138006, CC BY 4.0) Fig 2–3. Not downloaded: PMC returned a reCAPTCHA | — |

## Open items
- The official BAİBÜ Bitirme Tezi Usul ve Esasları and the Tez Yazım Kılavuzu are needed (the site is not reachable from the build environment).
- Advisor name and department.
- Scopus and Web of Science searches: not run. They need institutional access.
