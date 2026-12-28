"""Endodonti Görsel Klinik Atlası: sample pages (A4) from the Blender renders.

python build_pages.py <renders_dir> <book_dir>
  renders_dir: holds p1/, p2/, p3/ (PNG + anchor JSON written by render_p1/2/3.py)
  book_dir:    books/endo-atlas  (writes figures/*.jpg and build/atlas_sample.html)

Labels are drawn as SVG over each figure from the projected 3D anchor points, so a
leader line always ends on the anatomy it names. Then run build_pdf.mjs.
"""
import json
import os
import sys

from PIL import Image

R, BOOK = sys.argv[1], sys.argv[2]
FIG = os.path.join(BOOK, "figures")
os.makedirs(FIG, exist_ok=True)
os.makedirs(os.path.join(BOOK, "build"), exist_ok=True)


def flat(png, jpg, crop=None, scale=1.0):
    im = Image.open(png).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    im = bg.convert("RGB")
    if crop:
        im = im.crop(crop)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im.save(os.path.join(FIG, jpg), quality=93, subsampling=0, dpi=(300, 300))
    return im.size


def anchors(js):
    return json.load(open(js))["anchors"]


def place(labels, w, h, margin, gap, fs):
    """labels: [(text, (x, y), side)] → text positions on the left/right edge, no overlaps.
    A label whose text would cover its own anchor moves 2 lines toward the image centre."""
    out = []
    for side in ("L", "R"):
        want = []
        for text, (x, y), _ in [lb for lb in labels if lb[2] == side]:
            tw = len(text) * fs * 0.55 + fs
            covers = x < margin + tw if side == "L" else x > w - margin - tw
            want.append((y + (2.2 * gap if y < h / 2 else -2.2 * gap) if covers else y, text, x, y))
        last = -1e9
        for wy, text, x, y in sorted(want):
            ty = max(wy, last + gap)
            last = ty
            tx = margin if side == "L" else w - margin
            out.append((text, x, y, tx, ty, side))
    return out


