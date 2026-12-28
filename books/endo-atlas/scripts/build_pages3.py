"""ENDODONTİ KLİNİK ATLASI · v3 sample pages (A4) from the v3 renders (micro-CT specimen, v3 tissues).

python build_pages2.py <renders_dir> <book_dir>
  renders_dir: holds p1/, p2/, p3/, tools/ (PNG + anchor JSON from render3_p1/2/3.py and render3_tools.py)
  book_dir:    books/endo-atlas  (writes figures/v3/*.jpg and build/atlas_v3.html; then run build_pdf.mjs)

3D plates sit on a dark charcoal plate; ghost views (tooth surface over the dyed canal space) are blended here
from their two or three render passes. Labels are SVG over each figure, drawn from projected 3D anchors, so a
leader line always ends on the structure it names. Every figure is written at its native resolution and the
build prints the effective dpi at its printed size (must be ≥ 300).
"""
import json
import os
import sys

import numpy as np
from PIL import Image

R, BOOK = sys.argv[1], sys.argv[2]
FIG = os.path.join(BOOK, "figures", "v3")
os.makedirs(FIG, exist_ok=True)
os.makedirs(os.path.join(BOOK, "build"), exist_ok=True)
DPI = []  # (figure, printed width mm, px width, dpi)


def plate_bg(w, h):
    """radial charcoal plate (#262b32 centre → #101215 corners)"""
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2)
    t = np.clip(r, 0, 1)[..., None] ** 1.5  # reaches the edge colour on every side → seamless in its frame
    c0, c1 = np.array([38, 43, 50]) / 255, np.array([16, 18, 21]) / 255
    return c0 * (1 - t) + c1 * t


def load(f):
    return np.asarray(Image.open(f).convert("RGBA")).astype(np.float32) / 255


def composite(passes, op=0.3):
    """passes: [tooth] or [tooth, inner] or [tooth, inner, instruments] → RGB on the plate"""
    t = load(passes[0])
    h, w = t.shape[:2]
    out = plate_bg(w, h)
    ta = t[..., 3:4]
    out = out * (1 - ta) + t[..., :3] * ta
    if len(passes) > 1:
        p = load(passes[1])
        ins = p[..., 3:4] * ta
        out = out * (1 - ins) + (p[..., :3] * (1 - op) + t[..., :3] * op) * ins
        out = out * (1 - p[..., 3:4] * (1 - ta)) + p[..., :3] * p[..., 3:4] * (1 - ta)
    if len(passes) > 2:
        i = load(passes[2])
        ia = i[..., 3:4]
        g = np.where(ta > 0.5, i[..., :3] * (1 - op * 0.6) + t[..., :3] * op * 0.6, i[..., :3])
        out = out * (1 - ia) + g * ia
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def write(im, name, crop=None, print_w_mm=None):
    if crop:
        im = im.crop(tuple(int(v) for v in crop))
    im.save(os.path.join(FIG, name), quality=94, subsampling=0, dpi=(300, 300))
    if print_w_mm:
        DPI.append((name, print_w_mm, im.width, im.width / (print_w_mm / 25.4)))
    return im.size


def on_plate(png):
    return composite([png])


def on_white(png):
    im = Image.open(png).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def anchors(js):
    return json.load(open(js))["anchors"]


def place(labels, w, h, margin, gap, fs):
    """labels: [(text, (x, y), side)] → text positions on the left/right edge without overlaps"""
    out = []
    for sd in ("L", "R"):
        want = []
        for text, (x, y), _ in [lb for lb in labels if lb[2] == sd]:
            tw = len(text) * fs * 0.56 + fs
            covers = x < margin + tw if sd == "L" else x > w - margin - tw
            want.append((y + (2.2 * gap if y < h / 2 else -2.2 * gap) if covers else y, text, x, y))
        last = -1e9
        for wy, text, x, y in sorted(want):
            ty = min(max(wy, last + gap, fs * 1.2), h - fs * 0.5)
            last = ty
            out.append((text, x, y, margin if sd == "L" else w - margin, ty, sd))
    return out


def svg(w, h, labels, fs, extra="", dark=True):
    gap = fs * 1.4
    items = []
    for text, x, y, tx, ty, sd in place(labels, w, h, fs * 0.5, gap, fs):
        anchor = "start" if sd == "L" else "end"
        lx = tx + (len(text) * fs * 0.54 + fs * 0.4) * (1 if sd == "L" else -1)
        items.append(
            f'<line x1="{lx:.1f}" y1="{ty - fs * 0.32:.1f}" x2="{x:.1f}" y2="{y:.1f}" class="ld"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{fs * 0.17:.1f}" class="dot"/>'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="lb" font-size="{fs:.1f}">{text}</text>')
    return f'<svg class="{"dk" if dark else "lt"}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet">{extra}{"".join(items)}</svg>'


def fig(name, size, labels, print_w_mm, fs_pt=7.2, extra="", cls="", tag="", dark=True, style=""):
    """fs_pt: label size as printed"""
    w, h = size
    fs = fs_pt * 0.3528 / print_w_mm * w  # pt → mm → image px
    return (f'<figure class="f {cls}" style="{style}"><div class="im" style="aspect-ratio:{w}/{h}">'
            f'<img src="../figures/v3/{name}"/>{svg(w, h, labels, fs, extra, dark)}</div>{tag}</figure>')


def side(x, w):
    return "L" if x < w / 2 else "R"


def scalebar(w, h, px_per_mm, mm=2, dark=True, pos=(0.06, 0.94), print_w_mm=60.0):
    x, y = w * pos[0], h * pos[1]
    L = px_per_mm * mm
    c = "#e8ecf0" if dark else "#16324f"
    fs = 6.5 * 0.3528 / print_w_mm * w
    return (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + L:.0f}" y2="{y:.0f}" stroke="{c}" stroke-width="{max(3, L * 0.03):.0f}"/>'
            f'<text x="{x + L / 2:.0f}" y="{y - L * 0.08:.0f}" fill="{c}" font-size="{fs:.0f}" text-anchor="middle" class="sbt">{mm} mm</text>')


