"""ENDODONTİ KLİNİK ATLASI · book · Chapter 1.9 plates: SIMULATED pulp-space narrowing (secondary/tertiary dentin,
pulp canal obliteration) on the micro-CT maxillary first molar (Melbourne Dental School, CC BY 4.0; prep_mel26.py).
The real pulp space is shrunk uniformly by an offset of its signed distance field (a simulation; real obliteration
is irregular and starts in the chamber, roof and floor first): the chamber is additionally flattened by moving its
roof down and its floor up (the pattern described for age-related narrowing), i.e. the chamber gets an extra
offset that fades out below the furcation.

  c19_pco<k>   ghost 3D (t/p passes, same camera as v3p1_canals) for stage k = 1, 2
  c19_drr<k>   simulated periapical radiograph (0°) of stage k

Reuses render3_p1.py (imported with --only none) so the camera, light and tissues are the approved v3 ones.
python render_ch1b.py <atlas06> <outDir> [--samples 160] [--scale 1] [--only a,b]
"""
import os
import sys

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
ONLY = args[args.index("--only") + 1] if "--only" in args else None
keep = [a for i, a in enumerate(args[2:]) if a != "--only" and (i == 0 or args[2:][i - 1] != "--only")]
sys.argv = [sys.argv[0], DIR, OUT, "--only", "none"] + keep
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render3_p1 as R  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

M = R.M
SP0, PULP0 = M.Sp.copy(), M.pulp.copy()
cz = M.chamber_c if hasattr(M, "chamber_c") else None
STAGES = {1: (0.02, 0.2), 2: (0.05, 0.4)}  # (uniform offset, extra chamber offset) in units of the smoothed pulp field (≈ 0.3–0.8 × mm)


def stage(k):
    off, flat = STAGES[k]
    Z = M.zs[None, None, :].astype(np.float32)
    zc = SP0 < 0
    ks = np.nonzero(zc.any((0, 1)))[0]
    top = M.zs[ks.max()]
    fur = float(R.json.load(open(os.path.join(DIR, "u26.json")))["furcation_z"]) if os.path.exists(os.path.join(DIR, "u26.json")) else -6.6
    # chamber (above the furcation + 1 mm) shrinks more than the canals: roof, floor and walls move inward by `flat`;
    # blended over 1.5 mm so the orifices taper smoothly into the narrowed canals
    w = 1.0 / (1.0 + np.exp(-(Z - (fur + 1.0)) / 0.4))
    sp = SP0 + off + flat * w
    M.Sp = sp.astype(np.float32)
    M.pulp = M.Sp < 0
    vol0, vol1 = PULP0.sum() * M.st ** 3, M.pulp.sum() * M.st ** 3
    print(f"stage {k}: pulp volume {vol0:.1f} → {vol1:.1f} mm³ ({100 * vol1 / vol0:.0f}%)", flush=True)
    R.json.dump({"pulp_mm3": [round(float(vol0), 1), round(float(vol1), 1)], "offset_mm": off, "roof_mm": flat},
                open(os.path.join(OUT, f"c19_stage{k}.json"), "w"))


def drr_(k):
    import drr
    en = (M.enamel_sdf() < 0) & M.tooth
    mu = drr.mu_volume(M.tooth | PULP0, en, M.pulp)
    L = drr.project(mu, M.st, 0)
    im = drr.sensor(L, 48, M.st, flip_vertical=True)
    Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, f"c19_drr{k}.png"), dpi=(300, 300))


for k in STAGES:
    for nm, fn in ((f"c19_pco{k}", lambda: R.canals3d(f"c19_pco{k}")), (f"c19_drr{k}", lambda: drr_(k))):
        if ONLY and nm not in ONLY.split(","):
            continue
        stage(k)
        print("job", nm, flush=True)
        fn()
