# Batch-5 pages: Chapter 5 (access cavity and canal location), exec'd in build_b5.py after Chapter 2.
# Own reference list (USED saved and restored). Every clinical technique carries the 10-field standard block (std10).
C5D = os.environ.get("C5_DIR", os.path.join(R, "c5"))
KICK5 = "BÖLÜM 5 · GİRİŞ KAVİTESİ VE KANAL BULMA"
_CH5_BEFORE = list(USED)
USED.clear()
DEU, KAR, SIL, FUS = "10.1097/00004770-200406000-00003", "10.1016/j.joen.2015.12.026", "10.1007/s00784-017-2268-y", "10.1111/j.1600-9657.1996.tb00524.x"
KRU, CON, ZEH, MOR = "10.1186/s13005-020-00240-4", "10.1016/j.joen.2018.11.006", "10.1111/iej.12544", "10.1111/iej.13216"
PON, HIL, KRA = "10.1016/j.joen.2013.08.006", "10.1186/s12903-023-03436-7", "10.1111/edt.12235"
KRR, MCC, BUH, CLE = "10.1097/00004770-200401000-00002", "10.1111/j.1365-2591.2011.01963.x", "10.1097/00004770-200204000-00016", "10.1016/j.joen.2006.04.014"
STD10 = ["Problemin oluşma mekanizması", "Erken fark etme belirtileri", "Önleme", "Alet ve malzemeler", "Aşamalı görsel anlatım",
         "Doğru ve yanlış uygulama", "Sık yapılan hatalar", "Endikasyon, risk ve sevk", "Klinik vaka", "Kanıt ve sınırlılıkları"]


def std10(items, title="Standart klinik anlatım"):
    """the book's 10-field technique block; items: list of 10 html strings (None → 'bkz. görseller')"""
    cells = "".join(f'<div class="t10"><div class="h10"><span class="n10">{i}</span>{STD10[i - 1]}</div>{txt}</div>'
                    for i, txt in enumerate(items, 1))
    return f'<div class="gh" style="margin-top:2mm"><b>{title}</b></div><div class="s10">{cells}</div>'


def c5fig(name, wmm, labels, cap, letter, fs=7.6, code="3B", tags=()):
    sz, a, _ = vplate(C5D, name, f"{name}.jpg", wmm)
    lbs = [(t, a[k], sd) for t, k, sd in labels if k in a]
    return fig(f"{name}.jpg", sz, lbs, wmm, code, f"<b>{letter}</b> {cap}", fs, tags=tags)


def mm5(name):
    p = os.path.join(C5D, name + ".json")
    return json.load(open(p))["mm"] if os.path.exists(p) else {}


def f1(v):
    return f"{v:.1f}".replace(".", ",") if isinstance(v, (int, float)) else "–"


N1, N2, N3, K1, K2 = (mm5(k) for k in ("c5_n1", "c5_n2", "c5_n3", "c5_c1", "c5_c2"))
MCT5 = ("Diş: maksiller birinci molar (26), Melbourne Dental School mikro-BT modeli (Sketchfab: Ritasodontology), CC BY 4.0; "
        "kesit, frez ve render bu atlas için üretildi. Kalsifiye oda (D–E) simülasyondur.")