HEAD = "ENDODONTİ KLİNİK ATLASI"
AUTH = "Dt. Sidi Mohamed Taleb Bouhemadi · Dt. Muaz Alhomsi"
pages = []


def page(no, chap, kick, title, body, refs, meta):
    return f"""
<section class="page">
 <div class="run"><span>{HEAD}</span><span>{kick}</span></div>
 <header><div class="ch">{chap}</div><h1>{title}</h1></header>
 {body}
 <footer><div class="refs"><b>Kaynaklar</b> {refs}</div><div class="meta">{meta}</div>
 <div class="foot"><span>{AUTH}</span><span class="pn">{no}</span></div></footer>
</section>"""


LIC = os.path.join(BOOK, "sources", "licensed")
LIN = "Lin Y ve ark. BMC Oral Health 2021;21:423, CC BY 4.0"


def lin(fig_no, box):
    return Image.open(f"{LIC}/lin2021_PMC8404290_fig{fig_no}.jpg").convert("RGB").crop(box)


def fmt(v, nd=1):
    return f"{v:.{nd}f}".replace(".", ",")


def square_crop(png):
    """crop a step render to a square around its non-transparent content; returns (RGB on plate, (x0, y0))"""
    a = np.asarray(Image.open(png).convert("RGBA"))[..., 3]
    h, w = a.shape
    ys = np.nonzero(a.max(1) > 8)[0]
    cy = (ys.min() + ys.max()) / 2 if len(ys) else h / 2
    s = min(w, h)
    y0 = int(np.clip(cy - s / 2, 0, h - s))
    return on_plate(png).crop((0, y0, s, y0 + s)), (0, y0)


# ------------------------------------------------------------------ page 1
p1 = os.path.join(R, "p1")
J = json.load(open(f"{p1}/v3p1_hero.json"))
A = J["anchors"]["a"] if "a" in J["anchors"] else J["anchors"]
W1 = 104
sh = write(on_plate(f"{p1}/v3p1_hero.png"), "p1_hero.jpg", print_w_mm=W1)
lb = [("Mine", A["enamel"], "L"), ("Tüberkül", A["cusp"], "R"), ("Dentin", A["dentin"], "L"), ("Pulpa odası", A["pulp"], "R"),
      ("Mine–sement sınırı", A["cej"], "L"), ("Sement", A["cem"], "L"), ("MB kanalı", A["mb"], "L"), ("P kanalı", A["p"], "R")]
f_hero = fig("p1_hero.jpg", sh, lb, W1, 8, tag='<figcaption><b>A</b> Bukkal–palatinal kesit · dokular ve pulpa (mikro-BT örneği)</figcaption>')

A = anchors(f"{p1}/v3p1_canals.json")
W2 = 80
sm = write(composite([f"{p1}/v3p1_canals_t.png", f"{p1}/v3p1_canals_p.png"], 0.25), "p1_canals.jpg", print_w_mm=W2)
lb = [("MB", A["mid"]["MB_a"], side(A["mid"]["MB_a"][0], sm[0])), ("DB", A["apex"]["DB"], side(A["apex"]["DB"][0], sm[0])),
      ("P", A["mid"]["P"], side(A["mid"]["P"][0], sm[0])), ("Pulpa odası", A["chamber"], "L"),
      ("Ortak bukkal giriş", A["ori"]["MB_a"], "L")]
f_can = fig("p1_canals.jpg", sm, lb, W2, 8, tag='<figcaption><b>B</b> Mezyalden · kanal sistemi (diş yarı saydam)</figcaption>')

