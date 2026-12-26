"""ENDODONTİ KLİNİK ATLASI · book build, batch 2 (expanded scope: clinical pearls, complications, advanced
techniques): front matter with the new subtitle and reading standards (visual codes, evidence level, training
model vs patient, 7-field clinical-pearls template, 6-step visual sequence) + Chapter 1.1–1.6 (batch 1 pages) +
Chapter 1 clinical pearls + Chapter 23.1 manual loop technique (training model) + references + licence archive.
(build_ch1.py, batch 1, is kept unchanged.)

python build_b2.py <renders_dir> <book_dir>   env LOOP_DIR: render_loop.py outputs, SPEC_ROOT as below
  renders_dir: render_ch1.py outputs for t11, t43, t34 (PNG + anchor JSON); specimen JSON in <spec_root>/sp_<n>
  book_dir:    books/endo-atlas  (writes figures/ch1/*.jpg, build/atlas_ch1.html; then build_pdf.mjs)
env SPEC_ROOT: directory holding sp_11, sp_43, sp_34 (prep_single.py outputs)

Every figure carries its visual-type badge (MCT / SIM / KLN / SEM, see the how-to-use page). Real images (KLN) are
reproduced only under CC BY 4.0, read from each article's PMC record; the credit line prints the licence and the
change made (crop). The build prints the effective dpi of every raster at its printed size (must be ≥ 300).
"""
import html as H
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "book"))
import toc as T  # noqa: E402

R, BOOK = sys.argv[1], sys.argv[2]
SPEC = os.environ.get("SPEC_ROOT", R)
FIG = os.path.join(BOOK, "figures", "ch1")
LIC = os.path.join(BOOK, "sources", "licensed")
os.makedirs(FIG, exist_ok=True)
DPI = []
REFS = {r["doi"]: r for r in json.load(open(os.path.join(BOOK, "book", "references.json")))}
USED = []  # DOIs in citation order (chapter reference list)
LICLOG = []  # (figure id, page, type, file, source, licence, change)


# ---------------------------------------------------------------- raster helpers (as build_pages3, v3 look)
def plate_bg(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2)
    t = np.clip(r, 0, 1)[..., None] ** 1.5
    c0, c1 = np.array([38, 43, 50]) / 255, np.array([16, 18, 21]) / 255
    return c0 * (1 - t) + c1 * t


def load(f):
    return np.asarray(Image.open(f).convert("RGBA")).astype(np.float32) / 255


def composite(passes, op=0.3):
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
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def autocrop(im, alpha_png=None, pad=0.04):
    """crop to the content (alpha of the render pass) with a margin; returns image and offset"""
    a = np.asarray(Image.open(alpha_png).convert("RGBA"))[..., 3] if alpha_png else None
    if a is None:
        return im, (0, 0)
    ys, xs = np.nonzero(a > 8)
    h, w = a.shape
    m = int(pad * max(w, h))
    box = (max(0, xs.min() - m), max(0, ys.min() - m), min(w, xs.max() + m), min(h, ys.max() + m))
    return im.crop(box), box[:2]


def write(im, name, print_w_mm):
    im.save(os.path.join(FIG, name), quality=94, subsampling=0, dpi=(300, 300))
    DPI.append((name, print_w_mm, im.width, im.width / (print_w_mm / 25.4)))
    return im.size


# ---------------------------------------------------------------- labels (SVG from projected anchors)
def place(labels, w, h, margin, gap, fs):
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
    items = []
    for text, x, y, tx, ty, sd in place(labels, w, h, fs * 0.5, fs * 1.4, fs):
        anchor = "start" if sd == "L" else "end"
        lx = tx + (len(text) * fs * 0.54 + fs * 0.4) * (1 if sd == "L" else -1)
        items.append(f'<line x1="{lx:.1f}" y1="{ty - fs * 0.32:.1f}" x2="{x:.1f}" y2="{y:.1f}" class="ld"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{fs * 0.17:.1f}" class="dot"/>'
                     f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="lb" font-size="{fs:.1f}">{text}</text>')
    return f'<svg class="{"dk" if dark else "lt"}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet">{extra}{"".join(items)}</svg>'


BADGE = {"MCT": ("MCT", "b-mct"), "SIM": ("SIM", "b-sim"), "KLN": ("KLN", "b-kln"), "SEM": ("SEM", "b-sem"),
         "3B": ("3B", "b-3b"), "LAB": ("EĞİTİM MODELİ", "b-lab"), "VIT": ("IN VITRO", "b-vit"),
         "EY": ("KANIT: YÜKSEK", "b-ey"), "EO": ("KANIT: ORTA", "b-eo"), "ED": ("KANIT: DÜŞÜK", "b-ed")}


def badge(code):
    t, c = BADGE[code]
    return f'<span class="bd {c}">{t}</span>'


def fig(name, size, labels, wmm, code, cap, fs_pt=7.2, extra="", dark=True, cls="", style="", tags=()):
    w, h = size
    fs = fs_pt * 0.3528 / wmm * w
    tg = "".join(f'<span class="bd2 {BADGE[t][1]}">{BADGE[t][0]}</span>' for t in tags)
    return (f'<figure class="f {cls}" style="{style}"><div class="im{"" if dark else " wt"}" style="aspect-ratio:{w}/{h}">'
            f'<img src="../figures/ch1/{name}"/>{svg(w, h, labels, fs, extra, dark)}{badge(code)}{tg}</div>'
            f'<figcaption>{cap}</figcaption></figure>')


def letters(pts, w, wmm, keys):
    """orientation letters (L labial, Li lingual, M mesial, D distal) at projected points"""
    fs = 7.6 * 0.3528 / wmm * w
    return "".join(f'<text x="{pts[k][0]:.0f}" y="{pts[k][1]:.0f}" class="ori" font-size="{fs:.0f}" text-anchor="middle">{t}</text>'
                   for k, t in keys if k in pts)


def scalebar(w, h, px_per_mm, mm, wmm, pos=(0.08, 0.95), dark=True):
    x, y = w * pos[0], h * pos[1]
    L = px_per_mm * mm
    c = "#e8ecf0" if dark else "#16324f"
    fs = 6.5 * 0.3528 / wmm * w
    return (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + L:.0f}" y2="{y:.0f}" stroke="{c}" stroke-width="{max(3, L * 0.035):.0f}"/>'
            f'<text x="{x + L / 2:.0f}" y="{y - fs * 0.5:.0f}" fill="{c}" font-size="{fs:.0f}" text-anchor="middle" class="sbt">{mm} mm</text>')


def side(p, w):
    return "L" if p[0] < w / 2 else "R"


def fmt(v, nd=1):
    return f"{v:.{nd}f}".replace(".", ",")


def cite(*dois):
    """[n] citation numbers in order of first use"""
    ns = []
    for d in dois:
        if d not in USED:
            USED.append(d)
        ns.append(USED.index(d) + 1)
    return "<sup class='ct'>[" + ",".join(str(n) for n in sorted(ns)) + "]</sup>"


def short(doi):
    r = REFS[doi]
    a = r["authors"]
    who = a[0].split(" ")[0] + (" ve ark." if len(a) > 2 else (" ve " + a[1].split(" ")[0] if len(a) == 2 else ""))
    return f"{who} {r['year']}"


# ---------------------------------------------------------------- specimen data
SPN = {"11": "Maksiller santral kesici (11)", "43": "Mandibular kanin (43)", "34": "Mandibular birinci premolar (34)"}
SKF = {"11": "4db3d1aadbbd48578accb10324ebce4d", "43": "71a97a793adc4656b86b690969a5842a",
       "34": "7e325316ef424bc6b71ee680528b6eeb"}
SPJ = {k: json.load(open(os.path.join(SPEC, f"sp_{k}", "spec.json"))) for k in SPN}


def anat_apex(k):
    """root tip (as specimen.Specimen.anat_apex): centre of the lowest tooth voxels"""
    d = np.load(os.path.join(SPEC, f"sp_{k}", "spec.npz"))
    t, o, st = d["tooth"], d["origin"], float(d["step"])
    kz = np.nonzero(t.any((0, 1)))[0].min()
    ii, jj = np.nonzero(t[:, :, kz + 1] | t[:, :, kz])
    return np.array([o[0] + st * ii.mean(), o[1] + st * jj.mean(), o[2] + st * kz])


FA = {}


def fa_dist(k):
    """major foramen (canal exit on the root surface) to anatomical apex (root tip), mm"""
    if k not in FA:
        FA[k] = float(np.linalg.norm(np.array(SPJ[k]["foramen"]) - anat_apex(k)))
    return FA[k]


