"""Bitirme tezi "Prekanseröz Lezyonlar": örnek sayfalar, sürüm 2 (lisanslı gerçek görseller + özgün şema).
Sürüm 1: ornek_sayfalar.py (yedek).
Önceki açıklama: 3 örnek sayfa (tez formatı, A4) + kapak.
python ornek_sayfalar.py <refs.json> <out.html>
Kaynaklar: PubMed ile doğrulanmış kayıtlar (refs.json). Grafiklerdeki tüm sayılar ilgili kaynağın özetinden alınmıştır.
"""
import html as H
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sema_karsinogenez import progression_svg  # noqa: E402

REFS = {r["pmid"]: r for r in json.load(open(sys.argv[1]))}
USED = []


def c(*pmids):
    """Vancouver numbered citation in order of first use"""
    n = []
    for p in pmids:
        assert p in REFS, p
        if p not in USED:
            USED.append(p)
        n.append(USED.index(p) + 1)
    n = sorted(n)
    return f'<sup class="ct">[{",".join(map(str, n))}]</sup>'


# PMIDs
WAR21, WAR07, KRA78, MUL22, PIM25, IOC20, RGP21, RGO21, MUR22, CAR23, MEL18 = (
    "33128420", "17944749", "280847", "35312982", "39314164", "31803979", "34009718", "33616234", "35407401", "36892803", "29738071")
WAL21, WAL21b, ADA_C, ADA_V, ADA_L, ADA_S, ROK24, ARD26, ARA26, P53, BUE21 = (
    "34282854", "34891214", "41781073", "41941357", "42227938", "42803738", "38217733", "42360612", "42493423", "35091134", "33392809")
SRI26, KUJ06, ODE21, MAH26, ZHA24 = "42947082", "16731030", "34418233", "41450095", "38816724"
IMG = "../gorseller/lisansli/"


# ----------------------------------------------------------------- charts (static print: no hover layer, direct labels)
INK, INK2, GRID, ACC = "#1b1f24", "#55606b", "#d5dbe1", "#8c2f39"


def mt_chart():
    """pooled malignant transformation proportion (%) with CI; one series → no legend"""
    rows = [  # label, point, lo, hi, source, CI note
        ("Proliferatif verrüköz lökoplaki", 43.87, 31.93, 56.13, "Ramos-García 2021 · 17 çalışma", "%95 GA"),
        ("Eritroplaki", 33.1, 13.6, 56.1, "Iocca 2020", "%99 GA"),
        ("Aktinik keilit", 14.0, None, None, "Carneiro 2023 · 13 çalışma", "GA bildirilmemiş"),
        ("Oral lökoplaki", 6.64, 5.21, 8.21, "Pimenta-Barros 2025 · 55 çalışma", "%95 GA"),
        ("Oral submüköz fibrozis", 6.0, 2.0, 10.0, "Murthy 2022", "%95 GA"),
        ("Oral likenoid lezyon", 3.8, 1.6, 7.0, "Iocca 2020", "%99 GA"),
        ("Oral liken planus", 1.4, 0.9, 1.9, "Iocca 2020", "%99 GA"),
    ]
    W, L, R, top, rh = 760, 210, 620, 26, 30
    x = lambda v: L + (R - L) * v / 60.0  # noqa: E731
    h = top + rh * len(rows) + 46
    g = []
    for t in range(0, 61, 10):
        g.append(f'<line x1="{x(t)}" y1="{top - 8}" x2="{x(t)}" y2="{top + rh * len(rows)}" stroke="{GRID}" stroke-width="1"/>'
                 f'<text x="{x(t)}" y="{top + rh * len(rows) + 16}" font-size="11" fill="{INK2}" text-anchor="middle">{t}</text>')
    g.append(f'<text x="{(L + R) / 2}" y="{h - 6}" font-size="11.5" fill="{INK2}" text-anchor="middle">havuzlanmış malign dönüşüm oranı (%)</text>')
    for i, (lab, p, lo, hi, src, ci) in enumerate(rows):
        y = top + rh * i + rh / 2
        g.append(f'<text x="{L - 10}" y="{y - 2}" font-size="12.5" fill="{INK}" text-anchor="end">{lab}</text>'
                 f'<text x="{L - 10}" y="{y + 12}" font-size="10" fill="{INK2}" text-anchor="end">{src}</text>')
        if lo is not None:
            g.append(f'<line x1="{x(lo)}" y1="{y}" x2="{x(hi)}" y2="{y}" stroke="{ACC}" stroke-width="2" stroke-linecap="round"/>')
        g.append(f'<circle cx="{x(p)}" cy="{y}" r="5" fill="{ACC}" stroke="#fff" stroke-width="2"/>'
                 f'<text x="{x(hi if hi else p) + 10}" y="{y + 4}" font-size="11.5" fill="{INK}">%{str(p).replace(".", ",")}'
                 f'<tspan fill="{INK2}" font-size="10"> · {ci}</tspan></text>')
    return f'<svg viewBox="0 0 {W} {h}" class="ch">{"".join(g)}</svg>'