secs = []
WS = 52
CN = {"MB_a": "MB", "DB": "DB", "P": "P"}
mbd = {}
for nm, t in (("v3p1_sec1", "Kök gövdesi"), ("v3p1_sec2", "Orta üçlü"), ("v3p1_sec3", "Apikal üçlü")):
    Js = json.load(open(f"{p1}/{nm}.json"))
    A = Js["anchors"]
    sz = write(on_plate(f"{p1}/{nm}.png"), nm + ".jpg", print_w_mm=WS)
    lbs = [(CN[k], p, side(p[0], sz[0])) for k, p in A["canals"].items() if k in CN]
    m, b = A["mesial"], A["buccal"]
    fs = 7.5 * 0.3528 / WS * sz[0]
    extra = (f'<text x="{m[0]:.0f}" y="{m[1]:.0f}" class="ori" font-size="{fs:.0f}" text-anchor="middle">M</text>'
             f'<text x="{b[0]:.0f}" y="{b[1]:.0f}" class="ori" font-size="{fs:.0f}" text-anchor="middle">B</text>')
    d = Js.get("mb_dims_mm")
    if d:
        mbd[nm] = d
    z = Js["z"]
    secs.append(fig(nm + ".jpg", sz, lbs, WS, 7.5, extra=extra,
                    tag=f"<figcaption><b>{t}</b> · MSB'den {fmt(abs(z) - 0.9)} mm apikal" + (f"<br/>MB kanalı {fmt(d[0], 2)} × {fmt(d[1], 2)} mm" if d else "") + "</figcaption>"))