def mct_cred(k):
    return (f"Örnek: {SPN[k]}, Melbourne Dental School mikro-BT modeli (Sketchfab {SKF[k][:8]}…), CC BY 4.0; "
            "yeniden işlendi: dokular ayrıldı, kesit ve render bu atlas için üretildi.")


def jsn(n):
    return json.load(open(os.path.join(R, n + ".json")))


def plate(name, out, wmm, passes=None, crop=True):
    """render (+ pulp pass) on the charcoal plate, cropped to content; returns size, crop offset, anchors"""
    js = jsn(name)
    if passes:
        im = composite([os.path.join(R, p + ".png") for p in passes], 0.25)
        im, off = autocrop(im, os.path.join(R, passes[0] + ".png")) if crop else (im, (0, 0))
    else:
        im = composite([os.path.join(R, name + ".png")])
        im, off = autocrop(im, os.path.join(R, name + ".png")) if crop else (im, (0, 0))
    sz = write(im, out, wmm)
    a = {k: (v[0] - off[0], v[1] - off[1]) for k, v in js["anchors"].items()}
    return sz, a, js


def licensed(fn, out, wmm, box=None, white=False):
    im = Image.open(os.path.join(LIC, fn)).convert("RGB")
    if box:
        im = im.crop(box)
    return write(im, out, wmm)


# ---------------------------------------------------------------- page frame
HEAD = T.TITLE.upper().replace("I", "I")
HEAD = "ENDODONTİ KLİNİK ATLASI"
AUTH = " · ".join(T.AUTHORS)
pages = []
PN = [0]


def page(kick, chap, title, body, notes="", roman=None):
    PN[0] += 1
    no = roman or str(PN[0])
    pages.append(f"""
<section class="page">
 <div class="run"><span>{HEAD}</span><span>{kick}</span></div>
 <header><div class="ch">{chap}</div><h1>{title}</h1></header>
 {body}
 <footer>{f'<div class="meta">{notes}</div>' if notes else ''}
 <div class="foot"><span>{AUTH}</span><span class="pn">{no}</span></div></footer>
</section>""")


# ================================================================ FRONT MATTER
pages.append(f"""
<section class="page title">
 <div class="tband"></div>
 <div class="tt1">{T.TITLE}</div>
 <div class="tt2">{T.SUBTITLE}</div>
 <div class="tau">{"<br/>".join(T.AUTHORS)}</div>
 <div class="tdraft">Bilimsel inceleme taslağı · kümülatif sürüm · Bölüm 1, 2, 5, 9 ve 23.1 · Aralık 2026</div>
 <div class="tnote">Görseller: gerçek mikro-BT örnekleri (MCT), bu örneklerden hesaplanan simülasyonlar (SIM), lisanslı gerçek klinik
 görüntüler (KLN) ve özgün şemalar (SEM). Her görselin kaynağı ve lisansı Ek A'da listelenmiştir.</div>
</section>""")


def toc_pages():
    rows = []
    for no, t, secs in T.CHAPTERS:
        rows.append(f'<div class="tc"><span class="tcn">{no}</span><span class="tct">{t}</span></div>')
        for s, st, v in secs:
            rows.append(f'<div class="ts"><span class="tsn">{s}</span><span class="tst">{st}</span>'
                        f'<span class="tsv">{"".join(badge(c) for c in v)}</span></div>')
    half = next(i for i, r in enumerate(rows) if '<span class="tcn">10</span>' in r)  # page 2 starts at Ch. 10
    fr = "".join(f'<div class="ts"><span class="tsn"></span><span class="tst">{x}</span></div>' for x in T.FRONT)
    bk = "".join(f'<div class="ts"><span class="tsn"></span><span class="tst">{x}</span></div>' for x in T.BACK)
    for i, chunk in enumerate((fr + "".join(rows[:half]), "".join(rows[half:]) + '<div class="tc"><span class="tcn"></span><span class="tct">Ekler</span></div>' + bk)):
        page("İÇİNDEKİLER", "", "İçindekiler" + (" (devam)" if i else ""), f'<div class="toc">{chunk}</div>',
             "Planlanan görsel türleri her alt bölümün yanında gösterilmiştir. Her bölüm klinik püf noktaları sayfasıyla kapanır. "
             "Bu kümülatif taslakta Bölüm 1, 2, 5, 9 ve 23.1 hazırdır (durum tablosu: sayfa vi); diğer bölümler aynı standartla eklenecektir.", roman=["ii", "iii"][i])


toc_pages()

# how to use
how = f"""
<div class="how">
 <div class="hw"><div class="hb">{badge('MCT')}</div><div><b class="t">Gerçek mikro-BT örneği</b> Çekilmiş bir insan dişinin mikro-BT taramasından
 elde edilen 3B model. Dış yüzey ve pulpa boşluğu ölçüldüğü gibidir; mine, dentin ve sementin rengi ile sınırları ortalama doku
 kalınlıklarına göre bu atlas için ayrılmıştır. Ölçüler (mm, mm³) örnekten hesaplanır ve tek bir dişe aittir.</div></div><!--EXS-->
 <div class="hw"><div class="hb">{badge('SIM')}</div><div><b class="t">Simülasyon</b> Aynı örnekten hesaplanan görüntü: sanal radyografi (dokuların
 X-ışını soğurmasından), sanal kesit. <span class="red">Gerçek hasta görüntüsü değildir</span>; çerçevesinde her zaman SIM yazar.</div></div>
 <div class="hw"><div class="hb">{badge('KLN')}</div><div><b class="t">Gerçek klinik / laboratuvar görüntüsü</b> Yayımlanmış makalelerden, ticari kullanıma
 izin veren <b>CC BY 4.0</b> lisansıyla alınmış fotoğraf, radyografi, KIBT ya da mikro-BT görüntüsü. Altında yazar, dergi, DOI ve
 yapılan değişiklik (kırpma) yazılıdır.</div></div>
 <div class="hw"><div class="hb">{badge('SEM')}</div><div><b class="t">Özgün şema</b> Kavramı sadeleştirmek için çizilmiş; ölçeksizdir. Sayısal değerler
 kaynağıyla birlikte verilir.</div></div>
 <div class="hw"><div class="hb">{badge('3B')}</div><div><b class="t">Özgün 3B model</b> Gerçek boyutlarına göre modellenmiş alet, cihaz veya şeffaf eğitim
 bloğu. Gerçek bir diş ya da hasta değildir; mekanizmayı büyütülmüş ve kesitli göstermek içindir.</div></div>
</div>
<div class="howr">
 <div class="note"><b>Yön harfleri</b> L labial/bukkal · Li lingual/palatinal · M mezyal · D distal. Kesitlerde harfler kesit düzleminin iki
 yanındaki yüzeyleri gösterir. <b>Ölçek çubuğu</b> o görüntüdeki gerçek boyuttur.</div>
 <div class="note"><b>Aşamalı anlatım</b> Her alt bölüm aynı sırayı izler: <i>normal anatomi</i> → <i>varyasyon</i> → <i>klinik sonuç /
 komplikasyon</i>. Kırmızı çerçeveli kutular klinik uyarıdır.</div>
 <div class="note"><b>Kaynaklar</b> Köşeli parantezli numaralar bölüm sonundaki kaynakçaya gider; her kaynağın DOI bağlantısı vardır ve
 PubMed kaydıyla doğrulanmıştır. Bir değer tek bir örnekten ölçüldüyse “bu örnekte” diye belirtilir; genelleme yalnızca
 kaynaklı verilerle yapılır.</div>
 <div class="note"><b>Baskı</b> Tüm raster görseller basıldıkları boyutta ≥ 300 dpi’dır. Renkler ekranda ve baskıda aynı görünmesi için
 nötr ton eşleme ile işlenmiştir.</div>
</div>"""
page("ATLAS NASIL KULLANILIR", "", "Atlas nasıl kullanılır: görsel türleri ve işaretler", how, roman="iv")