def depth_svg():
    """schematic molar section with the mean landmark distances of Deutsch & Musikant 2004 (maxillary molars), 1 mm = 26 px"""
    s, y0, X = 26, 30, 20
    yr, yf, yfu = y0 + 6.24 * s, y0 + 8.08 * s, y0 + 11.15 * s
    g = ['<defs><marker id="dA" markerWidth="9" markerHeight="9" refX="4.5" refY="4.5" orient="auto"><path d="M0,4.5 L9,0 L9,9 z" fill="#14283d"/></marker>'
         '<marker id="dB" markerWidth="9" markerHeight="9" refX="4.5" refY="4.5" orient="auto"><path d="M9,4.5 L0,0 L0,9 z" fill="#14283d"/></marker></defs>']
    L, Rx = X + 20, X + 300
    g.append(f'<path d="M{L},{y0 + 40} Q{L + 25},{y0 - 6} {L + 60},{y0} Q{L + 100},{y0 + 40} {L + 140},{y0 + 30} Q{L + 190},{y0 + 8} {L + 230},{y0 + 4} '
             f'Q{L + 262},{y0} {Rx - 2},{y0 + 40} L{Rx + 4},{y0 + 180} Q{Rx - 4},{yfu + 40} {Rx - 18},{yfu + 190} Q{Rx - 34},{yfu + 222} {Rx - 52},{yfu + 180} '
             f'Q{Rx - 74},{yfu + 40} {Rx - 92},{yfu} Q{(L + Rx) / 2},{yfu - 22} {L + 100},{yfu} Q{L + 78},{yfu + 40} {L + 56},{yfu + 180} '
             f'Q{L + 38},{yfu + 222} {L + 22},{yfu + 190} Q{L + 6},{yfu + 40} {L},{y0 + 180} Z" fill="#f1e6cf" stroke="#8a6a2f" stroke-width="2.2"/>')
    g.append(f'<path d="M{L},{y0 + 40} Q{L + 25},{y0 - 6} {L + 60},{y0} Q{L + 100},{y0 + 40} {L + 140},{y0 + 30} Q{L + 190},{y0 + 8} {L + 230},{y0 + 4} '
             f'Q{L + 262},{y0} {Rx - 2},{y0 + 40} L{Rx + 1},{y0 + 112} Q{(L + Rx) / 2},{y0 + 96} {L + 1},{y0 + 112} Z" fill="#e6ecf2"/>')
    cx = (L + Rx) / 2
    g.append(f'<path d="M{cx - 78},{yr} Q{cx},{yr - 14} {cx + 78},{yr} L{cx + 70},{yf - 6} Q{cx},{yf + 8} {cx - 70},{yf - 6} Z" fill="#c0392b" opacity=".88"/>')
    g.append(f'<path d="M{cx - 60},{yf - 4} Q{cx - 74},{yfu + 60} {L + 38},{yfu + 186}" stroke="#c0392b" stroke-width="6" fill="none"/>'
             f'<path d="M{cx + 60},{yf - 4} Q{cx + 74},{yfu + 60} {Rx - 36},{yfu + 186}" stroke="#c0392b" stroke-width="6" fill="none"/>')

    def dim(x, ya, yb, a, b=""):
        return (f'<line x1="{x}" y1="{ya + 2}" x2="{x}" y2="{yb - 2}" stroke="#14283d" stroke-width="1.8" marker-start="url(#dA)" marker-end="url(#dB)"/>'
                f'<text x="{x + 12}" y="{(ya + yb) / 2 - (3 if b else -6)}" font-size="19" font-weight="700" fill="#14283d">{a}</text>'
                + (f'<text x="{x + 12}" y="{(ya + yb) / 2 + 17}" font-size="15" fill="#46515e">{b}</text>' if b else ""))
    for yy in (y0, yr, yf, yfu):
        g.append(f'<line x1="{cx - 40 if yy != y0 else L + 60}" y1="{yy}" x2="{Rx + 210}" y2="{yy}" stroke="#9aa5b1" stroke-dasharray="5 4"/>')
    g.append(dim(Rx + 40, y0, yr, "6,2 mm", "tüberkül → tavan"))
    g.append(dim(Rx + 40, yr, yf, "1,9 mm", "oda"))
    g.append(dim(Rx + 40, yf, yfu, "3,1 mm", "taban → furkasyon"))
    g.append(dim(Rx + 200, y0, yf, "8,1 mm", "tüberkül → taban"))
    g.append(f'<text x="{L + 70}" y="{y0 + 80}" font-size="15" fill="#46515e">mine</text>'
             f'<text x="{cx}" y="{(yr + yf) / 2 + 6}" font-size="15" fill="#fff" text-anchor="middle" font-weight="700">pulpa odası</text>'
             f'<text x="{cx}" y="{yfu + 30}" font-size="15" fill="#46515e" text-anchor="middle">furkasyon</text>')
    return f'<svg class="sem" viewBox="0 0 {Rx + 340} {int(yfu + 230)}" style="font-family:Inter">{"".join(g)}</svg>'


def access_svg():
    """occlusal outlines: correct vs wrong access for 11, a premolar, 26 and 36 (schematic)"""
    def tooth(cx, cy, kind, good):
        out = []
        if kind == "inc":
            out.append(f'<path d="M{cx - 34},{cy - 30} Q{cx},{cy - 44} {cx + 34},{cy - 30} Q{cx + 30},{cy + 30} {cx},{cy + 46} Q{cx - 30},{cy + 30} {cx - 34},{cy - 30} Z" fill="#f4ead6" stroke="#8a6a2f" stroke-width="1.8"/>')
            out.append(f'<path d="M{cx - 14},{cy - 18} L{cx + 14},{cy - 18} L{cx},{cy + 20} Z" fill="#c0392b" opacity=".8"/>' if good else
                       f'<circle cx="{cx}" cy="{cy + 22}" r="8" fill="#c0392b" opacity=".8"/>')
        elif kind == "pm":
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="36" ry="42" fill="#f4ead6" stroke="#8a6a2f" stroke-width="1.8"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="9" ry="22" fill="#c0392b" opacity=".8"/>' if good else
                       f'<ellipse cx="{cx}" cy="{cy}" rx="20" ry="9" fill="#c0392b" opacity=".8"/>')
        elif kind == "mx":
            out.append(f'<path d="M{cx - 46},{cy - 34} Q{cx},{cy - 52} {cx + 46},{cy - 30} Q{cx + 54},{cy + 10} {cx + 30},{cy + 44} Q{cx - 10},{cy + 56} {cx - 44},{cy + 34} Q{cx - 58},{cy} {cx - 46},{cy - 34} Z" fill="#f4ead6" stroke="#8a6a2f" stroke-width="1.8"/>')
            out.append(f'<path d="M{cx - 22},{cy - 18} L{cx + 12},{cy - 22} L{cx + 8},{cy + 8} L{cx - 14},{cy + 24} Z" fill="#c0392b" opacity=".8"/>' if good else
                       f'<circle cx="{cx + 2}" cy="{cy}" r="12" fill="#c0392b" opacity=".8"/>')
        else:  # mandibular molar
            out.append(f'<path d="M{cx - 50},{cy - 30} Q{cx},{cy - 44} {cx + 50},{cy - 30} Q{cx + 58},{cy} {cx + 50},{cy + 30} Q{cx},{cy + 44} {cx - 50},{cy + 30} Q{cx - 58},{cy} {cx - 50},{cy - 30} Z" fill="#f4ead6" stroke="#8a6a2f" stroke-width="1.8"/>')
            out.append(f'<path d="M{cx - 26},{cy - 16} L{cx + 18},{cy - 8} L{cx + 18},{cy + 8} L{cx - 26},{cy + 16} Z" fill="#c0392b" opacity=".8"/>' if good else
                       f'<ellipse cx="{cx + 16}" cy="{cy}" rx="16" ry="12" fill="#c0392b" opacity=".8"/>')
        mark = (f'<circle cx="{cx + 40}" cy="{cy - 46}" r="10" fill="{"#1f7a4a" if good else "#a8312a"}"/>'
                f'<text x="{cx + 40}" y="{cy - 41.5}" font-size="13" fill="#fff" text-anchor="middle" font-weight="700">{"✓" if good else "✕"}</text>')
        return "".join(out) + mark
    g = []
    cols = [("inc", "Maks. santral (11)", "üçgen, singulum üstü; insizale yakın", "küçük, servikal: lingual omuz kalır"),
            ("pm", "Premolar", "bukkolingual oval", "meziodistal oval: kanal ağzı kaçar"),
            ("mx", "Maks. molar (26)", "eşkenar dörtgen; MB2 için mezyale uzar", "yuvarlak, ortada: MB2 ve DB kaçar"),
            ("mn", "Mand. molar (36)", "mezyale yerleşik yamuk", "distal kanala kayan küçük giriş")]
    for i, (k, nm, ok, bad) in enumerate(cols):
        x = 92 + i * 172
        g.append(f'<text x="{x}" y="22" font-size="13.5" font-weight="700" fill="#14283d" text-anchor="middle">{nm}</text>')
        g.append(tooth(x, 100, k, True) + tooth(x, 240, k, False))
        def two(t, y, col):
            import re as _re
            a_, b_ = (_re.split(r"(?<=[;:,]) ", t, maxsplit=1) + [""])[:2]
            return (f'<text x="{x}" y="{y}" font-size="11.5" fill="{col}" text-anchor="middle">{a_}'
                    f'<tspan x="{x}" dy="14">{b_}</tspan></text>')
        g.append(two(ok, 166, "#1f7a4a") + two(bad, 306, "#a8312a"))
    return f'<svg class="sem" viewBox="0 0 700 330" style="font-family:Inter">{"".join(g)}</svg>'


