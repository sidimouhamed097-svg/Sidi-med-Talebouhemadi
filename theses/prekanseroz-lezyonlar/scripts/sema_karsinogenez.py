"""Özgün şematik eğitim çizimi: normal oral epitelden invaziv karsinoma (5 evre).
Gerçek histoloji değildir; displazinin epitel kalınlığı içindeki yayılımını öğretmek için çizilmiştir.
python sema_karsinogenez.py out.svg   (ya da import edip progression_svg() kullanın)
"""
import math
import random
import sys

STAGES = [
    ("Normal epitel", 0.0, False),
    ("Hafif displazi", 1 / 3, False),
    ("Orta displazi", 2 / 3, False),
    ("Ağır displazi / CIS", 1.0, False),
    ("İnvaziv karsinom", 1.0, True),
]
PW, PH, GAP = 172, 250, 14           # panel size (svg units)
TOP, KER = 22, 12                    # epithelium top, keratin thickness
BASE = 176                           # mean basement-membrane depth


def bm_y(x, s):
    """basement membrane: rete ridges as smooth bumps"""
    return BASE + 16 * max(0, math.sin((x / PW) * math.pi * 3 + s)) ** 2 - 4


def progression_svg(seed=7):
    R = random.Random(seed)
    W = len(STAGES) * PW + (len(STAGES) - 1) * GAP
    g = [f'<svg viewBox="0 0 {W} {PH + 54}" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans, sans-serif">',
         '<defs><radialGradient id="nuc" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#7b5aa6"/><stop offset="1" stop-color="#3a2466"/></radialGradient>'
         '<radialGradient id="nucA" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#5a3487"/><stop offset="1" stop-color="#1f0f3f"/></radialGradient></defs>']
    for k, (name, frac, inv) in enumerate(STAGES):
        ox = k * (PW + GAP)
        s = 0.6 * k
        clip = f"cp{k}"
        g.append(f'<clipPath id="{clip}"><rect x="{ox}" y="0" width="{PW}" height="{PH}" rx="6"/></clipPath><g clip-path="url(#{clip})">')
        # lamina propria (connective tissue)
        g.append(f'<rect x="{ox}" y="0" width="{PW}" height="{PH}" fill="#f6dde3"/>')
        for i in range(55):  # collagen fibres
            x0, y0 = ox + R.uniform(0, PW), R.uniform(BASE, PH)
            g.append(f'<path d="M{x0:.1f},{y0:.1f} q{R.uniform(8, 18):.1f},{R.uniform(-5, 5):.1f} {R.uniform(18, 34):.1f},{R.uniform(-3, 3):.1f}" '
                     f'stroke="#e3b2bf" stroke-width="1.3" fill="none"/>')
        for i in range(16):  # fibroblast nuclei
            x0, y0 = ox + R.uniform(4, PW - 4), R.uniform(BASE + 14, PH - 6)
            g.append(f'<ellipse cx="{x0:.1f}" cy="{y0:.1f}" rx="4.2" ry="1.4" transform="rotate({R.uniform(-20, 20):.0f} {x0:.1f} {y0:.1f})" fill="#8a5e9a"/>')
        if inv:  # inflammatory cells near invasion front
            for i in range(60):
                x0, y0 = ox + R.uniform(0, PW), R.uniform(BASE + 6, PH)
                g.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="1.6" fill="#4b2f7a" opacity=".75"/>')
        # epithelium outline
        pts = [(ox + x, bm_y(x, s)) for x in range(0, PW + 1, 4)]
        epi = f"M{ox},{TOP} L{ox + PW},{TOP} L{ox + PW},{pts[-1][1]:.1f} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in reversed(pts)) + " Z"
        g.append(f'<path d="{epi}" fill="#f2c9d3"/>')
        # keratin
        g.append(f'<rect x="{ox}" y="{TOP - KER}" width="{PW}" height="{KER}" fill="#e88aa0"/>')
        for i in range(10):
            yy = TOP - KER + 2 + i * 1.1
            g.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox + PW}" y2="{yy + R.uniform(-1, 1):.1f}" stroke="#d76d88" stroke-width=".5"/>')
        # cells
        rows = 15
        for r_ in range(rows):
            for c_ in range(26):
                x = ox + (c_ + (0.5 if r_ % 2 else 0)) * (PW / 25) + R.uniform(-1.4, 1.4)
                yb = bm_y(x - ox, s)
                d = (r_ + 0.5) / rows                          # 0 surface .. 1 basal
                y = TOP + d * (yb - TOP - 3) + R.uniform(-1, 1)
                if y > yb - 3 or x < ox - 4 or x > ox + PW + 4:
                    continue
                atyp = d >= 1 - frac - 1e-9 and frac > 0       # within dysplastic depth
                if not atyp:
                    flat = max(0.25, 1 - 0.85 * (1 - d) ** 1.5) if d < 0.95 else 1.0
                    cw, ch = 3.4 / flat ** 0.3, 3.2 * flat
                    nr = 1.15 if d > 0.88 else 0.95 * flat + 0.25
                    fill = "#f8dbe2"
                    nuc = "url(#nuc)"
                    ang = 0
                else:
                    cw, ch = R.uniform(2.8, 4.2), R.uniform(2.6, 4.0)
                    nr = R.uniform(1.4, 2.5) * (1.1 if frac == 1 else 1)
                    fill = "#eec0ce"
                    nuc = "url(#nucA)"
                    ang = R.uniform(-60, 60)
                g.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{cw:.2f}" ry="{ch:.2f}" fill="{fill}" stroke="#d9a3b3" stroke-width=".4" '
                         f'transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>')
                g.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{nr:.2f}" ry="{nr * (0.8 if atyp else 0.75):.2f}" fill="{nuc}" '
                         f'transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>')
                if atyp and R.random() < 0.025:  # mitotic figure (suprabasal)
                    g.append(f'<g stroke="#1f0f3f" stroke-width=".9"><line x1="{x - 2.4:.1f}" y1="{y:.1f}" x2="{x + 2.4:.1f}" y2="{y:.1f}"/>'
                             f'<line x1="{x:.1f}" y1="{y - 2.4:.1f}" x2="{x:.1f}" y2="{y + 2.4:.1f}"/></g>')
        # basement membrane
        bm = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        if not inv:
            g.append(f'<path d="{bm}" stroke="#7a2e48" stroke-width="1.6" fill="none"/>')
        else:  # broken membrane + invasive islands with a keratin pearl
            seg = [pts[i:i + 6] for i in range(0, len(pts), 9)]
            for sg in seg:
                g.append(f'<path d="' + " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(sg)) +
                         '" stroke="#7a2e48" stroke-width="1.6" fill="none"/>')
            for cx, cy, rr in ((ox + 50, 212, 16), (ox + 112, 224, 13), (ox + 150, 200, 9), (ox + 22, 236, 8)):
                g.append(f'<path d="M{cx - rr},{cy} q{rr * .3},{-rr * 1.2} {rr},{-rr} q{rr * 1.1},{rr * .1} {rr},{rr} q{-rr * .2},{rr * 1.1} {-rr},{rr} '
                         f'q{-rr * 1.1},{-rr * .2} {-rr},{-rr} z" fill="#eab3c3" stroke="#b77890" stroke-width=".6"/>')
                for i in range(int(rr * 1.4)):
                    a, q = R.uniform(0, 6.28), R.uniform(0.25, 0.85) * rr
                    x, y = cx + q * math.cos(a), cy + q * math.sin(a) * 0.9
                    g.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{R.uniform(1.4, 2.3):.1f}" ry="{R.uniform(1.1, 2):.1f}" fill="url(#nucA)"/>')
                if rr >= 13:  # keratin pearl
                    for j, rad in enumerate((5.5, 3.8, 2.2)):
                        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" fill="{("#e88aa0", "#f0a7b8", "#e47c95")[j]}"/>')
            for x0 in (ox + 46, ox + 108):  # tongues of invasion from rete
                y0 = bm_y(x0 - ox, s)
                g.append(f'<path d="M{x0 - 6},{y0 - 2} q-1,10 3,20 q5,6 7,0 q1,-10 2,-20 z" fill="#eab3c3" stroke="#b77890" stroke-width=".6"/>')
        # dysplasia depth bracket (left)
        if frac > 0:
            ya, yb2 = TOP + (1 - frac) * (BASE - TOP), BASE
            g.append(f'<line x1="{ox + 5}" y1="{ya:.1f}" x2="{ox + 5}" y2="{yb2:.1f}" stroke="#1b1f24" stroke-width="2.2"/>'
                     f'<line x1="{ox + 2}" y1="{ya:.1f}" x2="{ox + 9}" y2="{ya:.1f}" stroke="#1b1f24" stroke-width="2.2"/>')
        g.append("</g>")
        g.append(f'<rect x="{ox}" y="0" width="{PW}" height="{PH}" rx="6" fill="none" stroke="#9aa3ad" stroke-width="1"/>')
        g.append(f'<text x="{ox + PW / 2}" y="{PH + 22}" font-size="19" font-weight="700" text-anchor="middle" fill="#1b1f24">{name}</text>')
        sub = ["tabakalanma korunmuş", "alt 1/3’te atipi", "2/3’e uzanan atipi", "tam kat, BM sağlam", "BM aşılmış"][k]
        g.append(f'<text x="{ox + PW / 2}" y="{PH + 44}" font-size="15.5" text-anchor="middle" fill="#55606b">{sub}</text>')
        if k < len(STAGES) - 1:
            ax = ox + PW + 2
            g.append(f'<path d="M{ax},{PH / 2 - 6} l{GAP - 4},6 l{-(GAP - 4)},6 z" fill="#8c2f39"/>')
    # legend labels on first panel
    g.append('<g font-size="14" fill="#1b1f24">'
             f'<text x="{PW - 6}" y="{TOP - 3}" text-anchor="end" fill="#fff" font-weight="700">keratin</text>'
             f'<text x="{PW - 6}" y="{BASE + 34}" text-anchor="end">lamina propria</text></g>')
    g.append("</svg>")
    return "".join(g)


if __name__ == "__main__":
    open(sys.argv[1], "w").write(progression_svg())