ev = f"""
<div class="intro">Bu atlas klasik anatomi ve tedavi aşamalarının ötesinde, klinikte karşılaşılan gerçek problemlere çözüm sunmayı amaçlar.
Bu nedenle her bölüm aynı üç standardı izler.</div>
<div class="std"><div class="stdh">1 · Kanıt düzeyi</div>
 <div class="evr"><span class="bd2 b-ey">KANIT: YÜKSEK</span> Sistematik derleme / meta-analiz, randomize klinik çalışma, kılavuz (ESE S3, AAE).</div>
 <div class="evr"><span class="bd2 b-eo">KANIT: ORTA</span> Karşılaştırmalı klinik veya laboratuvar çalışmaları, kohort, olgu serileri.</div>
 <div class="evr"><span class="bd2 b-ed">KANIT: DÜŞÜK</span> Tek olgu sunumu, teknik not, uzman görüşü. <b>Standart protokol değildir</b>;
 yalnızca uygun vakada, deneyim ve gözetim altında düşünülebilecek seçenek olarak sunulur.</div></div>
<div class="std"><div class="stdh">2 · Eğitim modeli ve hasta ayrımı</div>
 <div class="evr"><span class="bd2 b-lab">EĞİTİM MODELİ</span> Şeffaf blok, çekilmiş diş veya özgün 3B model üzerinde gösterim. El yapımı
 cihazlar <b>yalnızca bu çerçevede</b> anlatılır; hasta üzerinde doğrulanmış, standart bir yöntem olarak sunulmaz.</div>
 <div class="evr"><span class="bd2 b-vit">IN VITRO</span> Yayımlanmış laboratuvar çalışmasının gerçek fotoğrafı (çekilmiş dişler).</div>
 <div class="evr">{badge('KLN').replace('class="bd', 'class="bd2')} Hasta görüntüsü: yalnızca onamı belirtilmiş, CC BY 4.0 lisanslı yayınlardan.</div>
 <div class="note" style="margin-top:2mm"><b>İleri işlemler</b> (kırık eğe çıkarma, perforasyon tamiri, cerrahi, el yapımı cihazlar) bu kitapta
 <b>uzman gözetiminde eğitim</b> kapsamında anlatılır. Her işlem için durdurma ve sevk ölçütleri ayrıca verilir.</div></div>
<div class="std"><div class="stdh">3 · Klinik püf noktaları şablonu (her bölümün sonunda)</div>
 <div class="pt">{''.join(f'<div><span class="pn2">{i}</span>{t}</div>' for i, t in enumerate(T.PEARLS, 1))}</div></div>
<div class="std"><div class="stdh">4 · Altı aşamalı görsel anlatım (her klinik problemde, mümkün olduğunca)</div>
 <div class="seq">{''.join(f'<div><span class="sq">{i}</span>{t}</div>' for i, t in enumerate(T.SEQUENCE, 1))}</div></div>"""
page("ATLAS NASIL KULLANILIR", "", "Kanıt düzeyi, eğitim modeli ve klinik püf noktaları", ev, roman="v")
DONE = {1: "tamamlandı", 2: "tamamlandı", 5: "tamamlandı", 9: "tamamlandı"}
PART = {23: "23.1 tamamlandı; 23.2–23.9 sırada"}
NEXT = [8, 10, 23, 15, 16, 22]
st_rows = []
for c in T.CHAPTERS:
    no, nm = c[0], c[1]
    stt = DONE.get(no) or PART.get(no) or ("sıradaki partiler" if no in NEXT else "planlandı")
    cls = "l1" if no in DONE else ("l2" if no in PART or no in NEXT else "")
    st_rows.append(f'<tr><td><b>{no}</b></td><td>{nm}</td><td class="{cls}">{stt}</td></tr>')
page("TASLAK DURUMU", "", "Tamamlanan ve kalan bölümler",
     '<div class="intro">Bu PDF kümülatiftir: her yeni partide tamamlanan bölümler eklenir, önceki bölümler yeniden üretilmez. Öncelik, klinikte en sık '
     'zorlanılan konulardır: basamak, apikal blokaj ve transportasyon, kırık eğe, el yapımı teknikler, yeniden tedavi ve perforasyon.</div>'
     f'<table class="tb lvl"><tr><th>Bölüm</th><th>Başlık</th><th>Durum</th></tr>{"".join(st_rows)}</table>'
     '<div class="note" style="margin-top:2mm">Sıra: 8 Transportasyon, apikal blokaj, strip → 10 Kırık eğe → 23.2–23.9 el yapımı teknikler → '
     '15 GP/post uzaklaştırma ve başarısızlık analizi → 16 Perforasyon tamiri → 22 karar verme; ardından 3, 4, 6, 7, 11–14, 17–21.</div>', roman="vi")


# ================================================================ CHAPTER 1
PN[0] = 0
V = "10.1016/0030-4220(84)90085-9"
AHM = "10.1111/iej.12685"
KUT = "10.14219/jada.archive.1955.0099"
VER13 = "10.1111/iej.12061"
CLE07 = "10.1016/j.joen.2006.12.004"
RIC = "10.1046/j.1365-2591.1998.00183.x"
TANG = "10.1186/s12903-023-02830-5"
ZHA = "10.1186/s12903-020-01241-0"
JI = "10.1186/s12903-017-0430-1"
ZCC = "10.1186/s12903-022-02062-z"
MAR = "10.1016/j.joen.2018.12.016"
PET = "10.1097/01.DON.0000129039.59003.9D"


def kln_cred(doi, figno, change="kırpıldı"):
    r = REFS[doi]
    return (f"{short(doi)}, {r['journal']} {r['year']};{r['volume']}:{r['pages']}, Şekil {figno}. "
            f"doi:{doi} · CC BY 4.0 · değiştirildi: {change}.")


def lic(fid, pg, code, file, src, lic_, change):
    LICLOG.append((fid, pg, code, file, src, lic_, change))


# ---------------------------------------------------------------- 1.1 Pulpa–dentin kompleksi (tooth 11)
pg = "1.1"
W = 92
sz, a, _ = plate("t11H_bl", "c1_11_bl.jpg", W)  # 1.8× render for the full-height plate
lb = [("Mine", a["enamel"], "R"), ("Dentin", a["dentin"], "L"), ("Pulpa boynuzu", a["horn"], "L"),
      ("Kök kanalı (pulpa)", a["canal"], "L"), ("Mine–sement sınırı (MSS)", a["cej"], side(a["cej"], sz[0])),
      ("Sement", a["cem"], side(a["cem"], sz[0])), ("Anatomik apeks", a["apex"], "R")]
f_bl = fig("c1_11_bl.jpg", sz, lb, W, "MCT",
           "<b>A</b> Maksiller santral kesici, labio-lingual kesit (kanal boyunca eğri yüzey). Dört doku ve pulpa boşluğu.",
           8, extra=letters(a, sz[0], W, [("-y", "L"), ("+y", "Li")]))
lic("1.1-A", pg, "MCT", "c1_11_bl.jpg", mct_cred("11"), "CC BY 4.0", "yeniden render")
xs = []
for i, (t, fr) in enumerate((("Servikal üçlü", 0.15), ("Orta üçlü", 0.5), ("Apikal üçlü", 0.85)), 1):
    s2, a2, j2 = plate(f"t11_xs{i}", f"c1_11_xs{i}.jpg", 30)
    d = j2.get("canal_mm")
    xs.append(fig(f"c1_11_xs{i}.jpg", s2, [], 30, "MCT", f"<b>{t}</b>" + (f"<br/>kanal {fmt(d[0], 2)} × {fmt(d[1], 2)} mm" if d else ""),
                  extra=letters(a2, s2[0], 30, [("lingual", "Li"), ("mesial", "M")])))
lic("1.1-B", pg, "MCT", "c1_11_xs1–3.jpg", mct_cred("11"), "CC BY 4.0", "yeniden render")
j11 = SPJ["11"]
terms = [("Mine", "Kronu örten, %96 mineral içeren en sert doku; MSS’de incelerek biter."),
         ("Dentin", "Diş gövdesi. Tübüllüdür; tübüller pulpadan mine–dentin sınırına uzanır, bu yüzden açılan dentin pulpaya geçirgendir."),
         ("Sement", "Kökü örten ince tabaka; periodontal ligament liflerini bağlar. Apekse doğru kalınlaşır."),
         ("Pulpa", "Dentini oluşturan odontoblastlar, damar ve sinirlerle dolu yumuşak doku; pulpa odası + kök kanal(lar)ı."),
         ("Pulpa boynuzu", "Pulpa odasının kesici kenara/tüberküllere uzanan çıkıntısı. Gençte yüksektir; travma ve preparasyonda ilk açılan noktadır."),
         ("Kanal ağzı", "Pulpa odası tabanında ya da (tek köklü dişte) servikal bölgede kök kanalının başladığı yer.")]