rr5 = lambda a, b, c: f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>"  # noqa: E731

# ================================================================ 5.1 principles + depth landmarks
pg = "5.1"
lic("5.1-A", pg, "SEM", "(SVG)", "Özgün şema; ölçüler Deutsch ve Musikant 2004 ortalamaları", "özgün", "–")
mrows = (rr5("Tüberkül tepesi → oda tavanı", "6,24 ± 0,88 mm", f"{f1(N1.get('top_roof'))} mm*")
         + rr5("Tüberkül tepesi → oda tabanı", "8,08 ± 0,88 mm", "–")
         + rr5("Oda yüksekliği (tavan → taban)", "1,88 ± 0,69 mm", f"{f1(N1.get('roof_floor'))} mm")
         + rr5("Oda tabanı → furkasyon", "3,05 ± 0,79 mm", f"{f1(N1.get('floor_fur'))} mm")
         + rr5("Oda tavanı MSS hizasında", "%98 (maksiller)", "evet"))
body = f"""<div class="intro">Giriş kavitesinin amacı pulpa odasının tavanını tamamen kaldırmak, tüm kanal girişlerini görünür kılmak ve eğelerin kanala
<b>düz hatta</b> girmesini sağlamaktır. Bunu yaparken pulpa odası tabanı, servikal dentin ve furkasyon korunur. Pulpa odasının yeri ve şekli
Krasner–Rankow yasalarıyla öngörülebilir (1.7){cite(KRR)}; derinliği ise ön radyografiden ölçülebilir.</div>
<div class="g2t" style="grid-template-columns:1.25fr 1fr"><div class="col"><div class="gh"><b>Frez ne kadar derine inecek?</b> maksiller molar ortalamaları{cite(DEU)} {ev4('EO')}</div>
<div class="semw sm">{depth_svg()}</div></div>
<div class="col"><table class="tb"><tr><th>Ölçü (200 molar, in vitro)</th><th>Ortalama{cite(DEU)}</th><th>Bu atlasın 26 modeli</th></tr>{mrows}</table>
<div class="src" style="margin:1mm 0 2mm">*Modelde ölçü merkezi fossadan alınmıştır (tüberkül tepesinden değil).</div>
<div class="tip"><div class="tt">Klinik püf noktası: frezi önceden ölçün</div>Ön radyografide (paralel teknik, bite-wing tercih) tüberkül tepesinden oda tavanına ve tabanına uzaklığı ölçün;
frezi bu uzunlukla dişe karşı tutup parmakla “durma noktasını” işaretleyin. Ölçülen tavan derinliğinde drop hissi yoksa daha derine inmeden önce
durun: yönü ve konumu yeniden kontrol edin (5.4).</div>
<div class="note" style="margin-top:2mm"><b>Sınır</b> Değerler ortalamadır; yaş, çürük, restorasyon ve kalsifikasyon bunları değiştirir. Radyografi iki boyutludur ve
büyütme içerir; KIBT varsa derinlik oradan ölçülür.</div></div></div>"""
page(KICK5, "5.1", "Giriş kavitesinin ilkeleri ve derinlik ölçüleri", body, "A özgün şemadır (ölçekli değil, ortalama değerlerle).")

# ================================================================ 5.2–5.3 drop / fall-through
pg = "5.2"
fa = c5fig("c5_n1", 58, [("frez dentinde", "bur", "L"), ("oda tavanı", "roof", "R"), ("pulpa odası", "chamber", "R")],
           f"Frez tavanın ≈ 1 mm üzerinde: dentin direnci sürer, drop yok.", "A")
fb = c5fig("c5_n2", 58, [("drop: frez odaya düştü", "bur", "L"), ("oda tabanı", "floor", "R")],
           f"Tavan delindi: direnç aniden kaybolur, frez ≈ 0,3 mm “düşer”. Bu noktada dikey ilerleme durur.", "B")