drrs = []
for deg, cap in ((0, "Ortoradyal"), (20, "20° mezyal açı")):
    im = Image.open(f"{p1}/v3p1_drr{deg}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    wmm = 33
    sz = write(bg.convert("RGB"), f"p1_drr{deg}.jpg", print_w_mm=wmm)
    drrs.append(fig(f"p1_drr{deg}.jpg", sz, [], wmm, extra=scalebar(sz[0], sz[1], 48, 2, pos=(0.1, 0.06), print_w_mm=wmm),
                    tag=f"<figcaption>{cap}</figcaption>"))

cb = lin(4, (0, 0, 1593, 652))
WCB = 104
sz = write(cb, "p1_cbct.jpg", print_w_mm=WCB)
f_cb = fig("p1_cbct.jpg", sz, [], WCB, tag=f'<figcaption>Gerçek hasta · KIBT eksenel kesitler, koronalden apikale (a–c); oklar kanal girişlerini gösterir. {LIN}, Şekil 4 (değiştirildi: kırpıldı)</figcaption>')

body1 = f"""
 <div class="p1">
  <div class="r1">{f_hero}{f_can}</div>
  <div class="grp g3"><div class="gh"><b>C</b> Kök kesitleri · okluzalden <span>aynı mikro-BT örneğinden · M mezyal · B bukkal · kırmızı: pulpa</span></div><div class="row">{"".join(secs)}</div></div>
  <div class="r3b">
   <div class="grp"><div class="gh"><b>D</b> Klinik karşılığı <span>6 kanallı maksiller molar olgusu (nadir varyasyon)</span></div>{f_cb}</div>
   <div class="grp g2"><div class="gh"><b>E</b> Radyografik izdüşüm <span>örnekten hesaplanmış</span></div><div class="row">{"".join(drrs)}</div></div>
  </div>
  <div class="facts f3">
   <div class="stat"><div class="num">%57</div><div>MB kökünde ikinci kanal<br/>(<b>MB2</b>) sıklığı<br/><span class="src">Cleghorn ve ark. 2006, ağırlıklı ortalama</span></div></div>
   <ul class="keys">
    <li>Bu örnek: <b>3 kök · 3 kanal</b></li>
    <li>MB kanalı <b>tek şerit (ribbon)</b>: bukkopalatinal genişlik meziodistalin 2–4 katı; ayrı MB2 yok</li>
    <li>MB ve DB girişleri ortak bir bukkal oluktan başlar</li>
   </ul>
   <div class="tip"><div class="tt">Klinik ipucu</div>Şerit kanalın palatinal ucu, ortoradyal filmde görülmez. Tüp mezyale açılandığında palatinal yapı <b>mezyale</b> kayar (SLOB kuralı).</div>
  </div>
 </div>"""
pages.append(page(1, "1", "BÖLÜM 1 · KÖK KANAL ANATOMİSİ", "Maksiller birinci molar: dokular ve kanal sistemi", body1,
                  "Vertucci FJ. Oral Surg Oral Med Oral Pathol 1984;58:589–599 · Cleghorn BM, Christie WH, Dong CCS. J Endod 2006;32:813–821 · Richards AG. J Tenn State Dent Assoc 1953;33:263–268 (bukkal obje kuralı) · AAE Glossary of Endodontic Terms, 10. baskı, 2020.",
                  "3B örnek: “Left maxillary first permanent molar (FDI 26)”, Melbourne Dental School, mikro-BT (Bruker SkyScan), CC BY 4.0; A–C Blender Cycles ile render, E aynı hacimden hesaplanmış simülasyon radyografi. Dış yüzey, pulpa ve kanallar mikro-BT'dendir; ölçüler ortalama diş boyuna (20,5 mm) ölçeklenmiştir; mine ve sement katmanları ortalama kalınlıklara göre modellenmiştir. D gerçek hasta görüntüsüdür; A–C ve E hasta görüntüsü değildir."))

# ------------------------------------------------------------------ page 2
p2 = os.path.join(R, "p2")
T = os.path.join(R, "tools")
steps2 = [
    ("v3p2_s1", "Planlama", "Sınır: oda tavanının okluzal izdüşümü"),
    ("v3p2_s2", "Penetrasyon", "ISO 014 rond frez, uzun aksa paralel"),
    ("v3p2_s3", "Tavanın kaldırılması", "Güvenli uçlu frez; boynuzlar dahil"),
    ("v3p2_s4", "Koronal pulpanın alınması", "Koyu taban korunur; girişler açığa çıkar"),
    ("v3p2_s5", "Giriş arama", "DG-16 sond, MB–P oluğu boyunca"),
    ("v3p2_s6", "Düz hat erişim", "MB–P kesiti: duvarlar diverjan"),
]
cells = []
WC = 54.0
for i, (nm, t, cap) in enumerate(steps2, 1):
    Js = json.load(open(f"{p2}/{nm}.json"))
    A = Js["anchors"]
    im, (x0, y0) = square_crop(f"{p2}/{nm}.png")
    sz = write(im, nm + ".jpg", print_w_mm=WC)
    w, h = sz
    sh_ = lambda p: (p[0] - x0, p[1] - y0)  # noqa: E731
    lbs, extra = [], ""
    if nm == "v3p2_s1":
        pts = [sh_(A[k]) for k in sorted(A) if k.startswith("o0")]
        extra = '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '" class="outline"/>'
        lbs = [("Giriş sınırı", pts[len(pts) // 3], side(pts[len(pts) // 3][0], w))]
    if nm in ("v3p2_s4", "v3p2_s5"):
        hid = Js.get("hidden", [])
        keys = ("P", "MB", "DB") if nm == "v3p2_s4" else ("MB",)
        lbs = [(k + " girişi" if nm == "v3p2_s5" else k, sh_(A["ori_" + k]), side(sh_(A["ori_" + k])[0], w)) for k in keys if "ori_" + k not in hid]
    if nm == "v3p2_s6":
        lbs = [("Pulpa tabanı", sh_(A["floor"]), "L"), ("MB girişi", sh_(A["ori_MB"]), "L"), ("P girişi", sh_(A["ori_P"]), "R")]
        a, b = sh_(A["ori_MB"]), sh_(A["up_MB"])
        extra = f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" class="axis"/>'
    rm = Js.get("removed_mm3")
    badge = ""
    if rm is not None and nm != "v3p2_s5":
        badge = f'<span class="rm">{"plan " if nm == "v3p2_s1" else "−"}{fmt(rm)} mm³{" + pulpa" if nm == "v3p2_s4" else ""}</span>'
    cells.append(f'<div class="step"><div class="sh"><span class="sn">{i}</span>{t}{badge}</div>'
                 f'{fig(nm + ".jpg", sz, lbs, WC, 7.5, extra=extra, style="width:54mm;margin:0 auto")}<p>{cap}</p></div>')

At = anchors(f"{T}/v3_tools_access.json")
jt = json.load(open(f"{T}/v3_tools_access.json"))
WT = 84
st_ = write(on_plate(f"{T}/v3_tools_access.png"), "tools_access.jpg", print_w_mm=WT)
lbt = [("ISO 014 rond frez · Ø 1,4 mm", At["rb_head"], "L"), ("Güvenli uçlu konik frez", At["sb_tip"], "L"),
       ("DG-16 tipi sond", At["ex_tip"], "L")]
f_tools = fig("tools_access.jpg", st_, lbt, WT, 7, extra=scalebar(st_[0], st_[1], jt["px_per_mm"], 5, pos=(0.82, 0.9), print_w_mm=WT))

HPH = 42  # printed height of the clinical photos (≥ 300 dpi at the source resolution)


def photo(im, name, cap):
    wmm = HPH * im.width / im.height
    sz = write(im, name, print_w_mm=wmm)
    return fig(name, sz, [], wmm, style=f"width:{wmm:.1f}mm", tag=f"<figcaption>{cap}</figcaption>")


ph1 = photo(lin(1, (0, 0, 830, 560)), "p2_preop.jpg", "Başlangıç: #16 ve #17, ağız içi görünüm")
ph2 = photo(lin(2, (0, 1168, 515, 1682)), "p2_access.jpg", "Giriş kavitesi: 6 giriş (MB1, MB2, DB1, DB2, P1, P2)")
cm = Image.open(f"{LIC}/clinical_access_upper_molar_commons.jpg").convert("RGB").crop((180, 40, 900, 600))
ph3 = photo(cm, "p2_clinical.jpg", "Rubber dam altında, ayna görüntüsü")

body2 = f"""
 <div class="legend"><i class="sw cy"></i>Bu aşamada kaldırılan doku (mavi-yeşil hayalet) <i class="sw rd"></i>Kaldırılan koronal pulpa <span>Hacimler mikro-BT örneğinden hesaplanmıştır</span></div>
 <div class="steps s6">{"".join(cells)}</div>
 <div class="rules"><b>Krasner &amp; Rankow (2004):</b> taban MSB hizasında ve merkezde · taban duvarlardan koyu · girişler taban–duvar köşelerinde <span>Tabanı oymayın</span></div>
 <div class="photos"><div class="gh"><b>Klinik görünüm</b> <span>gerçek hasta fotoğrafları</span></div><div class="prow">{ph1}{ph2}{ph3}</div>
  <div class="cred">Sol ve orta: {LIN}, Şekil 1a ve 2g (değiştirildi: kırpıldı). Sağ: GiulioArnaboldi / Wikimedia Commons, CC BY-SA 4.0 (kırpıldı).</div></div>
 <div class="band b3"><div class="tl"><div class="gh"><b>Aletler</b> <span>katalog ölçülerinde modellenmiştir</span></div>{f_tools}</div>
  <div class="note"><b>Bu örnekte</b> MB kanalı tek şerittir; sond MB girişinden palatinale, MB–P oluğu boyunca gezdirilir. Ayrı bir MB2 girişi bulunmadı. Klinik olgularda MB2 sıklığı %57'dir (Cleghorn 2006).</div></div>"""
pages.append(page(2, "5", "BÖLÜM 5 · GİRİŞ KAVİTESİ", "Maksiller birinci molar: giriş kavitesi", body2,
                  "Krasner P, Rankow HJ. J Endod 2004;30:5–16 · Patel S, Rhodes J. Br Dent J 2007;203:133–140 · AAE. Endodontics: Colleagues for Excellence — Access Opening and Canal Location, 2010 · Cleghorn BM ve ark. J Endod 2006;32:813–821.",
                  "1–6 ve aletler: Blender Cycles 3B render; kavite aşamaları mikro-BT örneğinden (Melbourne Dental School, CC BY 4.0) hesaplanmıştır, hasta görüntüsü değildir. Frez ve sond katalog ölçülerine göre modellenmiştir. Klinik görünüm: gerçek hasta fotoğrafları (kaynaklar fotoğrafların altında)."))

# ------------------------------------------------------------------ page 3
p3 = os.path.join(R, "p3")
VOL3 = json.load(open(f"{p3}/v3p3_removed.json"))


def ghost3(nm):
    ps = [f"{p3}/{nm}_t.png", f"{p3}/{nm}_p.png"]
    if os.path.exists(f"{p3}/{nm}_i.png"):
        ps.append(f"{p3}/{nm}_i.png")
    return composite(ps, 0.28)


WP = 44.5
cells = []


def cell(i, t, cap, body, bad=False, cls="", badge=""):
    sn = f'<span class="sn{" bad" if bad else ""}">{i}</span>' if i else '<span class="sn real">K</span>'
    return f'<div class="step {cls}"><div class="sh">{sn}{t}{badge}</div>{body}<p>{cap}</p></div>'


def rmb(k):
    return f'<span class="rm">−{fmt(VOL3[k], 2)} mm³</span>'


A = anchors(f"{p3}/v3p3_s1.json")
sz = write(ghost3("v3p3_s1"), "p3_s1.jpg", print_w_mm=WP)
cells.append(cell(1, "Koronal genişletme", "Orifis şekillendirici 25/.08, koronal ⅔",
                  fig("p3_s1.jpg", sz, [("Giriş", A["orifice"], "L")], WP, 7), badge=rmb("s1")))

A = anchors(f"{p3}/v3p3_s2.json")
im = Image.open(f"{p3}/v3p3_s2.png").convert("RGBA")
bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
bg.alpha_composite(im)
sz = write(bg.convert("RGB"), "p3_s2.jpg", print_w_mm=WP)
cells.append(cell(2, "Çalışma boyu", "#10 K-eğe; ÇB foramenden 0,75 mm kısa",
                  fig("p3_s2.jpg", sz, [("ÇB", A["WL"], "L"), ("Foramen", A["foramen"], "R")], WP, 7,
                      extra=scalebar(sz[0], sz[1], 48, 2, pos=(0.62, 0.94), print_w_mm=WP))))

r1 = lin(2, (0, 0, 525, 510))
WR = 43.5  # real radiographs: printed at ≥ 300 dpi of the source
sz = write(r1, "p3_real_wl.jpg", print_w_mm=WR)
cells.append(cell(None, "Klinik: ÇB filmi", "#16 MB kanallarında eğeler ÇB'de",
                  fig("p3_real_wl.jpg", sz, [], WR, style=f"width:{WR}mm;margin:0 auto"), cls="real"))

A = anchors(f"{p3}/v3p3_s3.json")
sz = write(ghost3("v3p3_s3"), "p3_s3.jpg", print_w_mm=WP)
cells.append(cell(3, "Kayma yolu", "#15 K-eğe ÇB'ye; apikal üçlü",
                  fig("p3_s3.jpg", sz, [("ÇB", A["WL"], "L"), ("Foramen", A["foramen"], "R")], WP, 7), badge=rmb("s3")))

A = anchors(f"{p3}/v3p3_s4.json")
sz = write(ghost3("v3p3_s4"), "p3_s4.jpg", print_w_mm=WP)
cells.append(cell(4, "NiTi şekillendirme", "25/.06 döner eğe ÇB'ye; bol irrigasyon", fig("p3_s4.jpg", sz, [], WP, 7), badge=rmb("s4")))

J5 = json.load(open(f"{p3}/v3p3_s5.json"))
sz = write(on_plate(f"{p3}/v3p3_s5.png"), "p3_s5.jpg", print_w_mm=WP)
n, g = J5["tile_px"], J5["gap_px"]
fs = 6.8 * 0.3528 / WP * sz[0]
st5 = {s["mm_from_WL"]: s for s in J5["stats"]}
extra = "".join(f'<text x="{(k % 2) * (n + g) + n / 2:.0f}" y="{(k // 2) * (n + g) + fs * 1.3:.0f}" class="lvl" font-size="{fs:.0f}" text-anchor="middle">ÇB+{fmt(d)} · %{round(100 * st5[d]["untouched_wall"])}</text>'
                for k, d in enumerate(J5["levels_mm_from_WL"]))
lx, ly = n + g + n * 0.08, n + g + n * 0.25
extra += (f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="{fs * 0.4:.0f}" fill="#a80e14"/><text x="{lx + fs:.0f}" y="{ly + fs * 0.35:.0f}" class="lvl" font-size="{fs:.0f}">orijinal kanal</text>'
          f'<circle cx="{lx:.0f}" cy="{ly + fs * 1.8:.0f}" r="{fs * 0.4:.0f}" fill="none" stroke="#3d86ff" stroke-width="{fs * 0.2:.0f}"/><text x="{lx + fs:.0f}" y="{ly + fs * 2.15:.0f}" class="lvl" font-size="{fs:.0f}">prepare sınırı</text>'
          )
extra += scalebar(sz[0], sz[1], J5["px_per_mm"], 1, pos=(0.58, 0.92), print_w_mm=WP)
w75 = round(100 * st5[7.5]["untouched_wall"])
cells.append(cell(5, "Son şekil", f"%: eğenin değmediği kanal duvarı; şerit kesitte %{w75}",
                  fig("p3_s5.jpg", sz, [], WP, 7, extra=extra), cls="mid"))

A = anchors(f"{p3}/v3p3_s6.json")
sz = write(ghost3("v3p3_s6"), "p3_s6.jpg", print_w_mm=WP)
cells.append(cell(6, "Hata: transportasyon", "Düz eğe eğriliği düzeltir: dış duvarda zip",
                  fig("p3_s6.jpg", sz, [("Orijinal foramen", A["foramen"], "R")], WP, 7), bad=True))

r2 = lin(2, (1068, 1168, 1592, 1682))
sz = write(r2, "p3_real_post.jpg", print_w_mm=WR)
cells.append(cell(None, "Klinik: dolgu sonrası", "#16, altı kanal dolduruldu",
                  fig("p3_real_post.jpg", sz, [], WR, style=f"width:{WR}mm;margin:0 auto"), cls="real"))

mc = Image.open(f"{LIC}/microct_shaping_PMC13320086_fig1.png").convert("RGB").crop((20, 1726, 580, 2490))
WM = 31
szm = write(mc, "p3_microct.jpg", print_w_mm=WM)
fsm = 6.8 * 0.3528 / WM * szm[0]
extraM = "".join(f'<text x="{szm[0] - fsm * 0.3:.0f}" y="{y:.0f}" class="lvd" font-size="{fsm:.0f}" text-anchor="end">{t}</text>'
                 for y, t in ((60, "F"), (360, "5"), (524, "3"), (692, "1 mm")))
f_mc = fig("p3_microct.jpg", szm, [], WM, extra=extraM, dark=False, style="width:31mm",
           tag='<figcaption><i class="dot g"></i>önce <i class="dot r"></i>sonra<br/>F furkasyon · apeksten mm<br/>Sivas Yılmaz ve ark. 2026<br/>CC BY 4.0</figcaption>')

Ah = anchors(f"{T}/v3_tools_shape.json")
jt = json.load(open(f"{T}/v3_tools_shape.json"))
WT3 = 112
st_ = write(on_plate(f"{T}/v3_tools_shape.png"), "tools_shape.jpg", print_w_mm=WT3)
lbt = [("K-eğe #10 · uç Ø 0,10 mm · .02", Ah["k10_tip"], "L"), ("K-eğe #15 · uç Ø 0,15 mm · .02", Ah["k15_tip"], "L"),
       ("NiTi döner eğe 25/.06", Ah["n_tip"], "L")]
f_tools = fig("tools_shape.jpg", st_, lbt, WT3, 7, extra=scalebar(st_[0], st_[1], jt["px_per_mm"], 5, pos=(0.84, 0.93), print_w_mm=WT3))

body3 = f"""
 <div class="legend"><i class="sw rd"></i>Orijinal kanal (mikro-BT) <i class="sw cy"></i>Bu aşamada kaldırılan dentin <i class="sw bl"></i>Hatalı prepare <span>K = gerçek klinik görüntü</span></div>
 <div class="steps s8">{"".join(cells)}</div>
 <div class="band b4">
  <div class="tl"><div class="gh"><b>Aletler</b> <span>ISO 3630-1: uç Ø (mm) = numara/100 · tutamak rengi = numara</span></div>{f_tools}</div>
  <div class="tl"><div class="gh"><b>Gerçek mikro-BT</b> <span>MB kökü</span></div>{f_mc}</div>
  <div class="note"><b>Neden önemli?</b> Şerit (ribbon) MB kanalında yuvarlak kesitli döner eğe bukkal ve palatinal uzantılara değmez (5). Mikro-BT çalışmasında geniş kanallarda prepare edilmemiş yüzey oranı anlamlı olarak daha yüksekti (Peters ve ark. 2003); bu alanların temizliği irrigasyona kalır.</div>
 </div>"""
pages.append(page(3, "8", "BÖLÜM 8 · KANAL ŞEKİLLENDİRME", "Maksiller molar mezyobukkal kanal: şekillendirme", body3,
                  "Schilder H. Dent Clin North Am 1974;18:269–296 · Weine FS, Kelly RF, Lio PJ. J Endod 1975;1:255–262 · Ricucci D, Langeland K. Int Endod J 1998;31:394–409 · Peters OA, Peters CI, Schönenberger K, Barbakow F. Int Endod J 2003;36:86–92 · ISO 3630-1:2019.",
                  f"1–6: aynı mikro-BT örneğinin MB kanalı (Melbourne Dental School, CC BY 4.0), sayfa 2'deki giriş kavitesinden devam; kaldırılan dentin hacimleri modelden hesaplanmıştır. 2: simülasyon radyografi; 5: sanal kesit. 1–6 hasta görüntüsü değildir. K: {LIN}, Şekil 2a ve 2i (değiştirildi: kırpıldı). Gerçek mikro-BT: Sivas Yılmaz ve ark. Odontology 2026;114:1769, Şekil 1B'den kırpıldı, CC BY 4.0."))

FONTS = "../../../public/fonts"


def ff(fam, file, wt):
    lat = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
    ext = "U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
    return (f"@font-face{{font-family:{fam};font-weight:{wt};src:url({FONTS}/{file}-latin-{wt}-normal.woff2);unicode-range:{lat}}}"
            f"@font-face{{font-family:{fam};font-weight:{wt};src:url({FONTS}/{file}-latin-ext-{wt}-normal.woff2);unicode-range:{ext}}}")


CSS = "".join(ff("Inter", "inter", w) for w in (300, 500, 700)) + ff("Play", "playfair-display", 700) + """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter;font-weight:300;color:#1b2430;font-size:8.2pt;line-height:1.3}
.page{width:210mm;height:297mm;padding:7mm 10mm 7mm;position:relative;display:flex;flex-direction:column;page-break-after:always;overflow:hidden}
.run{display:flex;justify-content:space-between;font-weight:700;font-size:6.6pt;letter-spacing:.16em;color:#8a6a2f;border-bottom:.25mm solid #d9cdb4;padding-bottom:1.3mm}
header{display:flex;align-items:baseline;gap:3.5mm;margin:2.2mm 0 2.6mm}
.ch{font-family:Play;font-size:24pt;color:#a8312a;line-height:1}
h1{font-family:Play;font-size:15.5pt;color:#14283d;line-height:1.1}
.f{position:relative;margin:0}
.im{position:relative;width:100%}
.im img,.im svg{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.im{background:#101215;border-radius:1.6mm;overflow:hidden}
.dk .lb{font-family:Inter;font-weight:500;fill:#fff;paint-order:stroke;stroke:rgba(10,12,15,.85);stroke-width:4px}
.dk .ld{stroke:#f1f3f5;stroke-width:1.5;opacity:.9}
.dk .dot{fill:#fff;stroke:#111;stroke-width:1.2}
.lt .lb{font-family:Inter;font-weight:500;fill:#14283d;paint-order:stroke;stroke:#fff;stroke-width:4px}
.lt .ld{stroke:#14283d;stroke-width:1.5}
.lt .dot{fill:#14283d;stroke:#fff;stroke-width:1.2}
.sbt{font-family:Inter;font-weight:500}
.ori{font-family:Inter;font-weight:700;fill:#f2b84b}
.lvl{font-family:Inter;font-weight:700;fill:#f2f4f6}
.outline{fill:none;stroke:#f2b84b;stroke-width:5;stroke-dasharray:16 10}
.axis{stroke:#f2b84b;stroke-width:5;stroke-dasharray:14 8}
figcaption{font-size:7.2pt;color:#46515e;margin-top:1mm}
figcaption b,.gh b{color:#a8312a;font-weight:700}
.gh{font-size:7.2pt;color:#46515e;margin-bottom:1mm} .gh span{color:#8b96a3;margin-left:2mm}

.p1{flex:1;display:flex;flex-direction:column;gap:2.6mm;min-height:0}
.r1{display:grid;grid-template-columns:104fr 80fr;gap:5mm;flex:1;min-height:0}
.r1 .f{display:flex;flex-direction:column;min-height:0}
.r1 .im{flex:1;min-height:0;aspect-ratio:auto!important}
.r2{display:grid;grid-template-columns:1fr 58mm;gap:5mm;align-items:start}
.r3{display:grid;grid-template-columns:70mm 1fr;gap:5mm;align-items:center}
.r3 .facts{grid-template-columns:1fr;gap:2.4mm}
.lc{display:flex;flex-direction:column;gap:2.4mm}
.ge .f{width:100%}
.rules{font-size:7.4pt;margin-top:2.6mm;background:#f2f4f7;border-radius:1.2mm;padding:1.6mm 2.4mm}
.rules b{color:#14283d} .rules span{color:#a8312a;font-weight:500;margin-left:2mm}
.band.b2{grid-template-columns:56mm 1fr}
.lvd{font-family:Inter;font-weight:700;fill:#14283d}
figcaption .dot{display:inline-block;width:2.4mm;height:2.4mm;border-radius:50%;vertical-align:-.3mm;margin:0 .8mm 0 0}
.dot.g{background:#2fc23a} .dot.r{background:#e0231d}
.row{display:flex;gap:2.2mm;align-items:flex-end}
.row .f{flex:1}
.g2 .row .f:first-child{flex:30} .g2 .row .f:last-child{flex:37}
.g3 figcaption,.g2 figcaption{text-align:center}
.facts{display:grid;grid-template-columns:50mm 1fr 72mm;gap:4mm;align-items:center}
.stat{display:flex;gap:2.5mm;align-items:center;font-size:7.4pt}
.num{font-family:Play;font-size:23pt;color:#a8312a;font-weight:700;line-height:1}
.src{color:#8b96a3;font-size:6.6pt}
.keys{padding-left:4mm;font-size:7.8pt} .keys li{margin:.5mm 0}
.tip{border-left:1mm solid #a8312a;background:#f8efee;padding:2mm 2.6mm;border-radius:0 1.4mm 1.4mm 0;font-size:7.6pt}
.tt{font-weight:700;color:#a8312a;font-size:6.8pt;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.6mm}

.steps{flex:1;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:auto auto;gap:3mm 5mm;align-content:start}
.step{display:flex;flex-direction:column}
.sh{display:flex;align-items:center;gap:2mm;font-weight:700;color:#14283d;font-size:8.6pt;margin-bottom:1.2mm}
.sn{width:5.4mm;height:5.4mm;border-radius:50%;background:#14283d;color:#fff;font-size:8pt;display:inline-flex;align-items:center;justify-content:center}
.sn.bad{background:#a8312a}
.step p{font-size:7.4pt;color:#3c4652;margin-top:1mm}
.step.mid{justify-content:flex-start}
.band{display:grid;grid-template-columns:128mm 1fr;gap:5mm;margin-top:3mm;align-items:start}
.laws{font-size:7.6pt} .laws ol{padding-left:4mm} .laws li{margin:.5mm 0}
.warn{margin-top:1.6mm;background:#f2f4f7;border-radius:1.2mm;padding:1.4mm 2mm;font-weight:500;color:#a8312a}
.lg{display:flex;align-items:center;gap:1.6mm;margin:.6mm 0} .lg i{width:3mm;height:3mm;border-radius:50%;display:inline-block}

footer{margin-top:auto;border-top:.25mm solid #d6dbe1;padding-top:1.6mm;font-size:6.3pt;color:#4f5b68;display:flex;flex-direction:column;gap:.8mm}
.meta{color:#808b97}
.foot{display:flex;justify-content:space-between;color:#8a6a2f;font-weight:500;letter-spacing:.04em;margin-top:.6mm}
.pn{font-weight:700}

.r3b{display:grid;grid-template-columns:104mm 1fr;gap:5mm;align-items:start}
.facts.f3{grid-template-columns:44mm 1fr 66mm}
.g3 .row .f{flex:1}
.legend{display:flex;align-items:center;gap:2mm;font-size:7.2pt;color:#3c4652;margin-bottom:2mm}
.legend span{margin-left:auto;color:#8b96a3}
.sw{width:3.4mm;height:3.4mm;border-radius:.8mm;display:inline-block;margin-left:2mm}
.sw.cy{background:#3fd6d0} .sw.rd{background:#b3121b} .sw.bl{background:#2f6fd6}
.rm{white-space:nowrap;margin-left:auto;font-weight:500;font-size:7pt;color:#0f8a86;background:#e6f6f5;border-radius:1mm;padding:.2mm 1.2mm}
.steps.s8{grid-template-columns:repeat(4,1fr);gap:2.6mm 3.2mm}
.sn.real{background:#8a6a2f}
.step.real .im{background:#000}
.photos{margin-top:2.4mm}
.prow{display:flex;gap:3mm;align-items:flex-start}
.cred{font-size:6.4pt;color:#808b97;margin-top:.8mm}
.band.b3{grid-template-columns:84mm 1fr;align-items:center}
.band.b4{grid-template-columns:112mm 31mm 1fr;align-items:start}
.note{font-size:7.4pt;background:#f2f4f7;border-radius:1.2mm;padding:1.8mm 2.4mm}
.note b{color:#a8312a}
"""
html = f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"/><title>{HEAD} — örnek sayfalar (v3)</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
open(os.path.join(BOOK, "build", "atlas_v3.html"), "w").write(html)
for nm, mm, px, dpi in DPI:
    print(f"{nm:22s} {mm:6.1f} mm  {px:5d} px  {dpi:5.0f} dpi{'  LOW' if dpi < 300 else ''}")
print("ok")