def svg(w, h, labels, fs, extra=""):
    fs = fs * w if fs < 1 else fs
    gap = fs * 1.35
    items = []
    for text, x, y, tx, ty, side in place(labels, w, h, fs * 0.4, gap, fs):
        anchor = "start" if side == "L" else "end"
        # the leader starts beyond the text so it never crosses it
        lx = tx + (len(text) * fs * 0.52 + fs * 0.4) * (1 if side == "L" else -1)
        items.append(
            f'<line x1="{lx:.1f}" y1="{ty - fs * 0.32:.1f}" x2="{x:.1f}" y2="{y:.1f}" class="ld"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{fs * 0.16:.1f}" class="dot"/>'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="lb" font-size="{fs:.1f}">{text}</text>')
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet">{extra}{"".join(items)}</svg>')


def fig(jpg, size, labels, fs, cls="", extra="", tag=""):
    w, h = size
    return (f'<figure class="f {cls}"><div class="im" style="aspect-ratio:{w}/{h}">'
            f'<img src="../figures/{jpg}"/>{svg(w, h, labels, fs, extra)}</div>{tag}</figure>')


def side(x, w):
    return "L" if x < w / 2 else "R"


# ------------------------------------------------------------------ page 1
p1 = os.path.join(R, "p1")
pages = []
CN = {"MB_a": "MB1", "MB_b": "MB2", "MB": "MB (birleşik)", "DB": "DB", "P": "P"}
A = anchors(f"{p1}/p1_buccal.json")
sb = flat(f"{p1}/p1_buccal.png", "p1_bukkal.jpg")
lb_b = [
    ("Pulpa boynuzları", A["horns"]["MB"], "R"),
    ("Pulpa odası", A["chamber"], "L"),
    ("MB kökü (MB1 + MB2)", A["apex"]["MB_a"], side(A["apex"]["MB_a"][0], sb[0])),
    ("DB kökü", A["apex"]["DB"], side(A["apex"]["DB"][0], sb[0])),
    ("P kökü (arkada)", A["apex"]["P"], "R" if A["apex"]["P"][0] > A["apex"]["MB_a"][0] else "L"),
]
A = anchors(f"{p1}/p1_mesial.json")
sm = flat(f"{p1}/p1_mesial.png", "p1_mezyal.jpg")
lb_m = [
    ("MB1", A["canals"]["MB_a"], side(A["canals"]["MB_a"][0], sm[0])),
    ("MB2", A["canals"]["MB_b"], side(A["canals"]["MB_b"][0], sm[0])),
    ("MB1 + MB2 birleşimi", A["apex"]["MB_a"], side(A["apex"]["MB_a"][0], sm[0])),
    ("P kanalı", A["canals"]["P"], side(A["canals"]["P"][0], sm[0])),
    ("Pulpa odası", A["chamber"], "R"),
]
secs = []
for i, (nm, t) in enumerate((("p1_sec1", "Koronal üçlü"), ("p1_sec2", "Orta üçlü"), ("p1_sec3", "Apikal üçlü"))):
    A = anchors(f"{p1}/{nm}.json")
    sz = flat(f"{p1}/{nm}.png", nm + ".jpg")
    lbs = []
    for k, p in A["canals"].items():
        base = k.rstrip("'")
        if base in CN and (k == base):
            lbs.append((CN[base], p, side(p[0], sz[0])))
    m, bb = A["mesial"], A["buccal"]
    extra = (f'<text x="{m[0]:.0f}" y="{m[1]:.0f}" class="ori" font-size="{sz[0] * 0.05:.0f}" text-anchor="middle">M</text>'
             f'<text x="{bb[0]:.0f}" y="{bb[1] + sz[0] * 0.02:.0f}" class="ori" font-size="{sz[0] * 0.05:.0f}" text-anchor="middle">B</text>')
    secs.append(fig(nm + ".jpg", sz, lbs, 0.055, extra=extra, tag=f"<figcaption>{t}</figcaption>"))

pages.append(f"""
<section class="page">
 <header><div class="ch">1</div><div><div class="kick">BÖLÜM 1 · PULPA VE KÖK KANALI ANATOMİSİ</div>
 <h1>Maksiller birinci molar: pulpa odası ve kanal sistemi</h1></div></header>
 <div class="p1">
  <div class="views">
   <div class="cell">{fig("p1_bukkal.jpg", sb, lb_b, 0.034, tag='<figcaption><b>A</b> Bukkal görünüm · şeffaflaştırılmış diş, boyalı pulpa (kökler yukarıda)</figcaption>')}</div>
   <div class="cell">{fig("p1_mezyal.jpg", sm, lb_m, 0.034, tag='<figcaption><b>B</b> Mezyal görünüm · MB kökünde iki kanal</figcaption>')}</div>
  </div>
  <div class="secrow"><div class="sech"><b>C</b> Kök kesitleri (okluzalden bakış) <span>M = mezyal · B = bukkal</span></div><div class="secs">{"".join(secs)}</div></div>
  <div class="notes3">
   <div class="data"><div class="num">~%57</div><div>maksiller 1. molarda MB kökünde <b>ikinci kanal (MB2)</b> görülme sıklığı<br/><span class="src">Cleghorn ve ark. 2006, sistematik derleme</span></div></div>
   <ol class="keys">
    <li>Sık düzen: <b>3 kök, 4 kanal</b> (MB1, MB2, DB, P).</li>
    <li><b>Bu modelde</b> MB1 ve MB2 ayrı seyreder, apekse yakın birleşir (Vertucci tip II).</li>
    <li>P kanalı en geniş ve en düz; MB kanalları en dar.</li>
   </ol>
   <div class="tip"><div class="tt">Klinik ipucu</div>MB2 girişini MB'den palatinale uzanan hat üzerinde, MB'nin hemen palatinalinde arayın.</div>
  </div>
 </div>
 <footer>
  <div class="refs"><b>Kaynaklar</b> Vertucci FJ. Oral Surg Oral Med Oral Pathol 1984;58:589–599 · Cleghorn BM, Christie WH, Dong CCS. J Endod 2006;32:813–821 · Krasner P, Rankow HJ. J Endod 2004;30:5–16 · AAE Glossary of Endodontic Terms, 10. baskı, 2020.</div>
  <div class="meta">3B model: “Maxillary First Molar with Two Root Canals”, University of Dundee, CC BY 4.0 · Görseller 3B görselleştirmedir, gerçek hasta görüntüsü değildir.</div>
 </footer>
 <div class="pn">1</div>
</section>""")

# ------------------------------------------------------------------ page 2
p2 = os.path.join(R, "p2")
steps2 = [
    ("p2_s1", "Planlama", "Okluzal anatomi incelenir; giriş sınırı (kesik çizgi) oda tavanının izdüşümüne göre çizilir."),
    ("p2_s2", "Penetrasyon", "Frez, odanın en geniş olduğu noktada diş uzun aksına paralel ilerletilir."),
    ("p2_s3", "Tavanın kaldırılması", "Pulpa boynuzları dahil tüm tavan kaldırılır; duvarlar hafif diverjan."),
    ("p2_s4", "Oda pulpasının temizlenmesi", "Taban korunur; koyu taban ile açık renkli duvarlar ayırt edilir."),
    ("p2_s5", "Girişlerin bulunması", "Sond, MB'den palatinale uzanan hatta MB2 girişini arar."),
]
cells = []
for i, (nm, t, cap) in enumerate(steps2, 1):
    A = anchors(f"{p2}/{nm}.json")
    sz = flat(f"{p2}/{nm}.png", nm + ".jpg")
    w, h = sz
    lbs, extra = [], ""
    if nm == "p2_s1":
        pts = [A[k] for k in sorted(A) if k.startswith("o0")]
        extra = '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '" class="outline"/>'
    if nm in ("p2_s4", "p2_s5"):
        hid = json.load(open(f"{p2}/{nm}.json")).get("hidden", [])
        lbs = [(k, A["ori_" + k], side(A["ori_" + k][0], w)) for k in ("P", "MB", "MB2", "DB") if "ori_" + k not in hid]
    cells.append(f'<div class="step"><div class="sn">{i}</div><div class="st">{t}</div>'
                 f'{fig(nm + ".jpg", sz, lbs, 0.045, extra=extra)}<p>{cap}</p></div>')

pages.append(f"""
<section class="page">
 <header><div class="ch">5</div><div><div class="kick">BÖLÜM 5 · GİRİŞ KAVİTESİ</div>
 <h1>Maksiller birinci molarda giriş kavitesi: 5 adım</h1></div></header>
 <div class="steps s5">{"".join(cells)}
  <div class="step notes">
   <div class="tip"><div class="tt">Krasner &amp; Rankow (2004) yasaları</div>
   <ol class="keys">
    <li><b>Merkezilik:</b> oda tabanı MSB hizasında diş merkezindedir.</li>
    <li><b>MSB:</b> odanın yeri için en tutarlı referans MSB'dir.</li>
    <li><b>Renk değişimi:</b> taban, duvarlardan koyudur.</li>
    <li><b>Giriş yeri:</b> kanal girişleri taban-duvar birleşim köşelerindedir.</li>
   </ol></div>
   <div class="warn"><b>Kaçının:</b> tabanı oymak (perforasyon riski) · tavan artığı bırakmak (boynuz dokusu, renklenme).</div>
  </div>
 </div>
 <footer>
  <div class="refs"><b>Kaynaklar</b> Krasner P, Rankow HJ. J Endod 2004;30:5–16 · Patel S, Rhodes J. Br Dent J 2007;203:133–140 · AAE. Endodontics: Colleagues for Excellence — Access Opening and Canal Location, 2010.</div>
  <div class="meta">3B model: University of Dundee, CC BY 4.0; giriş kavitesi aşamaları modelden hesaplanmıştır · 3B görselleştirme, gerçek hasta görüntüsü değildir.</div>
 </footer>
 <div class="pn">2</div>
</section>""")

# ------------------------------------------------------------------ page 3
p3 = os.path.join(R, "p3")
steps3 = [
    ("p3_s1", "Koronal genişletme", "Orifis şekillendirici (25/.08) kanalın koronal üçte ikisinde; apikale erişim kolaylaşır."),
    ("p3_s2", "Çalışma boyu", "#10 K-eğe; stop referans tüberkülde. ÇB = foramenden ~0,5–1 mm kısa."),
    ("p3_s3", "Kayma yolu", "#15–20 K-eğe ile ÇB'ye kadar düzgün, tekrarlanabilir yol."),
    ("p3_s4", "NiTi şekillendirme", "25/.06 döner eğe ÇB'ye; bol irrigasyon, eğe sık temizlenir."),
    ("p3_s5", "Son şekil", "Sürekli konik form; foramen yeri ve apikal daralma korunur."),
    ("p3_s6", "Hata: transportasyon", "Düz eğe eğriliği düzeltir: dış duvarda zip, iç duvarda incelme."),
]
cells = []
for i, (nm, t, cap) in enumerate(steps3, 1):
    A = anchors(f"{p3}/{nm}.json")
    full = Image.open(f"{p3}/{nm}.png")
    W, H = full.size
    # crop to the mesial root + instrument (the figure column is narrow)
    cx = int(A["foramen"][0])
    x0 = max(0, min(W - int(W * 0.62), cx - int(W * 0.31)))
    crop = (x0, 0, x0 + int(W * 0.62), H)
    sz = flat(f"{p3}/{nm}.png", nm + ".jpg", crop)
    sh = lambda p: (p[0] - x0, p[1])  # noqa: E731
    lbs = []
    if nm == "p3_s2":
        lbs = [("Stop / referans", sh(A["ref"]), "L"), ("ÇB", sh(A["WL"]), "L"), ("Foramen", sh(A["foramen"]), "R")]
    elif nm == "p3_s1":
        lbs = [("Kanal girişi", sh(A["orifice"]), "L")]
    tag = ""
    if nm in ("p3_s5", "p3_s6"):  # apical-third zoom
        fx, fy = A["foramen"]
        r = int(W * 0.14)
        box = (int(fx - r), int(fy - 2.2 * r), int(fx + r), int(fy + 0.6 * r))
        zs = flat(f"{p3}/{nm}.png", nm + "_zoom.jpg", box)
        tag = f'<div class="zoom"><img src="../figures/{nm}_zoom.jpg"/><span>apikal üçlü</span></div>'
    cells.append(f'<div class="step"><div class="sn{" bad" if nm == "p3_s6" else ""}">{i}</div><div class="st">{t}</div>'
                 f'{fig(nm + ".jpg", sz, lbs, 0.055, tag=tag)}<p>{cap}</p></div>')

pages.append(f"""
<section class="page">
 <header><div class="ch">8</div><div><div class="kick">BÖLÜM 8 · MANUEL VE DÖNER ALET PREPARASYONU</div>
 <h1>Mandibular molar mezyobukkal kanal: crown-down sıra</h1></div></header>
 <div class="steps s6">{"".join(cells)}</div>
 <div class="legend">
  <span><i style="background:#b3261e"></i>orijinal kanal</span><span><i style="background:#1a61d9"></i>prepare edilmiş kanal</span>
  <span class="iso">ISO 3630-1: uç çapı (mm) = numara/100 · K-eğe konikliği .02 · tutamak rengi = numara (#10 mor, #20 sarı)</span>
 </div>
 <footer>
  <div class="refs"><b>Kaynaklar</b> Schilder H. Dent Clin North Am 1974;18:269–296 · Weine FS, Kelly RF, Lio PJ. J Endod 1975;1:255–262 · Ricucci D, Langeland K. Int Endod J 1998;31:394–409 · Peters OA. J Endod 2004;30:559–567 · ISO 3630-1.</div>
  <div class="meta">3B model: GIDPTD, Universitat de València (Folguera, Melo, Llena, Forner), CC BY 4.0 · Aletler ISO ölçülerine göre modellenmiştir · 3B görselleştirme, gerçek hasta görüntüsü değildir.</div>
 </footer>
 <div class="pn">3</div>
</section>""")

FONTS = "../../../public/fonts"
html = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"/><title>Endodonti Görsel Klinik Atlası — örnek sayfalar</title>
<style>
@font-face{{font-family:Inter;font-weight:300;src:url({FONTS}/inter-latin-300-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:Inter;font-weight:300;src:url({FONTS}/inter-latin-ext-300-normal.woff2);unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:Inter;font-weight:500;src:url({FONTS}/inter-latin-500-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:Inter;font-weight:500;src:url({FONTS}/inter-latin-ext-500-normal.woff2);unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:Inter;font-weight:700;src:url({FONTS}/inter-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:Inter;font-weight:700;src:url({FONTS}/inter-latin-ext-700-normal.woff2);unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:Play;font-weight:700;src:url({FONTS}/playfair-display-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:Play;font-weight:700;src:url({FONTS}/playfair-display-latin-ext-700-normal.woff2);unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:Inter;font-weight:300;color:#1d2733;font-size:8.6pt;line-height:1.32}}
.page{{width:210mm;height:297mm;padding:12mm 12mm 10mm;position:relative;display:flex;flex-direction:column;page-break-after:always;overflow:hidden}}
header{{display:flex;gap:5mm;align-items:center;border-bottom:.5mm solid #16324f;padding-bottom:3mm;margin-bottom:4mm}}
.ch{{font-family:Play;font-size:34pt;color:#b3261e;line-height:1;width:13mm;text-align:center}}
.kick{{font-weight:700;letter-spacing:.12em;font-size:7.4pt;color:#16324f}}
h1{{font-family:Play;font-size:17pt;font-weight:700;color:#16324f;line-height:1.15;margin-top:1mm}}
.f{{position:relative}}
.im{{position:relative;width:100%}}
.im img,.im svg{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}}
.lb{{font-family:Inter;font-weight:500;fill:#16324f;paint-order:stroke;stroke:#fff;stroke-width:5px}}
.ld{{stroke:#16324f;stroke-width:1.6}}
.dot{{fill:#16324f;stroke:#fff;stroke-width:1.5}}
.outline{{fill:none;stroke:#16324f;stroke-width:4;stroke-dasharray:14 9}}
figcaption{{font-size:7.6pt;color:#465566;margin-top:1mm}}
figcaption b{{color:#b3261e}}

.p1{{flex:1;display:flex;flex-direction:column;gap:3mm;min-height:0}}
.views{{flex:1.6;display:grid;grid-template-columns:1fr 1fr;gap:6mm;min-height:0}}
.views .cell{{min-height:0;display:flex}}
.views .f{{flex:1;display:flex;flex-direction:column;min-height:0}}
.views .im{{flex:1;min-height:0;width:100%;max-height:none;aspect-ratio:auto !important}}
.secrow{{flex:.62;display:flex;flex-direction:column;min-height:0}}
.sech{{font-size:7.6pt;color:#465566;margin-bottom:1mm}} .sech b{{color:#b3261e}} .sech span{{margin-left:3mm;color:#7b8794}}
.secs{{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;min-height:0}}
.secs .f{{display:flex;flex-direction:column;min-height:0;height:100%}} .secs .im{{flex:1;min-height:0;width:100%;max-height:none;aspect-ratio:auto !important}} .secs figcaption{{text-align:center;font-weight:500}}
.ori{{font-family:Inter;font-weight:700;fill:#b3261e}}
.notes3{{display:grid;grid-template-columns:1.1fr 1.3fr 1fr;gap:4mm;align-items:start}}
.old-grid-p1{{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1.55fr 1fr;gap:4mm 6mm;min-height:0}}
.notes{{justify-content:flex-start;gap:3mm}}
.data{{display:flex;gap:3mm;align-items:center;background:#f3f5f8;padding:3mm;border-radius:1.5mm}}
.num{{font-family:Play;font-size:24pt;color:#b3261e;font-weight:700}}
.src{{color:#6a7786;font-size:7pt}}
.keys{{padding-left:4.5mm}} .keys li{{margin:.8mm 0}}
.tip{{border-left:1.2mm solid #b3261e;background:#fbf1f0;padding:2.4mm 3mm;border-radius:0 1.5mm 1.5mm 0}}
.tt{{font-weight:700;color:#b3261e;font-size:7.4pt;letter-spacing:.08em;text-transform:uppercase;margin-bottom:1mm}}
.warn{{background:#f3f5f8;padding:2.4mm 3mm;border-radius:1.5mm;margin-top:2.5mm}}
.steps{{flex:1;display:grid;gap:3.5mm 5mm;min-height:0}}
.steps.s5{{grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr}}
.steps.s6{{grid-template-columns:repeat(3,1fr);grid-template-rows:1fr 1fr}}
.step{{position:relative;display:flex;flex-direction:column;min-height:0}}
.step .f{{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}}
.step .im{{height:100%;width:auto;max-width:100%}}
.sn{{position:absolute;top:0;left:0;width:7mm;height:7mm;border-radius:50%;background:#16324f;color:#fff;font-weight:700;font-size:10pt;display:flex;align-items:center;justify-content:center;z-index:2}}
.sn.bad{{background:#b3261e}}
.st{{font-weight:700;color:#16324f;font-size:9pt;padding-left:9mm;line-height:7mm}}
.step p{{font-size:7.8pt;margin-top:1mm;min-height:2.6em}}
.step.notes{{justify-content:center}}
.zoom{{position:absolute;right:0;top:9mm;width:44%;border:.4mm solid #16324f;background:#fff;border-radius:1mm;overflow:hidden}}
.zoom img{{display:block;width:100%}}
.zoom span{{position:absolute;top:.6mm;left:1mm;font-size:6.4pt;font-weight:700;color:#16324f}}
.legend{{display:flex;gap:5mm;align-items:center;font-size:7.4pt;margin-top:2mm;flex-wrap:wrap}}
.legend i{{display:inline-block;width:3mm;height:3mm;border-radius:50%;margin-right:1mm;vertical-align:-.4mm}}
.iso{{color:#465566}}
footer{{border-top:.3mm solid #c6cdd6;padding-top:2mm;margin-top:3mm;font-size:6.6pt;color:#4a5866;display:flex;flex-direction:column;gap:1mm}}
.meta{{color:#7b8794}}
.pn{{position:absolute;bottom:5mm;right:12mm;font-size:7pt;color:#7b8794}}
</style></head><body>{"".join(pages)}</body></html>"""
open(os.path.join(BOOK, "build", "atlas_sample.html"), "w").write(html)
print("ok")