fc = c5fig("c5_n3", 58, [("tabanda oyuk", "hole", "R"), ("furkasyon", "fur", "R")],
           f"Yanlış: drop’tan sonra frez dikey itilmeye devam etti; taban oyuldu (kırmızı), furkasyona {f1(N3.get('end_fur'))} mm kaldı.", "C")
lic("5.2-A–C", pg, "3B", "c5_n1/n2/n3.jpg", MCT5, "CC BY 4.0 (diş modeli)", "yeniden render, kesit")
dif = "".join(rr5(a, b, c) for a, b, c in [
    ("Hissedilen", "ani direnç kaybı, frez boşluğa “düşer”", "eğe veya sond dar bir girişe “takılır” (stick)"),
    ("Seviye", "tavan: çoğunlukla MSS hizası", "taban: tavandan ≈ 2 mm aşağıda, köşelerde"),
    ("Görünüm", "kanama veya nekrotik doku, geniş boşluk", "tabandaki koyu gelişim çizgilerinin uçlarında küçük nokta"),
    ("Sonraki adım", "dikey ilerlemeyi durdur, tavanı yanlara doğru kaldır", "DG-16 ile doğrula, küçük K-eğe ile kayma yolu"),
    ("Tuzak", "ilk delik pulpa boynuzu olabilir: oda henüz açılmadı", "yanıltıcı çukur (taban oyuğu) orifis sanılabilir")])
body = f"""<div class="intro">Drop (fall-through) hissi, frezin pulpa odası tavanını delip odaya girdiği anda hissedilen ani direnç kaybıdır. Doğru yorumlanırsa
güvenli bir kılavuzdur; yanlış yorumlanırsa, özellikle hekim tavanı delince kanala girdiğini düşünüp dikey ilerlemeye devam ederse, taban oyulur ve
furkasyon perforasyonu riski doğar.</div>
<div class="r3k" style="grid-template-columns:1fr 1fr 1fr">{fa}{fb}{fc}</div>
<div class="gh" style="margin-top:1.4mm"><b>Pulpa odasına girmek ≠ kanal orifisine girmek</b> {ev4('EO')}</div>
<table class="tb"><tr><th></th><th>Pulpa odasına giriş (drop)</th><th>Kanal orifisine giriş</th></tr>{dif}</table>"""
body0 = body
body = std10([
    f"Frez tavanın dentin direncini aşınca boşluğa girer. Oda yüksekliği ortalama ≈ 1,9 mm’dir{cite(DEU)}; hekim bu boşluğu “kanal” sanarsa frez tabana iner.",
    "Ani direnç kaybı; frez sapının ileri “kayması”; kanama. Tavan derinliğinden (≈ 6 mm) daha derinde hâlâ dentin kesiliyorsa yön hatası düşünün.",
    "Ön radyografiden derinlik ölçümü (5.1); frezi uzunluk işaretiyle tutmak; odanın en geniş yerinden (maksiller molarda mezial boynuz yönü) girmek; "
    "drop’tan sonra frezi yalnız <b>yukarı ve yana</b> çekerek kullanmak.",
    "ISO 014–016 yuvarlak karbid veya elmas frez (penetrasyon); ucu kesmeyen (safety-tip) frez (tavan kaldırma, tabana zarar vermez); DG-16 sond; "
    "büyütme (lup / mikroskop).",
    "Şekil A–C: dentinde frez → drop → yanlış ilerleme. Tabanın oyulması kırmızı hacimle gösterilmiştir.",
    "<b>Doğru:</b> drop → dur → safety-tip frezle tavanı duvarlara doğru kaldır. <b>Yanlış:</b> drop’tan sonra yuvarlak frezle dikey itmeye devam etmek (C).",
    "İlk küçük deliği oda sanmak (pulpa boynuzu); tavanı tam kaldırmamak (orifisler kaçar); tabanı frezle düzleştirmek; dişin uzun eksenine açılı girmek.",
    "Risk: taban oyuğu, furkasyon perforasyonu (5.7). Kalsifiye odada drop beklenmez (5.4): bu durumda “drop arama” ile ilerlemek perforasyon nedenidir.",
    "Bkz. 5.4 klinik vaka (kılavuzlu giriş). Furkasyon perforasyonu ve tamiri: Bölüm 16.",
    f"Drop hissi klinik uzlaşı ve ders kitabı bilgisidir; sıklığını veya güvenilirliğini ölçen klinik çalışma yoktur {ev4('ED')}. Ölçüler in vitro ortalamadır{cite(DEU)}.",
])
page(KICK5, "5.2–5.3", "Drop (fall-through) hissi ve kanal orifisiyle karıştırılması", body0 + body, "A–C özgün 3B kesitlerdir, hasta görüntüsü değildir. " + MCT5)

# ================================================================ 5.4 calcified chamber
pg = "5.4"
fd = c5fig("c5_c1", 80, [("aynı derinlik: hâlâ dentin", "bur", "L"), ("daralmış oda", "chamber", "R")],
           f"Kalsifiye oda (simülasyon): oda yüksekliği {f1(K1.get('roof_floor'))} mm. Frez normal drop derinliğinde, ama drop yok.", "D", code="SIM")
fe = c5fig("c5_c2", 80, [("“drop” arayarak inmek", "bur", "L"), ("furkasyona 1 mm", "fur", "R")],
           f"Yanlış: drop beklenerek dikey ilerlendi; frez furkasyona {f1(K2.get('end_fur'))} mm yaklaştı (kırmızı: gereksiz kaldırılan dentin).", "E", code="SIM")