body = f"""
<div class="intro">Endodontik tedavinin konusu pulpa–dentin kompleksidir: pulpa dentini üretir ve dentinin iç yüzünü
canlı tutar; dentin de pulpayı çevreleyen, tübüllerle pulpaya bağlı tek bir biyolojik birimdir. Bu bölümün tüm 3B görselleri
gerçek dişlerin mikro-BT taramalarından üretilmiştir.</div>
<div class="g11"><div>{f_bl}</div>
 <div class="col">
  <div class="gh"><b>B</b> Aynı dişte üç düzeyde kök kesiti (kesici kenardan bakış)</div>
  <div class="row">{''.join(xs)}</div>
  <div class="stats">
   <div class="stat"><span class="num">{fmt(j11['canal_length'])}</span><span>mm kanal uzunluğu<br/><span class="src">bu örnekte, pulpa odası tavanından foramene</span></span></div>
   <div class="stat"><span class="num">{fmt(j11['pulp_mm3'])}</span><span>mm³ pulpa hacmi<br/><span class="src">bu örnekte · dişin %{fmt(100 * j11['pulp_mm3'] / j11['tooth_mm3'])}’i</span></span></div>
  </div>
  <div class="terms">{''.join(f'<div><b>{k}</b> {v}</div>' for k, v in terms)}</div>
  <div class="tip"><div class="tt">Klinik sonuç</div>Kanal kesiti servikalde ovaldir ve apekse doğru daralıp yuvarlaklaşır (B).
  Döner aletin yuvarlak kesiti oval bölümün uç kısımlarına değmeyebilir; bu nedenle irrigasyon şekillendirme kadar önemlidir{cite(PET)}.</div>
 </div></div>"""
page("BÖLÜM 1 · KÖK KANAL ANATOMİSİ", "1.1", "Pulpa–dentin kompleksi: dokular ve terimler", body,
     "Doku sınırları (mine kalınlığı, MSS eğrisi, sement) ortalama değerlere göre ayrılmıştır; dış yüzey ve pulpa boşluğu mikro-BT ölçümüdür. "
     + mct_cred("11"))

# ---------------------------------------------------------------- 1.2 Vertucci & Ahmed
pg = "1.2"
VT = [("I", "1", [[(0, 0), (0, 1)]]),
      ("II", "2–1", [[(-0.35, 0), (-0.3, 0.45), (0, 0.72), (0, 1)], [(0.35, 0), (0.3, 0.45), (0, 0.72)]]),
      ("III", "1–2–1", [[(0, 0), (0, 0.22), (-0.32, 0.45), (0, 0.78), (0, 1)], [(0, 0.22), (0.32, 0.45), (0, 0.78)]]),
      ("IV", "2", [[(-0.35, 0), (-0.25, 0.6), (-0.15, 1)], [(0.35, 0), (0.25, 0.6), (0.15, 1)]]),
      ("V", "1–2", [[(0, 0), (0, 0.55), (-0.25, 0.8), (-0.18, 1)], [(0, 0.55), (0.25, 0.8), (0.18, 1)]]),
      ("VI", "2–1–2", [[(-0.35, 0), (0, 0.45), (0, 0.6), (-0.2, 1)], [(0.35, 0), (0, 0.45)], [(0, 0.6), (0.2, 1)]]),
      ("VII", "1–2–1–2", [[(0, 0), (0, 0.15), (-0.28, 0.32), (0, 0.5), (0, 0.62), (-0.2, 1)], [(0, 0.15), (0.28, 0.32), (0, 0.5)], [(0, 0.62), (0.2, 1)]]),
      ("VIII", "3", [[(-0.4, 0), (-0.25, 1)], [(0, 0), (0, 1)], [(0.4, 0), (0.25, 1)]])]


def vsvg():
    cw, ch = 90, 230
    out = []
    for i, (n, code, canals) in enumerate(VT):
        x0 = 10 + i * (cw + 8)
        root = (f'M{x0 + 8},20 C{x0 + 4},90 {x0 + 20},200 {x0 + cw / 2},{ch - 4} C{x0 + cw - 20},200 {x0 + cw - 4},90 {x0 + cw - 8},20 Z')
        out.append(f'<path d="{root}" fill="#e9cf9e" stroke="#9c7a45" stroke-width="1.6"/>')
        out.append(f'<rect x="{x0 + 14}" y="6" width="{cw - 28}" height="20" rx="7" fill="#b3121b"/>')
        for c in canals:
            pts = " ".join(f"{x0 + cw / 2 + px * (cw / 2 - 12) * (1 - 0.45 * py):.1f},{24 + py * (ch - 34):.1f}" for px, py in c)
            out.append(f'<polyline points="{pts}" fill="none" stroke="#b3121b" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<text x="{x0 + cw / 2}" y="{ch + 22}" class="vn" text-anchor="middle">Tip {n}</text>'
                   f'<text x="{x0 + cw / 2}" y="{ch + 40}" class="vc" text-anchor="middle">{code}</text>')
    return f'<svg viewBox="0 0 {10 + 8 * (cw + 8)} {ch + 48}" class="sem">{"".join(out)}</svg>'


licensed("ji2017_PMC5708093_fig1.gif", "c1_ji_fig1.jpg", 39.5)
f_ji = fig("c1_ji_fig1.jpg", Image.open(os.path.join(FIG, "c1_ji_fig1.jpg")).size, [], 40, "KLN",
           "<b>C</b> Şeffaflaştırılmış (boyalı) gerçek dişler ve aynı dişlerin KIBT kesitleri: Vertucci tip I–V. " + kln_cred(JI, "1", "değiştirilmedi"), dark=False)
lic("1.2-C", pg, "KLN", "ji2017_PMC5708093_fig1.gif", kln_cred(JI, "1", "değiştirilmedi"), "CC BY 4.0", "yok")
ahm = [("¹11¹", "Tek köklü, tek kanallı maksiller santral kesici", "Vertucci I"),
       ("¹41¹⁻²⁻¹", "Tek kök; kanal ikiye ayrılıp apikalde birleşiyor", "Vertucci III"),
       ("¹34¹⁻²", "Tek kök; kanal apikal üçlüde ikiye ayrılıyor", "Vertucci V"),
       ("²14 B¹ P¹", "İki köklü maksiller premolar, her kökte bir kanal", "kök başına I")]
body = f"""
<div class="intro">Kök kanal sistemi her zaman “bir kök, bir kanal” değildir. Vertucci (1984) şeffaflaştırılmış 2400 dişte kanalların
pulpa odasından apekse kadar nasıl ayrılıp birleştiğini sekiz tipte topladı{cite(V)}. Ahmed ve ark. (2017) ise kök sayısını, diş numarasını
ve her kökün kanal düzenini tek bir kodda yazan yeni bir sistem önerdi{cite(AHM)}.</div>
<div class="gh"><b>A</b> Vertucci kanal konfigürasyonları (koronalden apikale kanal sayısı) {badge('SEM')}</div>
<div class="semw">{vsvg()}</div>
<div class="g12">
 <div class="col"><div class="gh"><b>B</b> Ahmed ve ark. kodu: <span class="code">ᴿTNᴼ⁻ᴹ⁻ᴬ</span> — R kök sayısı, TN diş numarası,
  O–M–A orifisten apekse kanal sayıları{cite(AHM)}</div>
  <table class="tb"><tr><th>Kod</th><th>Anlamı</th><th>Vertucci karşılığı</th></tr>
  {''.join(f'<tr><td class="code">{c}</td><td>{m}</td><td>{v}</td></tr>' for c, m, v in ahm)}</table>
  <div class="tip"><div class="tt">Neden önemli</div>Vertucci tipleri tek köklü dişi iyi anlatır, ama çok köklü dişleri ve Vertucci’ye uymayan
  düzenleri (örn. 2–3–1) tanımlayamaz. Ahmed kodu her kökü ayrı yazar; mikro-BT ve KIBT çalışmalarında giderek daha çok kullanılır{cite(AHM, MAR)}.</div>
  <div class="note"><b>Klinik sonuç</b> Tip II, III ve V’te ikinci kanal çoğunlukla <i>lingual</i> tarafta ve ana kanaldan farklı bir
  düzeyde başlar. Giriş kavitesi bu kanala düz erişim verecek şekilde lingual’e genişletilmezse kanal atlanır (Bölüm 5).</div>
 </div>
 <div>{f_ji}</div></div>"""
page("BÖLÜM 1 · KÖK KANAL ANATOMİSİ", "1.2", "Kanal konfigürasyonları: Vertucci ve Ahmed sınıflamaları", body,
     "Şema A ölçeksizdir; kanal yolları Vertucci (1984) tanımlarından çizilmiştir.")

# ---------------------------------------------------------------- 1.3 Apikal bölge
pg = "1.3"
aps = []
WA = 52
for k in ("11", "43", "34"):
    s3, a3, _ = plate(f"t{k}_apex", f"c1_{k}_apex.jpg", WA, crop=False)
    px_mm = s3[0] / 4.6
    lb = [("Anatomik apeks", a3["apex"], "R"), ("Majör foramen", a3["foramen"], "L")]
    aps.append(fig(f"c1_{k}_apex.jpg", s3, lb, WA, "MCT",
                   f"<b>{SPN[k]}</b><br/>foramen–apeks: {fmt(fa_dist(k), 2)} mm (bu örnekte)", 7.4,
                   extra=scalebar(s3[0], s3[1], px_mm, 1, WA) + letters(a3, s3[0], WA, [("-x", "D"), ("+x", "M")])))