def rr_chart():
    """risk factors for malignant transformation of oral leukoplakia, RR (95% CI), log scale"""
    rows = [("Homojen olmayan klinik tip", 4.23, 3.31, 5.39), ("Epitelyal displazi varlığı", 2.75, 2.26, 3.35),
            ("Dil lateral kenarı yerleşimi", 2.09, 1.48, 2.95), ("Büyük lezyon boyutu", 2.08, 1.45, 2.96), ("Sigara kullanımı", 1.64, 1.25, 2.15)]
    W, L, R, top, rh = 760, 210, 620, 16, 24
    lx = lambda v: L + (R - L) * (math.log(v) - math.log(0.8)) / (math.log(6) - math.log(0.8))  # noqa: E731
    h = top + rh * len(rows) + 42
    g = []
    for t in (1, 2, 3, 4, 5, 6):
        g.append(f'<line x1="{lx(t)}" y1="{top - 6}" x2="{lx(t)}" y2="{top + rh * len(rows)}" stroke="{GRID if t != 1 else INK2}" '
                 f'stroke-width="{1 if t != 1 else 1.4}" {"" if t != 1 else "stroke-dasharray=\"4 3\""}/>'
                 f'<text x="{lx(t)}" y="{top + rh * len(rows) + 15}" font-size="11" fill="{INK2}" text-anchor="middle">{t}</text>')
    g.append(f'<text x="{(L + R) / 2}" y="{h - 6}" font-size="11.5" fill="{INK2}" text-anchor="middle">göreli risk (RR, %95 GA; logaritmik ölçek; 1 = fark yok)</text>')
    for i, (lab, p, lo, hi) in enumerate(rows):
        y = top + rh * i + rh / 2
        g.append(f'<text x="{L - 10}" y="{y + 4}" font-size="12.5" fill="{INK}" text-anchor="end">{lab}</text>'
                 f'<line x1="{lx(lo)}" y1="{y}" x2="{lx(hi)}" y2="{y}" stroke="{ACC}" stroke-width="2" stroke-linecap="round"/>'
                 f'<rect x="{lx(p) - 5}" y="{y - 5}" width="10" height="10" fill="{ACC}" stroke="#fff" stroke-width="2"/>'
                 f'<text x="{lx(hi) + 10}" y="{y + 4}" font-size="11.5" fill="{INK}">{str(p).replace(".", ",")} '
                 f'<tspan fill="{INK2}" font-size="10">({str(lo).replace(".", ",")}–{str(hi).replace(".", ",")})</tspan></text>')
    return f'<svg viewBox="0 0 {W} {h}" class="ch">{"".join(g)}</svg>'