lic("5.4-D–E", pg, "SIM", "c5_c1/c2.jpg", MCT5, "CC BY 4.0 (diş modeli)", "simülasyon, kesit")
steps = ["KIBT (sınırlı alan): kanal ağzının tüberkülden derinliği ve açısı ölçülür", "Rubber dam öncesi uzun eksen kontrolü; gerekirse dam olmadan ilk penetrasyon",
         "Ölçülen derinliğe kadar küçük frez; her 1–2 mm’de frez yerindeyken açılı radyografi", "Mikroskop altında koyu taban rengini ve gelişim çizgilerini ultrasonik uçla izle",
         "Kalsifiye nokta bulununca #06–#08 K-eğe, şelatör ile hafif watch-winding", "Kanal bulunamıyorsa: dur, belgeleyip sevk et veya kılavuzlu endodonti planla"]
seq = '<div class="seq6">' + "".join(f'<div class="s6"><span class="sn">{i}</span>{x}</div>' for i, x in enumerate(steps, 1)) + "</div>"
ev5 = (rr5("Kılavuzlu ve konvansiyonel giriş, 3B baskı kesiciler, 3 hekim", "kanal bulma %41,7 → %91,7; madde kaybı belirgin az", f"Connert 2019{cite(CON)} · in vitro")
      + rr5("Kılavuzun doğruluğu, ekstrakte dişler", "sapma 0,16–0,47 mm, 1,81°", f"Zehnder 2016{cite(ZEH)} · in vitro")
      + rr5("Endodontist (konvansiyonel) ve genel hekim (kılavuzlu), 108 PKO’lu diş", "ikisi de %100 başarılı; madde kaybı ve süre farksız", f"Hildebrand 2023{cite(HIL)} · ex vivo")
      + rr5("Sistematik derleme: 22 makale, 15’i olgu sunumu", "doğru ve başarılı görünüyor; kanıt düzeyi düşük", f"Moreno-Rabié 2020{cite(MOR)}"))
body = f"""<div class="intro">Kalsifiye (oblitere) pulpa odasında tavan ile taban birbirine yaklaşmıştır; frezin düşeceği boşluk yoktur. Drop hissi beklenerek yapılan
her ek milimetre, tabanı ve furkasyonu inceltir. Ayrıntılı anatomi: 1.9{cite(MCC)}.</div>
<div class="g2t" style="grid-template-columns:1fr 1fr;margin-top:0">{fd}{fe}</div>
<div class="gh" style="margin-top:1mm"><b>Kanıt: kılavuzlu endodonti</b></div><table class="tb"><tr><th>Çalışma</th><th>Sonuç</th><th>Kaynak · tasarım</th></tr>{ev5}</table>
<div class="note" style="margin-top:1.4mm"><b>Yorum</b> Laboratuvar sonuçları klinik başarı oranı değildir. Deneyimli hekimin elinde konvansiyonel giriş de başarılıdır
{cite(HIL)}; kılavuz özellikle deneyimsiz hekim, dar ve derin kalsifikasyonda madde kaybını azaltır{cite(CON)}.</div>
<div class="gh" style="margin-top:1.4mm"><b>Kalsifiye odada kanal bulma: adım adım</b> {ev4('EO')} · kılavuzlu endodonti (adım 6) {ev4('ED')}</div>{seq}"""
page(KICK5, "5.4", "Kalsifiye pulpa odası: drop hissi neden alınamaz?", body, "D–E simülasyondur, hasta görüntüsü değildir. " + MCT5)