lic("1.3-A", pg, "MCT", "c1_11/43/34_apex.jpg", "Melbourne Dental School mikro-BT modelleri (11, 43, 34), CC BY 4.0", "CC BY 4.0", "yeniden render")


def apsvg():
    return """<svg viewBox="0 0 300 300" class="sem">
 <path d="M60,0 C60,120 80,230 150,292 C220,230 240,120 240,0 Z" fill="#c9a46a"/>
 <path d="M72,0 C72,118 92,222 150,280 C208,222 228,118 228,0 Z" fill="#e9cf9e"/>
 <path d="M128,0 C130,90 140,170 146,218 C148,230 150,236 156,250 C162,262 170,272 178,282 L196,276 C188,262 180,250 176,238 C172,226 168,214 166,200 C162,160 168,90 172,0 Z" fill="#b3121b"/>
 <line x1="146" y1="218" x2="166" y2="212" stroke="#14283d" stroke-width="2"/>
 <circle cx="150" cy="292" r="4" fill="#14283d"/>
 <line x1="178" y1="282" x2="196" y2="276" stroke="#14283d" stroke-width="2"/>
 <text x="250" y="205" class="vn">Apikal daralma</text><line x1="168" y1="212" x2="248" y2="202" class="ldl"/>
 <text x="250" y="232" class="vc">(minör çap)</text>
 <text x="210" y="298" class="vn">Majör foramen</text><line x1="196" y1="280" x2="214" y2="290" class="ldl"/>
 <text x="6" y="298" class="vn">Anatomik apeks</text><line x1="146" y1="292" x2="108" y2="292" class="ldl"/>
 <text x="6" y="150" class="vn">Sement</text><line x1="64" y1="150" x2="50" y2="150" class="ldl"/>
 <text x="250" y="80" class="vn">Dentin</text><line x1="210" y1="80" x2="246" y2="78" class="ldl"/>
</svg>"""


licensed("ji2017_PMC5708093_fig4.gif", "c1_ji_fig4.jpg", 39.5)
f_ji4 = fig("c1_ji_fig4.jpg", Image.open(os.path.join(FIG, "c1_ji_fig4.jpg")).size, [], 40, "KLN",
            "<b>C</b> Apikal delta: şeffaflaştırılmış gerçek diş (a) ve KIBT (b, c). " + kln_cred(JI, "4", "değiştirilmedi"), dark=False)
lic("1.3-C", pg, "KLN", "ji2017_PMC5708093_fig4.gif", kln_cred(JI, "4", "değiştirilmedi"), "CC BY 4.0", "yok")
body = f"""
<div class="intro">Kanal apekse yaklaştıkça önce daralır (<b>apikal daralma</b>, minör çap), sonra huni gibi açılarak <b>majör
foramende</b> kök yüzeyine çıkar. Foramen çoğu kökte anatomik apeksin tam tepesinde değil, yan yüzündedir{cite(KUT, VER13)}.
Aşağıdaki üç gerçek örnekte bu sapma ölçülmüştür.</div>
<div class="gh"><b>A</b> Apikal 4 mm, kanal boyunca kesit (labialden bakış) — normal anatomi ve varyasyon</div>
<div class="row r3">{''.join(aps)}</div>
<div class="g13">
 <div class="col"><div class="gh"><b>B</b> Apikal bölgenin yapısı {badge('SEM')}</div><div class="semw sm">{apsvg()}</div></div>
 <div class="col">
  <table class="tb"><tr><th>Ölçüt</th><th>Değer</th><th>Kaynak</th></tr>
   <tr><td>Foramenin apeksten uzaklığı</td><td>ortalama ≈ 0,5 mm (genç) – 0,6 mm (yaşlı)</td><td>Kuttler 1955{cite(KUT)}</td></tr>
   <tr><td>Daralma ile foramen arası</td><td>≈ 0,5–0,7 mm; yaşla artar (sement birikimi)</td><td>Kuttler 1955{cite(KUT)}</td></tr>
   <tr><td>Mandibular kanin: foramen–apeks</td><td>0,27 ± 0,25 mm (mikro-BT, n = 100)</td><td>Versiani ve ark. 2013{cite(VER13)}</td></tr>
   <tr><td>Periapikal periodontitiste daralma</td><td>daralma–apeks mesafesi kısalır; “açılan” form sıklaşır (%65,6)</td><td>Zhang ve ark. 2022{cite(ZCC)}</td></tr>
  </table>
  <div class="tip"><div class="tt">Klinik sonuç</div>Radyografik apeks foramenin yerini göstermez: foramen yanda olduğunda alet radyografide
  “kısa” görünürken foramenden çıkmış olabilir. Çalışma boyu elektronik apeks bulucuyla belirlenir ve preparasyon–dolum foramenin
  hemen kısasında bitirilir; histolojik olarak en iyi iyileşme daralma düzeyinde biten tedavilerde görülmüştür{cite(RIC)} (Bölüm 6).</div>
 </div>
 <div>{f_ji4}</div></div>"""
page("BÖLÜM 1 · KÖK KANAL ANATOMİSİ", "1.3", "Apikal bölge: apikal daralma, foramen, apikal delta", body,
     "A’daki foramen–apeks uzaklıkları üç örnekten ölçülmüştür (foramen: kanal merkez hattının kök yüzeyini kestiği nokta); "
     "genelleme için tablodaki kaynaklı değerler kullanılmalıdır.")