def algo_svg():
    """early-diagnosis / biopsy / referral decision algorithm (schematic, after the ADA 2026 good-practice statements)"""
    B = [  # key, x, y, w, h, text lines, kind
        ("a", 350, 16, 330, 44, ["Tüm erişkin hastalarda klinik oral muayene", "(ekstraoral + intraoral, sistematik)"], "n"),
        ("b", 350, 92, 330, 44, ["Mukozal anomali saptandı mı?"], "q"),
        ("c", 110, 168, 200, 44, ["Hayır: rutin kontrol", "ve risk danışmanlığı"], "ok"),
        ("d", 470, 168, 330, 52, ["Olası neden var mı? (travma, protez, keskin diş)", "Nedeni gider, 2–3 hafta sonra yeniden değerlendir"], "n"),
        ("e", 230, 256, 250, 44, ["Lezyon tamamen geriledi", "→ kayıt ve rutin takip"], "ok"),
        ("f", 560, 256, 300, 52, ["Lezyon sürüyor veya yüksek risk bulgusu*", "(kırmızı alan, ülser, endürasyon, fiksasyon)"], "w"),
        ("g", 560, 344, 300, 52, ["Biyopsi (insizyonel, en şüpheli bölgeden)", "veya ağız patolojisi / cerrahiye sevk"], "w"),
        ("h", 560, 432, 300, 52, ["Histopatoloji: displazi derecesi", "→ tedavi ve takip planı (bölüm 4.6)"], "n"),
    ]
    col = {"n": ("#ffffff", INK), "q": ("#f4f1ea", INK), "ok": ("#eef6f1", "#1f6b46"), "w": ("#fbefef", ACC)}
    pos = {k: (x, y, w, h) for k, x, y, w, h, _, _ in B}
    g = ['<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#55606b"/></marker></defs>']

    def arrow(a, b, lab=""):
        xa, ya, wa, ha = pos[a]
        xb, yb, wb, hb = pos[b]
        g.append(f'<line x1="{xa}" y1="{ya + ha}" x2="{xb}" y2="{yb - 2}" stroke="#55606b" stroke-width="1.4" marker-end="url(#ar)"/>')
        if lab:
            g.append(f'<text x="{(xa + xb) / 2 + (8 if xb >= xa else -8)}" y="{(ya + ha + yb) / 2 + 4}" font-size="11" fill="{INK2}" '
                     f'text-anchor="{"start" if xb >= xa else "end"}">{lab}</text>')
    for a, b, lab in (("a", "b", ""), ("b", "c", "hayır"), ("b", "d", "evet"), ("d", "e", "geriledi"), ("d", "f", "sürüyor"), ("f", "g", ""), ("g", "h", "")):
        arrow(a, b, lab)
    for k, x, y, w, h, lines, kind in B:
        bg, fg = col[kind]
        g.append(f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" stroke="{fg}" stroke-width="1.4"/>')
        for i, ln in enumerate(lines):
            g.append(f'<text x="{x}" y="{y + h / 2 + 4 + (i - (len(lines) - 1) / 2) * 15}" font-size="12" fill="{fg}" text-anchor="middle">{ln}</text>')
    return f'<svg viewBox="0 0 720 492" class="ch">{"".join(g)}</svg>'


# ----------------------------------------------------------------- pages
def page(no, body, head="PREKANSERÖZ LEZYONLAR"):
    return f'<section class="page"><div class="rh">{head}</div>{body}<div class="pn">{no}</div></section>'


cover = """<section class="page cover">
<div class="cv1">T.C.<br/>BOLU ABANT İZZET BAYSAL ÜNİVERSİTESİ<br/>DİŞ HEKİMLİĞİ FAKÜLTESİ<br/><span class="cvd">[Anabilim Dalı: danışman onayıyla belirlenecek]</span></div>
<div class="cvt">PREKANSERÖZ LEZYONLAR</div>
<div class="cv2">BİTİRME TEZİ</div>
<div class="cv3">Hazırlayan<br/><b>Muaz ALHOMSİ</b></div>
<div class="cv3">Danışman<br/><b>[Unvan, Ad SOYAD]</b></div>
<div class="cv5">Bilimsel katkı ve kaynak doğrulama<br/><b>Dt. Sidi Mohamed TALEB BOUHEMADİ</b></div>
<div class="cv4">BOLU – 2027</div>
<div class="cvn">Örnek kapak düzeni. Kesin biçim, fakültenin güncel Bitirme Tezi Usul ve Esasları ile tez yazım kılavuzuna göre uyarlanacaktır.</div>
</section>"""

# ---- page 1: terminology
p1 = f"""<h2>2. GENEL BİLGİLER</h2>
<h3>2.1. Prekanseröz Lezyon Kavramından “Oral Potansiyel Malign Bozukluk” Terminolojisine</h3>
<p>Ağız kanserinin önemli bir bölümü, klinik olarak saptanabilen ve kanser gelişme riski taşıyan mukozal değişikliklerden köken alır. Bu değişiklikleri tanımlamak için
uzun süre “prekanseröz lezyon” ve “prekanseröz durum” terimleri kullanılmıştır. Dünya Sağlık Örgütü’nün (DSÖ) 1978 yılında yayımlanan tanımlarında prekanseröz lezyon,
morfolojik olarak değişmiş ve kanser gelişme olasılığı normal karşılığından yüksek doku; prekanseröz durum ise kanser riskinde belirgin artışla birlikte giden genel
bir hâl olarak tarif edilmiştir{c(KRA78)}.</p>
<p>Zamanla bu ayrımın klinik uygulamada güç olduğu ve “prekanseröz” ifadesinin her lezyonun kansere dönüşeceği izlenimini verdiği vurgulanmıştır. DSÖ Ağız Kanseri
İşbirliği Merkezi’nin 2005 çalıştayında, tüm bu tabloların tek bir başlık altında <i>potentially malignant disorders</i> (potansiyel malign bozukluklar) olarak
adlandırılması önerilmiştir; çünkü bu terim, söz konusu bozuklukların tamamının kansere dönüşmeyeceğini açıkça ifade eder{c(WAR07)}. 2020 yılında aynı merkezin
düzenlediği uluslararası seminerde terim <b>oral potansiyel malign bozukluklar (OPMD)</b> olarak güncellenmiş, sınıflandırma ağırlıklı olarak klinik özelliklere
dayandırılmış ve listeye yeni antiteler eklenmiştir{c(WAR21)}. DSÖ Baş-Boyun Tümörleri Sınıflandırması’nın 2022’de yayımlanan 5. baskısında ise OPMD ve oral
epitelyal displazi ayrı başlıklar hâline getirilmiş; oral submüköz fibrozis ve HPV ile ilişkili displazi de ayrı bölümlerde ele alınmıştır{c(MUL22)}.</p>
<p>Bu tezde resmî başlık olarak “Prekanseröz Lezyonlar” kullanılmış, metin içinde ise güncel uluslararası terminolojiye uygun olarak OPMD terimi tercih edilmiştir.
Dünya genelinde OPMD prevalansı, klinik ve histopatolojik doğrulama içeren çalışmaların meta-analizinde %4,47 (%95 GA 2,43–7,08) olarak bildirilmiştir{c(MEL18)}.</p>
<div class="tcap"><b>Tablo 2.1.</b> DSÖ Ağız Kanseri İşbirliği Merkezi 2020 konsensüsüne göre oral potansiyel malign bozukluklar{c(WAR21)}</div>
<table class="tt"><tr><th>Kategori</th><th>Antiteler</th></tr>
<tr><td>OPMD olarak kabul edilenler</td><td>Lökoplaki · proliferatif verrüköz lökoplaki · eritroplaki · oral submüköz fibrozis · oral liken planus · aktinik keratoz (aktinik keilit) ·
ters sigara içicilerde damak lezyonları · oral lupus eritematozus · diskeratozis konjenita · <b>oral likenoid lezyon</b>* · <b>kronik graft-versus-host hastalığının oral bulguları</b>*</td></tr>
<tr><td>Kanıtı sınırlı olanlar</td><td>Epidermolizis bülloza (önceki listeden bu gruba alınmıştır)</td></tr>
<tr><td>Kanıt yetersiz, OPMD sayılmayanlar</td><td>Kronik hiperplastik kandidiyazis · oral ekzofitik verrüköz hiperplazi</td></tr></table>
<div class="tnote">* 2020 güncellemesinde listeye eklenen antiteler. Tablo, kaynağın özetinden ve sınıflandırma başlıklarından Türkçeye uyarlanmıştır.</div>"""


# ---- page: dysplasia grading (schematic + licensed real H&E + table)
p_od = f"""<h3>2.5. Oral Epitelyal Displazi ve Derecelendirme Sistemleri</h3>
<p>Oral epitelyal displazi (OED), epitelde mimari ve sitolojik değişikliklerle tanımlanan ve OPMD’lerde malign dönüşüm riskini değerlendirmede hâlâ temel laboratuvar
yöntemi olan histopatolojik bir tanıdır{c(ODE21)}. Geleneksel DSÖ sisteminde displazi, atipik değişikliklerin epitel kalınlığı içindeki yayılımına göre hafif, orta ve ağır
olarak derecelendirilir; tam kat değişiklik ve sağlam bazal membran karsinoma in situ (CIS) ile uyumludur. Bazal membranın aşılmasıyla tablo invaziv karsinoma dönüşür
(Şekil 2.3).</p>
<figure class="fg">{progression_svg()}<figcaption><b>Şekil 2.3.</b> Normal oral epitelden invaziv karsinoma ilerleyişin <b>şematik eğitim çizimi</b>. Displazi derecesinin, atipinin
epitel kalınlığındaki yayılımıyla ilişkisi gösterilmiştir. Koyu çizgi: bazal membran (BM); siyah çubuk: atipinin epitel kalınlığındaki yayılımı. Gerçek doku görüntüsü değildir; gerçek görüntüler için bkz. Şekil 2.4. Özgün çizim.</figcaption></figure>
<p>Derecelendirmenin en önemli sınırlılığı gözlemciler arası değişkenliktir. Kujan ve arkadaşlarının çalışmasında DSÖ sistemi için ağırlıksız kappa 0,22, önerilen ikili
(düşük / yüksek risk) sistem için 0,50 bulunmuş; ikili sistemin malign dönüşümü öngörmedeki duyarlılığı %85, özgüllüğü %80 olarak bildirilmiştir{c(KUJ06)}. Belirli
histolojik özelliklerin sayımına dayanan “altı nokta” modeli ise dört merkezli bağımsız doğrulamada en yüksek ayırt edicilik gücünü göstermiştir{c(MAH26)} (Tablo 2.2, Şekil 2.4).</p>
"""

grows = [
    ("DSÖ üç basamaklı (hafif / orta / ağır)", "Atipinin epitel kalınlığındaki yayılımı ve özellik sayısı",
     f"AUC 0,64 (NMA){c(SRI26)}; ağır / hafif OR 4,42; orta / hafif OR 2,66{c(SRI26)}", f"Orta displazide gözlemciler arası uyum düşük{c(KUJ06)}"),
    ("İkili sistem (düşük / yüksek risk)", "Mimari ve sitolojik özellik sayısı",
     f"Duy. %85, Özg. %80{c(KUJ06)}; AUC 0,68 (NMA){c(SRI26)}; yüksek / düşük OR 4,63{c(SRI26)}", f"Orta displaziyi ayrı bir risk grubu olarak göstermez{c(SRI26)}"),
    ("“Altı nokta” modeli", "Altı özgül histolojik özelliğin varlığı",
     f"AUROC 0,81 (WHO 0,71; ikili 0,68); 6 özellikte dönüşüm %50, 2–3 özellikte %14{c(MAH26)}", "102 olgu; daha geniş doğrulama gerekli"),
]
p_od2 = f"""<figure class="fg"><img class="ph" src="{IMG}mahmood2026_PMC13365013_fig1_histoloji.jpg" alt=""/>
<figcaption><b>Şekil 2.4.</b> Oral epitelyal displazide prognostik histolojik özellikler, H&amp;E: (A) bulböz rete uzantıları; (B) tabakalanma kaybı; (C) suprabazal mitoz (ok);
(D) epitelyal kohezyon kaybı; (E) hiperkromazi ve nükleer pleomorfizm. <span class="lic">Kaynak: Mahmood H ve ark. Oral Dis. 2026;32(5):1273-82, Şekil 1{c(MAH26)}.
CC BY 4.0 lisansıyla değiştirilmeden yeniden üretilmiştir. Gerçek histopatoloji görüntüsü.</span></figcaption></figure>
<div class="tcap"><b>Tablo 2.2.</b> Oral epitelyal displazi derecelendirme sistemlerinin karşılaştırılması</div>
<table class="tt sm"><tr><th>Sistem</th><th>Temel ölçüt</th><th>Prognostik performans</th><th>Sınırlılık</th></tr>
{"".join(f"<tr><td>{a}</td><td>{b}</td><td>{x}</td><td>{d}</td></tr>" for a, b, x, d in grows)}</table>
<div class="tnote">AUC/AUROC: eğri altında kalan alan; NMA: ağ meta-analizi (41 çalışma, 12.964 lezyon). Farklı çalışmaların AUC değerleri farklı örneklemlerden elde edildiği için
doğrudan karşılaştırılmamalıdır.</div>
<div class="crit"><b>Klinik yorum.</b> Ağ meta-analizi, orta displazinin hem düşük hem yüksek risk gruplarından farklı, riski ağır displaziye yakın ayrı bir prognostik grup
olduğunu göstermiştir; bu nedenle orta displazide daha yakın takip veya aktif tedavi düşünülebilir{c(SRI26)}. Tüm sistemler, gözlemciler arası değişkenlik nedeniyle mümkünse
ikinci bir patolog görüşüyle birlikte yorumlanmalıdır{c(ODE21)}.</div>"""

# ---- page: PVL clinico-pathological comparison with licensed real images
p_pvl = f"""<h3>2.8. Proliferatif Verrüköz Lökoplaki: Klinik ve Histopatolojik Karşılaştırma</h3>
<p>Proliferatif verrüköz lökoplaki (PVL), çok odaklı, ilerleyici ve tedaviye rağmen sıklıkla nüks eden bir lökoplaki alt tipidir. Sistematik derleme ve meta-analizde
havuzlanmış malign dönüşüm oranı %43,87 olarak bulunmuş ve PVL en yüksek dönüşüm riskine sahip OPMD olarak tanımlanmıştır{c(RGP21)}. 2013–2023 yıllarında izlenen 36
hastalık retrospektif bir kohortta en sık klinik form verrüköz form (%58,33), en sık yerleşim yeri dişeti (%44,44) olmuş; hasta başına ortalama 3,36 lezyon saptanmış ve
ortalama 47,5 aylık takipte hastaların %33,3’ünde ağız kanseri gelişmiştir{c(ZHA24)}.</p>
<figure class="fg"><div class="pair"><img class="ph" src="{IMG}zhang2024_PMC11138006_fig2_klinik.jpg" alt=""/><img class="ph" src="{IMG}zhang2024_PMC11138006_fig3_histoloji.jpg" alt=""/></div>
<figcaption><b>Şekil 2.7.</b> PVL’de klinik ve histopatolojik görünüm. <b>Sol, klinik:</b> (A) dil sağ lateral kenarında düzensiz yüzeyli geniş beyaz verrüköz lezyon; (B) sol yanak
mukozasında yaygın, fissürlü beyaz plak; (C) dişeti kenarı boyunca kalın beyaz lezyonlar; (D) üst dişetinde lokalize eritemli siğilsi beyaz lezyon. <b>Sağ, histopatoloji (H&amp;E):</b>
(A) displazisiz belirgin ortohiperkeratoz ve epitel kıvrımlanması (×200); (B) verrükopapiller mimari ve bant benzeri lenfohistiyositik infiltrat (×40); (C) keskin lateral sınırlı,
erken keratinizasyon gösteren epitel proliferasyonu (×200); (D) sitolojik atipili kalınlaşmış epitel (×80).
<span class="lic">Kaynak: Zhang C ve ark. BMC Oral Health. 2024;24:639, Şekil 2 ve 3{c(ZHA24)}. CC BY 4.0 lisansıyla değiştirilmeden yeniden üretilmiştir. Gerçek hasta ve
gerçek histopatoloji görüntüleridir; yayımlanmış makaleden alınmıştır.</span></figcaption></figure>
<p>Aynı kohortta ağrı, pürüzlülük veya yabancı cisim hissi şikâyeti, diyabet ve histolojik sitolojik atipi, malign dönüşüm riskinin daha yüksek olmasıyla ilişkili bulunmuştur{c(ZHA24)}.
Şekil 2.7’deki gibi başlangıçta displazi içermeyen hiperkeratotik lezyonların zamanla atipi kazanabilmesi, PVL’de tek biyopsiye güvenilmemesi ve uzun süreli, çok noktadan
örneklemeyi içeren takip yapılması gerektiğini düşündürmektedir. Tek merkezli ve küçük örneklemli bu çalışmanın bulguları, meta-analiz düzeyindeki kanıtla birlikte yorumlanmalıdır.</p>"""

# ---- page 2: malignant transformation
p2 = f"""<h3>2.12. Malign Dönüşüm Riski: Güncel Meta-Analizlerin Sentezi</h3>
<p>OPMD’ler, malign dönüşüm olasılığı bakımından homojen bir grup değildir. Iocca ve arkadaşlarının 92 çalışmayı kapsayan meta-analizinde tüm OPMD’ler için ortalama
dönüşüm oranı %7,9 bulunmuş; en yüksek oranlar proliferatif verrüköz lökoplaki ve eritroplakide, en düşük oran ise oral liken planusta gözlenmiştir{c(IOC20)}.
Oral lökoplakiye ilişkin en kapsamlı güncel meta-analiz 55 çalışmayı ve 41.231 hastayı içermekte olup havuzlanmış dönüşüm oranını %6,64 (%95 GA 5,21–8,21) olarak
bildirmiştir{c(PIM25)} (Şekil 2.8).</p>
<figure class="fg">{mt_chart()}<figcaption><b>Şekil 2.8.</b> OPMD alt tiplerinde havuzlanmış malign dönüşüm oranları. Değerler farklı meta-analizlerden alınmıştır
{c(RGP21, IOC20, CAR23, PIM25, MUR22)}; çalışma dönemleri, takip süreleri ve tanı ölçütleri farklı olduğundan oranlar doğrudan karşılaştırılmamalıdır. Özgün grafik.</figcaption></figure>
<p>Aynı meta-analizde dönüşümle anlamlı biçimde ilişkili risk etkenleri; homojen olmayan klinik tip, büyük lezyon boyutu, dilin lateral kenarı yerleşimi, sigara kullanımı
ve epitelyal displazi varlığı olarak belirlenmiştir{c(PIM25)} (Şekil 2.9). Oral liken planus ve ilişkili tablolarda ise sistematik derlemelerin sistematik derlemesinde kanser
oranları OLP için %0,44–2,28, oral likenoid lezyonlar için %1,88–3,80 aralığında bulunmuş, ancak derlemelerin çoğunun metodolojik kalitesi “kritik düzeyde düşük”
olarak değerlendirilmiştir{c(RGO21)}.</p>
<figure class="fg">{rr_chart()}<figcaption><b>Şekil 2.9.</b> Oral lökoplakide malign dönüşümle ilişkili risk etkenleri; göreli risk ve %95 güven aralığı{c(PIM25)}. Özgün grafik.</figcaption></figure>
<div class="crit"><b>Eleştirel değerlendirme.</b> Havuzlanmış oranlar, çoğunlukla retrospektif ve hastane temelli kohortlardan elde edilmiştir; tek bir hastanın bireysel riskini
göstermez. Bu nedenle tezde oranlar, yalnızca risk sınıflaması ve takip sıklığı kararlarına yardımcı göstergeler olarak yorumlanmaktadır.</div>"""

# ---- page 3: diagnostic adjuncts + algorithm
rows = [
    ("Vital boyama (toluidin mavisi)", f"Duy. 0,86 · Özg. 0,68{c(WAL21)}", f"Kullanılmaması önerilir (koşullu, çok düşük kesinlik){c(ADA_V)}", "Doğrulanmış, sınırlı yarar", "w"),
    ("Oral sitoloji (fırça)", f"Duy. 0,90 · Özg. 0,94{c(WAL21)}", f"Kullanılmaması önerilir; biyopsi mümkün değilse seçilmiş durumlar{c(ADA_C)}", "Doğrulanmış, sınırlı yarar", "w"),
    ("Işık temelli (otofloresans vb.)", f"Duy. 0,87 · Özg. 0,50{c(WAL21)}", f"Kullanılmaması önerilir (koşullu, çok düşük kesinlik){c(ADA_L)}", "Doğrulanmış, sınırlı yarar", "w"),
    ("Tükürük biyobelirteçleri", f"Uygun tanısal doğruluk çalışması yok{c(WAL21)}", f"Yalnızca araştırma ortamında{c(ADA_S)}", "Araştırma aşamasında", "r"),
    ("Yapay zekâ: klinik fotoğraf", f"Doğruluk %74–100; düşük yanlılık riski yalnız %7{c(ROK24)}", "Öneri yok", "Araştırma aşamasında", "r"),
    ("Yapay zekâ: dijital patoloji (displazi)", f"Kanıt kesinliği çok düşük; hasta düzeyinde doğrulama yetersiz{c(ARD26)}", "Öneri yok", "Araştırma aşamasında", "r"),
    ("p53 immünohistokimya", f"Dönüşüm riski RR 1,88 (1,39–2,56){c(P53)}", "Öneri yok", "Araştırma / yardımcı", "r"),
]
tr = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{d}</td><td><span class="st st-{k}">{s}</span></td></tr>' for a, b, d, s, k in rows)
p3 = f"""<h3>4.5. Yardımcı Tanı Yöntemleri ve Klinik Karar Süreci</h3>
<p>Klinik muayeneye eklenen yardımcı yöntemler, biyopsi gereksinimini belirlemek amacıyla geliştirilmiştir. Cochrane sistematik derlemesi, lezyonu olan hastalarda vital boyama,
sitoloji ve ışık temelli yöntemlerin tanısal doğruluğunu birleştirmiş; ancak yalnızca iki çalışmanın tüm alanlarda düşük yanlılık riski taşıdığını bildirmiştir{c(WAL21)}.
Amerikan Diş Hekimleri Birliği’nin (ADA) 2026 kanıta dayalı kılavuz serisi, tüm yardımcı yöntemlerde <b>biyopsinin kesin tanı için referans standart olmaya devam ettiğini</b>
vurgulamaktadır{c(ADA_C, ADA_V, ADA_L, ADA_S)}.</p>
<div class="tcap"><b>Tablo 4.3.</b> Yardımcı tanı yöntemlerinin kanıt düzeyi ve klinik durumu</div>
<table class="tt sm"><tr><th>Yöntem</th><th>Tanısal doğruluk (kaynak)</th><th>ADA 2026 kılavuzu</th><th>Durum</th></tr>{tr}</table>
<div class="tnote">Duy.: duyarlılık; Özg.: özgüllük. Cochrane değerleri ikinci basamakta, lezyonu olan hastalardan elde edilmiştir; tarama amaçlı kullanıma genellenemez.
“Araştırma aşamasında” olan yöntemler histopatolojik değerlendirmenin yerine geçmez.</div>
"""
p3b = f"""<h3>4.6. Erken Tanı, Biyopsi ve Uzman Sevki: Karar Algoritması</h3>
<p>Yardımcı yöntemlerin sınırlı ve büyük ölçüde araştırma düzeyinde olması, klinik kararın sistematik muayene ve zamanında biyopsiye dayanmasını gerektirir. ADA 2026
kılavuzları tüm erişkinlerde klinik oral muayeneyi ve süregelen mukozal anomalilerde biyopsi ya da sevki iyi uygulama önerisi olarak tanımlamaktadır{c(ADA_S, ADA_L)}.
Şekil 4.4, bu öneriler temel alınarak birinci basamak diş hekimi için hazırlanmıştır.</p>
<figure class="fg" style="margin-top:4mm">{algo_svg()}<figcaption><b>Şekil 4.4.</b> Erken tanı, biyopsi ve uzman sevki için karar algoritması. ADA 2026 kılavuzlarının iyi uygulama önerilerine (tüm erişkinlerde klinik muayene;
süregelen mukozal anomalide biyopsi veya sevk) dayanılarak hazırlanmıştır{c(ADA_S)}. * 2–3 haftalık yeniden değerlendirme süresi ve yüksek risk bulguları yaygın klinik uygulamayı
yansıtır (uzman görüşü). Özgün şema.</figcaption></figure>"""

# ---- references of the sample pages
items = []
for i, p in enumerate(USED, 1):
    r = REFS[p]
    au = ", ".join(r["authors"][:6]) + (", et al" if len(r["authors"]) > 6 else "")
    doi = f' doi:{r["doi"]}' if r["doi"] else ""
    items.append(f'<li><span>{i}.</span>{H.escape(au)}. {H.escape(r["title"].rstrip("."))}. {r["journal"]}. {r["year"]};{r["volume"]}'
                 f'{"(" + r["issue"] + ")" if r["issue"] else ""}{":" + r["pages"] if r["pages"] else ""}.{doi} PMID: {p}.</li>')
NOTE_R = ('<p class="tnote">Tüm kayıtlar PubMed üzerinden doğrulanmıştır (24.12.2026). Kaynak gösterimi Vancouver biçimindedir; '
          'fakülte kılavuzu farklı bir biçim gerektirirse dönüştürülecektir.</p>')
p4 = [('<h3>Örnek Sayfaların Kaynakları</h3>' if i == 0 else '') + f'<ol class="rf">{"".join(items[i:i + 11])}</ol>' for i in range(0, len(items), 11)]
p4[-1] += NOTE_R

CSS = """@page{size:A4;margin:0}
body{margin:0;font-family:"Times New Roman","Liberation Serif",serif;color:#1b1f24}
section.page{width:210mm;height:297mm;box-sizing:border-box;padding:25mm 25mm 22mm 30mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}
.rh{position:absolute;top:12mm;left:30mm;right:25mm;font-size:8.5pt;letter-spacing:.12em;color:#55606b;border-bottom:.3mm solid #c9ced4;padding-bottom:1.2mm;font-family:"Liberation Sans",sans-serif}
.pn{position:absolute;bottom:11mm;left:0;right:0;text-align:center;font-size:11pt}
h2{font-size:14pt;margin:0 0 4mm;letter-spacing:.02em}
h3{font-size:12pt;margin:0 0 3mm}
p{font-size:12pt;line-height:1.5;text-align:justify;margin:0 0 2.6mm;text-indent:10mm}
.ct{font-size:8pt;color:#8c2f39}
.tcap{font-size:11pt;margin:3mm 0 1.4mm}
table.tt{width:100%;border-collapse:collapse;font-size:10.5pt;line-height:1.3}
table.tt th{border-top:.45mm solid #1b1f24;border-bottom:.3mm solid #1b1f24;text-align:left;padding:1.4mm 1.6mm}
table.tt td{border-bottom:.2mm solid #c9ced4;padding:1.4mm 1.6mm;vertical-align:top}
table.tt tr:last-child td{border-bottom:.45mm solid #1b1f24}
table.tt td:first-child{width:34%}
table.sm{font-size:9.6pt} table.sm td:first-child{width:24%}
.tnote{font-size:9.5pt;color:#55606b;margin:1.2mm 0 3mm;line-height:1.35;text-indent:0;text-align:left}
figure.fg{margin:2mm 0 3mm}
.ch{width:100%;height:auto;display:block;font-family:"Liberation Sans",sans-serif}
img.ph{width:100%;display:block;border-radius:1mm}
.pair{display:flex;gap:2mm}.pair img{width:50%;height:auto}
.lic{color:#55606b}
figcaption{font-size:10pt;line-height:1.35;margin-top:1.2mm;color:#1b1f24}
.crit{font-size:10.5pt;line-height:1.4;border-left:.8mm solid #8c2f39;background:#faf6f6;padding:2mm 3mm;margin-top:2mm}
.st{font-family:"Liberation Sans",sans-serif;font-size:8pt;font-weight:700;padding:.4mm 1.4mm;border-radius:1mm;white-space:nowrap}
.st-w{background:#f3ecdc;color:#6b4e12} .st-r{background:#fbefef;color:#8c2f39}
ol.rf{list-style:none;padding:0;margin:0;font-size:10.5pt;line-height:1.35}
ol.rf li{display:flex;gap:2mm;margin-bottom:1.6mm} ol.rf li span{min-width:6mm}
.cover{text-align:center;padding-top:30mm}
.cv1{font-size:13pt;font-weight:700;line-height:1.6} .cvd{font-weight:400;font-size:11pt;color:#55606b}
.cvt{font-size:22pt;font-weight:700;margin-top:55mm;letter-spacing:.04em}
.cv2{font-size:14pt;margin-top:10mm;font-weight:700}
.cv3{font-size:12.5pt;margin-top:20mm;line-height:1.6}
.cv5{font-size:11pt;margin-top:12mm;line-height:1.6;color:#33393f}
.cv4{font-size:12.5pt;margin-top:22mm;font-weight:700}
.cvn{position:absolute;bottom:14mm;left:30mm;right:25mm;font-size:8.5pt;color:#8a929a;font-style:italic}
"""
out = f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Prekanseröz Lezyonlar · örnek sayfalar</title><style>{CSS}</style></head><body>' \
      + cover + page(5, p1) + page(9, p_od) + page(10, p_od2) + page(17, p_pvl) + page(27, p2) + page(58, p3) + page(59, p3b) + "".join(page("–", x) for x in p4) + "</body></html>"
open(sys.argv[2], "w").write(out)
print("refs", len(USED))