k6 = licensed("krug2020_PMC7672920_fig6.jpg", "c54_krug6.jpg", 64)
lic("5.4-F", pg, "KLN", "krug2020_PMC7672920_fig6.jpg", kln_cred(KRU, "6", "değiştirilmedi"), "CC BY 4.0", "yok")
k4 = licensed("krug2020_PMC7672920_fig4.jpg", "c54_krug4.jpg", 64)
lic("5.4-G", pg, "KLN", "krug2020_PMC7672920_fig4.jpg", kln_cred(KRU, "4", "değiştirilmedi"), "CC BY 4.0", "yok")
body = f"""<div class="intro">Dentin displazisi nedeniyle tüm dişlerinde pulpa kanal obliterasyonu olan 12 yaşında hasta. İlk diş (36) konvansiyonel girişle tedavi edilirken
distal ve mezyolingual kanalda perforasyon oluşmuş, MTA ile hemen kapatılmış. Kalan altı diş için KIBT ve ağız içi tarama birleştirilerek 3B
baskı kılavuzlar hazırlanmış; tüm kanallar hızla bulunmuş ve 1 yıllık kontrolde apikal iyileşme belirtileri görülmüştür{cite(KRU)}.</div>
<div class="g2t" style="grid-template-columns:64mm 1fr;margin-top:1mm"><div class="col">{fig("c54_krug6.jpg", k6, [], 64, "KLN", "<b>F</b> Kılavuzlu giriş, 26: mine kılavuz yerindeyken boyanan frez ucuyla hedeflenir (a), kanal girişleri (b), dolum (c), restorasyon (d). " + kln_cred(KRU, "6", "değiştirilmedi"), dark=False)}</div>
<div class="col">{fig("c54_krug4.jpg", k4, [], 64, "KLN", "<b>G</b> Frez yollarının sanal planı (KIBT + yüzey taraması). " + kln_cred(KRU, "4", "değiştirilmedi"), dark=False)}
<div class="tip" style="margin-top:2mm"><div class="tt">Bu vakadan çıkan dersler</div>(1) Konvansiyonel girişte iki perforasyon: oblitere dişte deneyimli elde bile risk yüksektir.
(2) Perforasyon hemen kapatılmış ve plan değiştirilmiştir: “durup yeniden planlamak” bir başarısızlık değildir. (3) Kılavuz yalnız düz bir yol açar;
eğri kanalın apikal kısmında kullanılamaz{cite(MOR)}.</div>
<div class="labw" style="margin-top:2mm"><b>Uzman koşulu</b> Kılavuzlu endodonti KIBT, dijital planlama yazılımı ve kılavuz üretimi gerektirir; planlama ve uygulama uzman
endodontist sorumluluğunda yapılır. Olgu sunumu düzeyinde kanıttır {ev4('ED')}{cite(MOR)}.</div></div></div>
""" + std10([
    "Sekonder/tersiyer dentin tavanı ve tabanı birbirine yaklaştırır; oda hacmi azalır, kanal ağzı derine iner ve renk farkı azalır.",
    "Radyografide oda “çizgi” kadar ince veya görünmez; dişte sarı renk değişimi (travma sonrası PKO); pulpa testlerine zayıf/negatif yanıt.",
    "Tedaviyi yalnız endikasyon varsa başlatın: semptomsuz PKO’da takip yeterlidir (1.9). Başlanacaksa KIBT ile ölçüm.",
    "Sınırlı alan KIBT, mikroskop, uzun boyunlu küçük frezler, ince ultrasonik uçlar, #06–#08 K-eğe, şelatör; seçilmiş vakada kılavuz.",
    "D–E: aynı frez derinliğinde normal ve kalsifiye oda; 6 adımlı arama; F–G gerçek kılavuzlu vaka.",
    "<b>Doğru:</b> ölçülen derinlik, radyografik kontrol, ultrasonikle sığ ilerleme. <b>Yanlış:</b> drop arayarak dikey frezleme (E).",
    "Dişin uzun eksenini rubber dam altında kaybetmek; kuron ekseni ile kök eksenini karıştırmak; kontrol radyografisi almamak.",
    "Risk: perforasyon, aşırı dentin kaybı, kök zayıflaması. Sevk: KIBT’de kanal izlenemiyorsa, ilk denemede yön kaybı veya kanama varsa.",
    f"F–G: Krug ve ark. 2020{cite(KRU)}; ilk kılavuzlu olgu: Krastl ve ark. 2016{cite(KRA)}.",
    f"Laboratuvar doğruluğu yüksek{cite(ZEH)}{cite(CON)}; klinik kanıt olgu sunumu düzeyinde{cite(MOR)}. Konvansiyonel girişin uzman elinde de başarılı olduğu gösterilmiştir{cite(HIL)}.",
], "Kalsifiye oda: standart klinik anlatım")
page(KICK5, "5.4", "Klinik vaka: oblitere dişlerde kılavuzlu endodonti", body, "F–G yayımlanmış gerçek hasta vakasıdır (CC BY 4.0).")

# ================================================================ 5.5–5.6 floor, real orifice vs false, missed canal / MB2
pg = "5.5"
sF, aF, _ = vplate(V3P2, "v3p2_s5", "c55_floor.jpg", 70)
lic("5.5-A", pg, "MCT", "c55_floor.jpg", MCT26, "CC BY 4.0", "yeniden render (v3)")
ffl = fig("c55_floor.jpg", sF, [(t, aF[k], sd) for t, k, sd in (("MB", "ori_MB", "L"), ("DB", "ori_DB", "R"), ("P", "ori_P", "R")) if k in aF], 70, "MCT",
          "<b>A</b> Gerçek pulpa odası tabanı (mikro-BT, 26) ve DG-16 sond: koyu taban, açık renkli duvarlar; sond MB–P hattında, MB orifisinin palatinalinde.")
chk = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{ev4(c)}</td></tr>" for a, b, c in [
    ("Konum", "orifis taban–duvar birleşiminde, köşede ve gelişim çizgisinin ucundadır (yerleşim yasası)", "EO"),
    ("Renk", "taban duvarlardan koyudur; orifis koyu çizginin sonunda; açık renkli alan ikincil dentin veya kalsifikasyondur", "EO"),
    ("DG-16 “takılma”", "gerçek orifiste sond hafif baskıyla takılır ve bırakınca durur; çukurda kayar", "ED"),
    ("İnce eğe", "#08 K-eğe en az 2–3 mm ilerler ve radyografide kök içinde görünür", "EO"),
    ("NaOCl kabarcık testi", "odaya NaOCl bırakılır; doku olan orifisten kabarcık yükselir (champagne test)", "ED"),
    ("Boya (metilen mavisi)", "boya yıkandıktan sonra orifis ve çatlak çizgilerinde kalır", "ED"),
])
body = f"""<div class="intro">Tavan kalktıktan sonra asıl iş tabanı “okumaktır”. Atlanan kanal, kanal tedavisi başarısızlığının en önlenebilir nedenidir: 1397 KIBT
taramasında kanal tedavili premolar ve molarların <b>%23’ünde</b> tedavi edilmemiş kanal bulunmuş, en sık maksiller molarlarda (%40,1); atlanan kanalı
olan dişte apikal lezyon olasılığı <b>4,38 kat</b> artmıştır{cite(KAR)}.</div>
<div class="g2t" style="grid-template-columns:70mm 1fr;margin-top:0">{ffl}
<div class="col"><div class="gh"><b>Gerçek orifis mi, yanıltıcı çukur mu?</b></div><table class="tb"><tr><th>Kontrol</th><th>Gerçek orifis</th><th>Kanıt</th></tr>{chk}</table>
<div class="src">Konum ve renk ölçütleri Krasner–Rankow’un 500 diş üzerindeki gözlemine dayanır{cite(KRR)}; diğerleri klinik uzlaşı / ders kitabı bilgisidir.</div></div></div>
<div class="g2t"><div class="tip"><div class="tt">MB2: bu bölümde tekniğe odak</div>MB2’nin anatomisi, arama hattı ve 6 adımlı protokol 1.7’dedir. Klinik özet: rhomboid giriş;
mezyal duvardaki dentin omzunu ultrasonik uçla kaldırmak; MB1–P hattı üzerinde ≈ 2 mm palatinalde DG-16 ile takılma noktası aramak; mikroskop
(bulma oranı mikroskopla %71,1, lupla %62,5, büyütmesiz %17,2){cite(BUH)}; taban oyulmadan, sığ ultrasonik oluk.</div>
<div class="note"><b>Sevk</b> Atlanan kanal şüphesi olan kanal tedavili dişte (lezyon devam ediyor, kanal dolgusu kök merkezinde değil) sınırlı alan KIBT ve uzman
görüşü. Kalan kanalları önceden tamamen doldurmadan önce MB2 aramasını bitirin: dolgu maddesi orifisi örter.</div></div>"""
page(KICK5, "5.5–5.6", "Pulpa odası tabanını okumak, atlanan kanal ve MB2", body, MCT26)