# ---------------------------------------------------------------- tooth pages 1.4 – 1.6
def tooth_page(k, sec, title, intro, data_rows, clinical, kln=None, kln_side_txt="", note=""):
    pg = sec
    j = SPJ[k]
    WG = 40
    sg, ag, _ = plate(f"t{k}_ghostL", f"c1_{k}_gL.jpg", WG, passes=[f"t{k}_ghostL_t", f"t{k}_ghostL_p"])
    sp, ap, _ = plate(f"t{k}_ghostP", f"c1_{k}_gP.jpg", WG, passes=[f"t{k}_ghostP_t", f"t{k}_ghostP_p"])
    smd, amd, _ = plate(f"t{k}_md", f"c1_{k}_md.jpg", WG)
    sbl, abl, _ = plate(f"t{k}_bl", f"c1_{k}_blS.jpg", WG)
    fg = [fig(f"c1_{k}_gL.jpg", sg, [("Pulpa odası", ag["chamber"], "L"), ("Foramen", ag["foramen"], "R")], WG, "MCT",
              "<b>A</b> Labialden: kanal sistemi (diş yarı saydam)", 9.5),
          fig(f"c1_{k}_gP.jpg", sp, [("Kanal", ap["mid"], "R")], WG, "MCT", "<b>B</b> Mezyalden", 9.5),
          fig(f"c1_{k}_md.jpg", smd, [("Boynuz", amd["horn"], "L"), ("MSS", amd["cej"], "R")], WG, "MCT",
              "<b>C</b> Mezyo-distal kesit", 9.5, extra=letters(amd, smd[0], WG, [("-x", "D"), ("+x", "M")])),
          fig(f"c1_{k}_blS.jpg", sbl, [("Kanal", abl["canal"], "L")], WG, "MCT", "<b>D</b> Labio-lingual kesit", 9.5,
              extra=letters(abl, sbl[0], WG, [("-y", "L"), ("+y", "Li")]))]
    lic(f"{sec}-A–D", pg, "MCT", f"c1_{k}_gL/gP/md/bl.jpg", mct_cred(k), "CC BY 4.0", "yeniden render")
    xs = []
    for i, t in enumerate(("Servikal", "Orta", "Apikal"), 1):
        s2, a2, j2 = plate(f"t{k}_xs{i}", f"c1_{k}_xs{i}.jpg", 22)
        d = j2.get("canal_mm")
        xs.append(fig(f"c1_{k}_xs{i}.jpg", s2, [], 22, "MCT", f"<b>{t}</b>" + (f"<br/>{fmt(d[0], 2)} × {fmt(d[1], 2)} mm" if d else ""),
                      extra=letters(a2, s2[0], 22, [("lingual", "Li"), ("mesial", "M")])))
    im = Image.open(os.path.join(R, f"t{k}_drr.png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    WD = 27
    sd = write(bg.convert("RGB"), f"c1_{k}_drr.jpg", WD)
    f_drr = fig(f"c1_{k}_drr.jpg", sd, [], WD, "SIM", "<b>F</b> Sanal periapikal radyografi (aynı örnekten hesaplandı)",
                extra=scalebar(sd[0], sd[1], 48, 5, WD, pos=(0.12, 0.06)), dark=False)
    lic(f"{sec}-F", pg, "SIM", f"c1_{k}_drr.jpg", "Simülasyon: " + mct_cred(k), "CC BY 4.0 (kaynak model)", "hesaplandı")
    kl = ""
    if kln:
        fn, box, wmm, figno, doi, cap = kln
        s4 = licensed(fn, f"c1_{k}_kln.jpg", wmm, box)
        kl = fig(f"c1_{k}_kln.jpg", s4, [], wmm, "KLN", f"<b>G</b> {cap} " + kln_cred(doi, figno, "kırpıldı" if box else "değiştirilmedi"), dark=False)
        lic(f"{sec}-G", pg, "KLN", fn, kln_cred(doi, figno, "kırpıldı" if box else "değiştirilmedi"), "CC BY 4.0", "kırpma" if box else "yok")
    body = f"""
<div class="intro">{intro}</div>
<div class="g4"><div class="row">{''.join(fg)}</div></div>
<div class="g4b">
 <div class="col"><div class="gh"><b>E</b> Kök kesitleri (kesici kenardan)</div><div class="row">{''.join(xs)}</div>
  <div class="stats s3">
   <div class="stat"><span class="num">{fmt(j['canal_length'])}</span><span>mm kanal<br/><span class="src">bu örnekte</span></span></div>
   <div class="stat"><span class="num">{fmt(j['pulp_mm3'])}</span><span>mm³ pulpa<br/><span class="src">bu örnekte</span></span></div>
   <div class="stat"><span class="num">{fmt(fa_dist(k), 2)}</span><span>mm foramen–apeks<br/><span class="src">bu örnekte</span></span></div>
  </div>
  <table class="tb"><tr><th>Bulgu</th><th>Sıklık / değer</th><th>Kaynak</th></tr>{data_rows}</table>
 </div>
 <div>{f_drr}</div>
 <div class="col">{kl}{kln_side_txt}</div>
</div>
<div class="tip"><div class="tt">Klinik sonuç</div>{clinical}</div>"""
    page("BÖLÜM 1 · KÖK KANAL ANATOMİSİ", sec, title, body, (note + " " if note else "") + mct_cred(k))


r = lambda a, b, c: f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>"  # noqa: E731

tooth_page("11", "1.4", "Maksiller anterior dişler: santral kesici",
           f"Maksiller santral kesicide tek kök ve tek kanal kuraldır (Vertucci tip I){cite(V)}. Kanal servikalde labio-lingual yönde geniş ve ovaldir; "
           "pulpa odası kesici kenara doğru mezyal ve distal iki boynuzla uzanır. Gerçek bir örnekte dört yönden ve kesitlerle:",
           r("Vertucci tip I (tek kanal)", "%100 (n = 100)", f"Vertucci 1984{cite(V)}")
           + r("Kanal kesiti", "servikalde oval, apikalde yuvarlak", "bu örnek (E)")
           + r("Ortalama diş boyu", "23,5 mm", "Wheeler’s Dental Anatomy (ders kitabı)"),
           "Giriş kavitesi palatinalde, kesici kenara yakın başlatılır ve lingual omuz (kıvrım) kaldırılır; aksi halde alet labial duvara sürtünür ve "
           "kanalın labial–palatinal genişliği temizlenemez. Pulpa boynuzlarında kalan doku kronda renklenme yapar: kavite boynuzları içine "
           "alacak kadar insizal’e genişletilmelidir.",
           note="Radyografi (F) gerçek hasta görüntüsü değildir: aynı mikro-BT örneğinden dokuların X-ışını soğurması ile hesaplanmıştır.")

tooth_page("43", "1.5", "Mandibular anterior dişler ve ikinci kanal",
           f"Mandibular kanin ve kesicilerde kök mezyo-distal yönde dar, labio-lingual yönde geniştir. Bu yassı kökte kanal ikiye ayrılabilir: "
           f"Vertucci’ye göre mandibular kesicilerin yaklaşık dörtte biri ikinci (lingual) kanal taşır{cite(V)}. Normal anatomi gerçek bir kaninde (A–F), "
           "varyasyon gerçek kesici mikro-BT görüntülerinde (G):",
           r("Mand. santral kesici, ≥ 2 kanal", "%30 (tip II 5, III 22, IV 3)", f"Vertucci 1984{cite(V)}")
           + r("Mand. kesici, çift kanal (mikro-BT)", "santral %15,1 · lateral %30,2; en sık tip III", f"Tang ve ark. 2023{cite(TANG)}")
           + r("Mand. kanin, kanal 1 mm kısada", "çap 0,43 × 0,31 mm (ort.)", f"Versiani ve ark. 2013{cite(VER13)}"),
           "Ortoradyal radyografide labial ve lingual kanal üst üste düşer; ikinci kanal ancak 20–30° açılı çekim ya da KIBT ile ayrılır. "
           "Giriş kavitesi lingual omuzu kaldıracak ve gerekirse kesici kenara uzanacak şekilde açılmazsa lingual kanal atlanır; atlanan kanal "
           "tedavi başarısızlığının önde gelen nedenlerindendir.",
           kln=("tang2023_PMC9996864_fig3.png", None, 60, "3", TANG,
                "Mandibular kesicilerde gerçek mikro-BT konfigürasyonları: A tip 1–1, B tip 1–1 + apikal yan kanal, C–E çift kanallı tipler."),
           note="Bu kanin örneğinde tek kanal vardır (Vertucci I); varyasyonlar G’de gösterilmiştir.")

tooth_page("34", "1.6", "Premolarlar: dallanan kanallar",
           f"Mandibular birinci premolar dışarıdan tek köklü ve sade görünür, ama kanal apikal üçlüde dallanabilir. Literatürde dişlerin %75,8’inde tek kanal, "
           f"%24,2’sinde iki ya da daha fazla kanal bildirilmiştir{cite(CLE07)}. Gerçek örnekte normal tek kanal (A–F) ve beş kanallı bir olgu (G):",
           r("Tek kök", "≈ %98", f"Cleghorn ve ark. 2007{cite(CLE07)}")
           + r("Tek kanal / ≥ 2 kanal", "%75,8 / %24,2", f"Cleghorn ve ark. 2007{cite(CLE07)}")
           + r("≥ 2 apikal foramen", "%21,1", f"Cleghorn ve ark. 2007{cite(CLE07)}")
           + r("Vertucci tip V (1–2)", "≈ %24", f"Vertucci 1984{cite(V)}"),
           "Kanal ağzında tek kanal görülse bile, alet apikal üçlüde bir duvara “takılıyor” ya da radyografide kanal birden kayboluyorsa (ani daralma) "
           "dallanma düşünülmelidir. Lingual dal genellikle bukkal kanaldan keskin bir açıyla ayrılır: önceden eğilmiş küçük el aletiyle aranır, "
           "KIBT ile doğrulanır.",
           kln=("zhang2020_PMC7488035_fig3.png", None, 60, "3", ZHA,
                "Beş kanallı mandibular birinci premolar: dolum sonrası KIBT’den 3B rekonstrüksiyon (gri diş, kırmızı kanallar), farklı açılar ve kesit."))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3_pages.py")).read())  # 1.7–1.9
B2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b2_pages.py")).read().split("#@@PART2")
exec(B2[0])  # Chapter 1 clinical pearls

# ================================================================ chapter references + licence archive
items = []
for i, d in enumerate(USED, 1):
    rr = REFS[d]
    au = ", ".join(rr["authors"][:6]) + (", ve ark." if len(rr["authors"]) > 6 else "")
    items.append(f'<li><span class="rn">{i}</span>{H.escape(au)}. {H.escape(rr["title"])} <i>{rr["journal"]}</i> {rr["year"]};{rr["volume"]}'
                 f'{"(" + rr["issue"] + ")" if rr["issue"] else ""}:{rr["pages"]}. <a href="https://doi.org/{d}">doi:{d}</a> · PMID {rr["pmid"]}</li>')
items.append('<li><span class="rn">–</span>Nelson SJ. <i>Wheeler’s Dental Anatomy, Physiology and Occlusion</i>. Elsevier (ders kitabı; ortalama diş boyları için).</li>')
page("BÖLÜM 1 · KAYNAKÇA", "", "Bölüm 1 kaynakçası",
     f'<ol class="refs">{"".join(items)}</ol><div class="note">Tüm DOI’ler PubMed kayıtlarıyla eşleştirilerek doğrulanmıştır '
     f'({REFS[V]["verified"].split(" ")[1]}). Bağlantılar PDF’te tıklanabilir.</div>')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b4_pages.py")).read())  # Chapter 2 + its references
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b5_pages.py")).read())  # Chapter 5 + its references
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b6_pages.py")).read())  # Chapter 9 + its references
exec(B2[1])  # Chapter 23.1 manual loop technique + its references
rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{badge(c)}</td><td>{H.escape(e)}</td><td>{f}</td><td>{g}</td></tr>" for a, b, c, dd, e, f, g in LICLOG)
page("EK A · LİSANS ARŞİVİ", "Ek A", "Lisans arşivi: Bölüm 1, 2, 5, 9 ve 23.1",
     f'<table class="tb lic"><tr><th>Görsel</th><th>Sayfa</th><th>Tür</th><th>Kaynak ve atıf</th><th>Lisans</th><th>Değişiklik</th></tr>{rows}</table>'
     '<div class="note"><b>Lisans doğrulaması</b> Her KLN görselinin lisansı makalenin PubMed Central OAI kaydındaki &lt;license&gt; öğesinden '
     'okunmuştur; yalnızca ticari kullanıma izin veren CC BY 4.0 kabul edilmiştir. NC (ticari olmayan) veya ND (türetilemez) lisanslı görseller '
     'kullanılmamıştır. Mikro-BT modelleri Melbourne Dental School tarafından Sketchfab’de CC BY 4.0 ile yayımlanmıştır. Dosyalar ve '
     'ayrıntılı kayıt: <i>sources/licensed/ATTRIBUTION.md</i>.</div>')

# example strip on the how-to-use page (same figures as in the chapter)
ex = [("c1_11_gL.jpg", "MCT", "Gerçek örnek: 3B kanal sistemi (1.4)", True), ("c1_11_drr.jpg", "SIM", "Simülasyon: aynı örnekten sanal radyografi (1.4)", False),
      ("c1_43_kln.jpg", "KLN", "Lisanslı gerçek görüntü: mikro-BT, Tang ve ark. 2023 (1.5)", False), (None, "SEM", "Özgün şema: Vertucci tipleri (1.2)", False)]
cells = []
for fn, code, cap, dk in ex:
    inner = f'<img src="../figures/ch1/{fn}"/>' if fn else f'<div class="semx">{vsvg()}</div>'
    cells.append(f'<figure class="f"><div class="im{"" if dk else " wt"}">{inner}{badge(code)}</div><figcaption>{cap}</figcaption></figure>')
for i, pgx in enumerate(pages):
    if "<!--EXS-->" in pgx:
        pages[i] = pgx.replace('<div class="howr">', f'<div class="gh"><b>Örnekler</b> Bu bölümden, her türden birer görsel</div><div class="exs">{"".join(cells)}</div><div class="howr" style="margin-top:4mm">')

# ================================================================ HTML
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
header{display:flex;align-items:baseline;gap:3.5mm;margin:2.2mm 0 2.4mm}
.ch{font-family:Play;font-size:24pt;color:#a8312a;line-height:1}
h1{font-family:Play;font-size:15.5pt;color:#14283d;line-height:1.1}
.f{position:relative;margin:0}
.im{position:relative;width:100%;background:#101215;border-radius:1.6mm;overflow:hidden}
.im.wt{background:#fff;border:.2mm solid #d6dbe1}
.im img,.im svg{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.dk .lb{font-family:Inter;font-weight:500;fill:#fff;paint-order:stroke;stroke:rgba(10,12,15,.85);stroke-width:4px}
.dk .ld{stroke:#f1f3f5;stroke-width:1.5;opacity:.9}
.dk .dot{fill:#fff;stroke:#111;stroke-width:1.2}
.lt .lb{font-family:Inter;font-weight:500;fill:#14283d;paint-order:stroke;stroke:#fff;stroke-width:4px}
.lt .ld{stroke:#14283d;stroke-width:1.5} .lt .dot{fill:#14283d;stroke:#fff;stroke-width:1.2}
.sbt{font-family:Inter;font-weight:500}
.ori{font-family:Inter;font-weight:700;fill:#f2b84b}
.bd{position:absolute;right:1.2mm;top:1.2mm;font-weight:700;font-size:5.6pt;letter-spacing:.08em;padding:.3mm 1.1mm;border-radius:.8mm;color:#fff;z-index:2}
.tsv .bd{position:static;margin-left:.8mm;font-size:5.2pt}
.hb .bd,.gh .bd{position:static;font-size:7pt;padding:.6mm 1.6mm}
.b-mct{background:#14283d} .b-sim{background:#7b4fd0} .b-kln{background:#8a6a2f} .b-sem{background:#2f7a5b}
figcaption{font-size:6.9pt;color:#46515e;margin-top:1mm}
figcaption b,.gh b{color:#a8312a;font-weight:700}
.gh{font-size:7.2pt;color:#46515e;margin-bottom:1mm}
.intro{font-size:8.4pt;color:#24303d;margin-bottom:2.6mm;max-width:186mm}
.col{display:flex;flex-direction:column;gap:2.2mm}
.row{display:flex;gap:2.2mm;align-items:flex-end}
.row .f{flex:1}
.g11{display:grid;grid-template-columns:92mm 1fr;gap:5mm;flex:1;min-height:0}
.g11 .row .f figcaption{text-align:center}
.stats{display:flex;gap:4mm} .stat{display:flex;gap:2mm;align-items:center;font-size:7.2pt}
.num{font-family:Play;font-size:21pt;color:#a8312a;font-weight:700;line-height:1}
.src{color:#8b96a3;font-size:6.4pt}
.terms{font-size:7.3pt;display:flex;flex-direction:column;gap:.9mm} .terms b{color:#14283d}
.tip{border-left:1mm solid #a8312a;background:#f8efee;padding:2mm 2.6mm;border-radius:0 1.4mm 1.4mm 0;font-size:7.5pt}
.tt{font-weight:700;color:#a8312a;font-size:6.8pt;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.6mm}
.note{font-size:7.3pt;background:#f2f4f7;border-radius:1.2mm;padding:1.8mm 2.4mm} .note b{color:#a8312a}
.semw{background:#fbfaf7;border:.2mm solid #e4ddd0;border-radius:1.6mm;padding:2mm;margin-bottom:2.6mm}
.semw.sm{margin:0}
.sem{width:100%;height:auto;display:block}
.sem .vn{font-family:Inter;font-weight:700;font-size:15px;fill:#14283d} .sem .vc{font-family:Inter;font-size:13px;fill:#6a7480}
.sem .ldl{stroke:#14283d;stroke-width:1.2}
.g12{display:grid;grid-template-columns:1fr 40mm;gap:5mm;align-items:start}
.g13{display:grid;grid-template-columns:52mm 1fr 40mm;gap:4mm;align-items:start;margin-top:2.6mm}
.r3 .f figcaption{text-align:center}
.tb{border-collapse:collapse;font-size:7.1pt;width:100%} .tb th{text-align:left;color:#8a6a2f;font-weight:700;border-bottom:.3mm solid #d9cdb4;padding:.8mm 1mm}
.tb td{border-bottom:.2mm solid #e6e9ed;padding:.8mm 1mm;vertical-align:top}
.code{font-family:Inter;font-weight:700;color:#14283d;white-space:nowrap}
.ct{color:#a8312a;font-weight:500;font-size:.75em}
.g4 .row{align-items:flex-start} .g4 .f figcaption{text-align:center}
.g4b{display:grid;grid-template-columns:1fr 27mm 60mm;gap:4mm;margin:2.6mm 0;align-items:start}
.stats.s3{gap:3mm} .stats.s3 .num{font-size:17pt}
.g4b .row .f figcaption{text-align:center}
footer{margin-top:auto;border-top:.25mm solid #d6dbe1;padding-top:1.6mm;font-size:6.2pt;color:#4f5b68;display:flex;flex-direction:column;gap:.8mm}
.meta{color:#808b97}
.foot{display:flex;justify-content:space-between;color:#8a6a2f;font-weight:500;letter-spacing:.04em;margin-top:.6mm}
.pn{font-weight:700}
.title{padding:0;justify-content:center;align-items:flex-start;background:#101215;color:#fff}
.title .tband{position:absolute;left:0;top:0;bottom:0;width:14mm;background:#a8312a}
.tt1{font-family:Play;font-size:40pt;margin-left:30mm;line-height:1.05;color:#fff}
.tt2{font-family:Play;font-size:16pt;margin:5mm 0 0 30mm;color:#f2b84b;max-width:150mm}
.tau{margin:26mm 0 0 30mm;font-size:12pt;font-weight:500;line-height:1.6}
.tdraft{margin:8mm 0 0 30mm;font-size:8.5pt;letter-spacing:.12em;text-transform:uppercase;color:#c9b48a}
.tnote{position:absolute;bottom:16mm;left:30mm;right:18mm;font-size:7.6pt;color:#aab3bd;line-height:1.5}
.toc{columns:1;font-size:8pt}
.tc{display:flex;gap:3mm;margin:2.4mm 0 .8mm;font-weight:700;color:#14283d;font-size:9.2pt;border-bottom:.2mm solid #e4ddd0;padding-bottom:.6mm}
.tcn{font-family:Play;color:#a8312a;width:8mm}
.ts{display:flex;gap:3mm;margin:.45mm 0;align-items:center} .tsn{width:8mm;color:#8a6a2f;font-weight:500}
.tst{flex:1} .tsv{white-space:nowrap}
.how{display:flex;flex-direction:column;gap:3mm;margin-bottom:4mm}
.hw{display:grid;grid-template-columns:16mm 1fr;gap:3mm;align-items:start;font-size:8.2pt}
.hw b{color:#14283d} .hw b.t{display:block;margin-bottom:.6mm} .red{color:#a8312a;font-weight:700}
.howr{display:grid;grid-template-columns:1fr 1fr;gap:3mm}
.refs{list-style:none;font-size:7.6pt;display:flex;flex-direction:column;gap:1.6mm;margin-bottom:4mm}
.refs li{display:flex;gap:2mm;display:block;padding-left:7mm;text-indent:-7mm} .rn{display:inline-block;width:7mm;text-indent:0;color:#a8312a;font-weight:700}
.refs a{color:#2756a8;text-decoration:none}
.tb.lic{font-size:6.5pt;margin-bottom:3mm} .tb .bd{position:static}
.g11 > div:first-child{display:flex;min-height:0} .g11 > div:first-child .f{display:flex;flex-direction:column;flex:1;min-height:0}
.g11 > div:first-child .im{flex:1;min-height:0;aspect-ratio:auto!important}
.g4 .im{height:88mm;aspect-ratio:auto!important}
.bd2{display:inline-block;font-weight:700;font-size:5.6pt;letter-spacing:.06em;padding:.3mm 1.1mm;border-radius:.8mm;color:#fff;margin:0 .6mm;vertical-align:middle}
.im .bd2{position:absolute;left:1.2mm;top:1.2mm;margin:0;z-index:2}
.b-3b{background:#3b5b7a} .b-lab{background:#c0392b} .b-vit{background:#4a6b2f} .b-ey{background:#1f7a4a} .b-eo{background:#b07a12} .b-ed{background:#a8312a}
.std{margin-bottom:3.4mm} .stdh{font-family:Play;font-size:11pt;color:#14283d;margin-bottom:1.4mm;border-bottom:.2mm solid #e4ddd0;padding-bottom:.6mm}
.evr{font-size:8pt;margin:1.1mm 0} .evr .bd2{margin-right:2mm;min-width:22mm;text-align:center}
.pt,.seq{display:grid;grid-template-columns:repeat(4,1fr);gap:1.6mm 3mm;font-size:8pt}
.seq{grid-template-columns:repeat(3,1fr)}
.pn2,.sq{display:inline-flex;width:4.6mm;height:4.6mm;border-radius:50%;background:#a8312a;color:#fff;font-weight:700;font-size:6.6pt;align-items:center;justify-content:center;margin-right:1.6mm;flex:none}
.sq{background:#14283d}
.pls{display:grid;grid-template-columns:1fr 1fr;gap:2.2mm 4mm}
.pl{background:#fbfaf7;border:.2mm solid #e4ddd0;border-radius:1.4mm;padding:1.8mm 2.4mm}
.pl:first-child{grid-column:1/3;background:#f8efee;border-color:#e6c9c6}
.plh{display:flex;align-items:center;font-weight:700;color:#14283d;font-size:8pt;margin-bottom:.8mm} .plh .bd2{margin-left:auto}
.plb{font-size:7.6pt;color:#24303d}
.labw{background:#fdf0ee;border:.3mm solid #c0392b;border-radius:1.2mm;padding:1.4mm 2.4mm;font-size:7.2pt;margin-bottom:2.4mm;color:#4a1f1a}
.labw b{color:#fff;background:#c0392b;padding:.2mm 1.2mm;border-radius:.6mm;margin-right:1.6mm;font-size:6.4pt;letter-spacing:.06em}
.g231{display:grid;grid-template-columns:118mm 1fr;gap:4mm;align-items:start}
.evbox{font-size:7.4pt;background:#f2f4f7;border-radius:1.2mm;padding:2mm 2.4mm;line-height:1.55}
.g3s{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;align-items:start}
.stp .stx{display:block;font-size:7.5pt;margin-top:1.2mm;color:#24303d}
.stp .stx .sq{float:left;margin-top:.2mm}
.stp.wide{margin-top:3mm}
.s10{display:grid;grid-template-columns:1fr 1fr;gap:1.6mm 3mm}
.t10{background:#f6f7f9;border-radius:1.4mm;padding:1.5mm 2mm;font-size:7.1pt;line-height:1.38}
.h10{font-weight:700;color:#14283d;font-size:7pt;margin-bottom:.5mm;display:flex;gap:1.4mm;align-items:center}
.n10{display:inline-flex;width:3.6mm;height:3.6mm;border-radius:50%;background:#14283d;color:#fff;font-size:6pt;align-items:center;justify-content:center;flex:none}
.g21{display:grid;grid-template-columns:1fr 66mm;gap:4mm;align-items:start}
.lvl .l1{color:#1f7a4a}.lvl .l2{color:#b07a12}.lvl .l3{color:#a8312a}
.rf{margin:1mm 0 1.4mm 4mm;padding:0}.rf li{margin:.4mm 0}
.case{border:.25mm solid #d9cbb2;border-radius:1.6mm;padding:2mm 2.4mm;margin-top:3mm;background:#fdfbf6}
.ch2{font-weight:700;color:#8a6a2f;font-size:6.8pt;letter-spacing:.1em;margin-bottom:1.4mm}
.cr{display:flex;gap:3mm;align-items:flex-start}.cr>.f{flex:none}.ctx{flex:1;font-size:7.3pt;line-height:1.4}
.seq6{display:grid;grid-template-columns:repeat(6,1fr);gap:2mm;margin:1mm 0 1mm}
.s6{background:#f1f4f7;border-radius:1.4mm;padding:1.6mm 1.8mm;font-size:6.9pt;line-height:1.3}
.sn{display:block;font-family:Play;font-weight:700;color:#a8312a;font-size:12pt;line-height:1;margin-bottom:.8mm}
.g2t{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:3mm;align-items:start}
.r5{display:grid;grid-template-columns:repeat(5,1fr);gap:2mm;align-items:start}
.ic{font-size:7.4pt;border-left:1mm solid #14283d;background:#f5f7fa;padding:1.6mm 2.2mm;border-radius:0 1.2mm 1.2mm 0}
.ic.st{border-color:#c0392b;background:#fdf0ee}
.g17{display:grid;grid-template-columns:52mm 1fr;gap:4mm;align-items:start;margin-bottom:2.4mm}
.g17b{display:grid;grid-template-columns:78mm 1fr;gap:4mm;align-items:start}
.g17c{display:grid;grid-template-columns:1fr 70mm;gap:4mm;align-items:start;margin-top:2.4mm}
.laws{font-size:7.3pt;padding-left:3.6mm;margin-bottom:2mm} .laws li{margin:.6mm 0} .laws b{color:#14283d}
.r3k{display:grid;grid-template-columns:98fr 80fr 70fr;gap:3mm;margin:2.4mm 0;align-items:start}
.evr .sq{flex:none} .col > .evr{display:flex;align-items:flex-start;gap:0}
.exs{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:4mm} .exs .im{height:62mm;aspect-ratio:auto!important} .semx{position:absolute;inset:2mm;display:flex;align-items:center} .semx svg{position:static;width:100%;height:auto}
"""
html = f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"/><title>{T.TITLE} — kümülatif taslak</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
open(os.path.join(BOOK, "build", "atlas_b6.html"), "w").write(html)
json.dump([dict(zip(("figure", "page", "type", "file", "source", "licence", "change"), x)) for x in LICLOG],
          open(os.path.join(BOOK, "build", "b6_licences.json"), "w"), ensure_ascii=False, indent=1)
for nm, mm, px, dpi in DPI:
    print(f"{nm:22s} {mm:6.1f} mm  {px:5d} px  {dpi:5.0f} dpi{'  LOW' if dpi < 300 else ''}")
print("pages", len(pages), "refs", len(USED))