# ================================================================ 5.7 furcation perforation prevention
pg = "5.7"
fus = "".join(rr5(a, b, c) for a, b, c in [
    ("Zaman", "hemen kapatılan perforasyon (taze)", "geç kapatılan / enfekte"),
    ("Boyut", "küçük (alet çapında)", "büyük"),
    ("Konum", "kemik seviyesinin koronalinde veya apikalinde", "kret seviyesi ve furkasyon (epitel göçü, cep)"),
])
body = f"""<div class="intro">Furkasyon perforasyonu çoğunlukla iki hatanın sonucudur: drop’tan sonra dikey frezlemeye devam etmek (5.2-C) ve kalsifiye odada drop
aramak (5.4-E). Her iki durumda da frez kök gövdesine değil furkasyona doğru ilerler. Ortalama oda tabanı ile furkasyon arasında yalnız ≈ 3 mm
dentin vardır{cite(DEU)}.</div>
<div class="g2t" style="margin-top:0"><div class="col"><div class="gh"><b>Prognoz: Fuss ve Trope sınıflaması</b>{cite(FUS)}</div>
<table class="tb"><tr><th>Etken</th><th>İyi prognoz</th><th>Kötü prognoz</th></tr>{fus}</table>
<div class="stats s3" style="margin-top:2mm"><div class="stat"><span class="num">%90</span><span>mikroskop altında uzmanların yaptığı perforasyon tamirlerinde başarı (45/50, ort. 37 ay)<br/><span class="src">retrospektif, 6 muayenehane{cite(PON)}</span></span></div></div></div>
<div class="col"><div class="tip"><div class="tt">Önleme kontrol listesi</div><ul class="rf"><li>Ön radyografide tavan ve taban derinliğini ölç (5.1)</li>
<li>Frezi dişin uzun eksenine paralel tut; komşu dişlerin eksenine değil</li><li>Drop’tan sonra yalnız safety-tip frezle yanlara çalış</li>
<li>Tabanı asla frezle düzleştirme; ultrasonik uç ve büyütme</li><li>Derinlik ölçülen değeri geçtiyse dur, frez yerindeyken radyografi</li>
<li>Kanama tabandan geliyorsa (oda boşaldıktan sonra) perforasyonu düşün: apeks bulucu ani “0” okur</li></ul></div>
<div class="labw" style="margin-top:2mm"><b>Perforasyon olduysa</b> Bölgeyi NaOCl’e boğmayın; kanamayı kontrol edin, hemen kalsiyum silikat siman ile kapatın ve
uzmana yönlendirin. Tamir teknikleri: Bölüm 16.</div></div></div>
""" + std10([
    f"Frez, odanın tabanını “kanal” sanılan boşlukta delmeye devam eder; taban → furkasyon ≈ 3 mm{cite(DEU)}.",
    "Tabandan beklenmedik kanama; apeks bulucunun koronal seviyede “apeks” göstermesi; kağıt konda taze kan; ağrısız anestezide ani hassasiyet.",
    "Derinlik ölçümü, eksen kontrolü, safety-tip frez, büyütme, kalsifiye odada KIBT ve kılavuz.",
    "Safety-tip frez, ultrasonik uçlar, apeks bulucu, mikroskop; tamir için kalsiyum silikat siman (MTA / biyoseramik), kollajen matris.",
    "5.2-C ve 5.4-E: tabanın oyulma mekanizması.",
    "<b>Doğru:</b> derinlik sınırı, dur ve kontrol et. <b>Yanlış:</b> tabanı düzleştirmek, kanamayı “pulpa artığı” sanıp devam etmek.",
    "Perforasyonu geç fark etmek; enfekte bırakmak; hidroksit veya amalgamla eski tip tamir.",
    "Endikasyon: hemen kapatma. Risk: periodontal yıkım, diş kaybı. Sevk: büyük, kret seviyesinde veya enfekte perforasyon.",
    f"5.4 vakası: konvansiyonel girişte iki perforasyon, hemen MTA ile kapatma{cite(KRU)}.",
    f"Sınıflama uzman görüşüne dayanır{cite(FUS)}; başarı verisi retrospektif bir seriye dayanır; randomize çalışma yoktur{cite(PON)}.",
], "Furkasyon perforasyonu: standart klinik anlatım")
page(KICK5, "5.7", "Furkasyon perforasyonunu ve gereksiz dentin kaybını önleme", body)

# ================================================================ 5.8 access outlines right / wrong
pg = "5.8"
lic("5.8-A", pg, "SEM", "(SVG)", "Özgün şema", "özgün", "–")
body = f"""<div class="intro">Giriş kavitesinin dış sınırı içerideki pulpa odasının izdüşümüdür: diş yüzeyinin şekline göre değil, odanın ve orifislerin
konumuna göre çizilir. Aşağıda doğru (✓) ve sık görülen yanlış (✕) dış sınırlar.</div>
<div class="semw">{access_svg()}</div>
<div class="g2t"><div class="col"><div class="gh"><b>Minimal invaziv (daraltılmış) giriş: kanıt ne diyor?</b></div>
<div class="note">Daraltılmış giriş kavitelerinin kırılma direncini artırdığına dair in vitro çalışmalar çelişkilidir; sistematik derlemede çalışmalar arasında büyük
farklılık bulunmuş ve klinik bir öneri için kanıt yetersiz kalmıştır{cite(SIL)} {ev4('ED')}. Daraltılmış giriş kanal bulmayı ve temizlemeyi zorlaştırabilir:
deneyimsiz elde orifisleri görünür kılan geleneksel sınır tercih edilir.</div></div>
<div class="col"><div class="tip"><div class="tt">Sık yapılan hatalar</div><ul class="rf"><li>Anteriorda giriş çok servikal: lingual omuz kalır, eğe labial duvara çarpar (strip, basamak)</li>
<li>Premolarda meziodistal oval: ikinci kanal kaçar</li><li>Maksiller molarda yuvarlak, ortada giriş: MB2 ve DB kaçar</li>
<li>Restorasyon / kuron altında: kuron ekseni kök ekseninden farklıdır; önce restorasyonu kaldırmayı düşünün</li></ul></div></div></div>"""
page(KICK5, "5.8", "Doğru ve yanlış giriş kavitesi sınırları", body, "A özgün şemadır (ölçekli değil).")

# ================================================================ Chapter 5 pearls
c5p = [
    ("Frezi ön radyografide ölçtüğünüz tavan derinliğine göre tutun; drop’u “oda açıldı” işareti sayın, kanala girdiğiniz işareti değil.", "EO"),
    ("İlk deliği oda sanmak (pulpa boynuzu); drop’tan sonra yuvarlak frezle dikey itmek; tabanı frezle düzleştirmek; kalsifiye odada drop aramak.", "EO"),
    (f"Oda yüksekliği ≈ 1,9 mm, taban → furkasyon ≈ 3 mm{cite(DEU)}: drop’tan sonraki birkaç milimetrelik “ilerleme” tabanı geçmek için yeterlidir.", "EO"),
    ("Tavan derinliğinde direnç sürüyorsa, tabandan kanama geliyorsa veya apeks bulucu koronalde “0” okuyorsa: dur, frez yerindeyken radyografi.", "EO"),
    (f"Derinlik ölçümü, eksen kontrolü, safety-tip frez, mikroskop. Atlanan kanal lezyon riskini 4,38 kat artırır{cite(KAR)}: tabanı okumadan dolgu yapmayın.", "EO"),
    (f"Kalsifiye odada ultrasonik ile sığ ilerleme ve açılı radyografi; seçilmiş vakada kılavuzlu endodonti{cite(MOR)}. Perforasyonda hemen kalsiyum silikat ile kapatma{cite(PON)}.", "ED"),
    ("Hesaplanan derinlikte kanal yoksa, kanama veya yön kaybı varsa, KIBT’de kanal izlenemiyorsa ya da perforasyon büyükse: işlemi durdurun ve uzmana yönlendirin.", "EO"),
]
page("BÖLÜM 5 · KLİNİK PÜF NOKTALARI", "5", "Bölüm 5 klinik püf noktaları: giriş kavitesi ve kanal bulma",
     '<div class="intro">Giriş kavitesindeki hatalar sonraki tüm aşamalara taşınır: atlanan kanal, basamak, perforasyon ve kırık eğe çoğu zaman burada başlar.</div>'
     + pearls(c5p))

# ================================================================ Chapter 5 references
items = []
for i, d in enumerate(USED, 1):
    r_ = REFS[d]
    au = ", ".join(r_["authors"][:6]) + (", ve ark." if len(r_["authors"]) > 6 else "")
    items.append(f'<li><span class="rn">{i}</span>{H.escape(au)}. {H.escape(r_["title"])} <i>{r_["journal"]}</i> {r_["year"]};{r_["volume"]}'
                 f'{"(" + r_["issue"] + ")" if r_["issue"] else ""}:{r_["pages"]}. <a href="https://doi.org/{d}">doi:{d}</a> · PMID {r_["pmid"]}</li>')
items.append('<li><span class="rn">–</span>Berman LH, Hargreaves KM (ed.). <i>Cohen’s Pathways of the Pulp</i>, 12. baskı. Elsevier, 2021: giriş kavitesi ve kanal bulma bölümleri (ders kitabı).</li>')
items.append('<li><span class="rn">–</span>Rotstein I, Ingle JI (ed.). <i>Ingle’s Endodontics</i>, 7. baskı. PMPH USA, 2019: giriş kavitesi hazırlığı (ders kitabı).</li>')
page("BÖLÜM 5 · KAYNAKÇA", "", "Bölüm 5 kaynakçası", f'<ol class="refs">{"".join(items)}</ol><div class="note">Tüm DOI’ler PubMed kayıtlarıyla doğrulanmıştır. Ders kitapları genel klinik bilgi için kaynak gösterilmiştir; görselleri kullanılmamıştır.</div>')
USED[:] = _CH5_BEFORE + [d for d in USED if d not in _CH5_BEFORE]
