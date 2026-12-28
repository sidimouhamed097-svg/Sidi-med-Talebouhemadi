# Batch-6 pages: Chapter 9 (ledge), exec'd in build_b6.py after Chapter 5 (needs std10, rr5 from b5_pages.py).
# Own reference list (USED saved and restored). Plates: render_ch9.py (transparent training block, original 3D).
C9D = os.environ.get("C9_DIR", os.path.join(R, "c9"))
KICK9 = "BÖLÜM 9 · BASAMAK (LEDGE) OLUŞUMU VE YÖNETİMİ"
_CH9_BEFORE = list(USED)
USED.clear()
JAF, ELE, KAP, GRE = "10.1016/j.joen.2007.07.015", "10.1111/j.1365-2591.2005.01008.x", "10.1034/j.1600-9657.2000.016005229.x", "10.1016/0030-4220(90)90217-g"
GOR, ESEQ, SCH = "10.1097/00004770-200401000-00001", "10.1111/j.1365-2591.2006.01180.x", "10.1016/0030-4220(71)90230-1"
BER, UNL = "10.1186/s12903-022-02531-5", "10.1186/s12903-023-02865-8"
BLK9 = ("Özgün 3B model (bu atlas için üretildi): şeffaf reçine eğitim bloğu, kırmızı boya ile doldurulmuş kanal (9 mm düz, 35° eğri, "
        "yarıçap 6 mm). Hasta görüntüsü değildir; eğeler ve basamak ölçekli çizilmiştir.")


def c9fig(name, wmm, labels, cap, letter, fs=7.4, code="3B", tags=()):
    js = json.load(open(os.path.join(C9D, name + ".json")))
    im = Image.open(os.path.join(C9D, name + ".png")).convert("RGB")
    sz = write(im, f"{name}.jpg", wmm)
    a = js["anchors"]
    lbs = [(t, a[k], sd) for t, k, sd in labels if k in a]
    lic(f"9-{letter}", pg, code, f"{name}.jpg", "Özgün 3B model (bu atlas için üretildi)", "—", "—")
    return fig(f"{name}.jpg", sz, lbs, wmm, code, f"<b>{letter}</b> {cap}", fs, dark=False, tags=tags)


def bend_svg():
    """precurving the file tip for a ledge bypass: 2 mm bent ~45°, the stopper's mark points to the bend (schematic)"""
    g = ['<defs><marker id="bA" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#c0392b"/></marker></defs>']
    # straight file (A) and precurved file (B)
    for x0, bent, lab in ((40, False, "düz eğe"), (250, True, "ön eğimli eğe")):
        g.append(f'<rect x="{x0 - 16}" y="20" width="32" height="70" rx="5" fill="#8e5ab4"/>'
                 f'<rect x="{x0 - 22}" y="104" width="44" height="9" rx="3" fill="#f08c2a"/>')
        if bent:
            g.append(f'<polygon points="{x0 + 22},108 {x0 + 34},101 {x0 + 34},115" fill="#14283d"/>')
        g.append(f'<line x1="{x0}" y1="90" x2="{x0}" y2="270" stroke="#7b8590" stroke-width="5"/>')
        if bent:
            g.append(f'<path d="M{x0},270 Q{x0},284 {x0 + 10},292 L{x0 + 30},312" stroke="#7b8590" stroke-width="4.5" fill="none"/>'
                     f'<path d="M{x0 + 4},252 A34,34 0 0 1 {x0 + 38},288" stroke="#c0392b" stroke-width="1.6" fill="none" marker-end="url(#bA)"/>'
                     f'<text x="{x0 + 44}" y="262" font-size="15" fill="#c0392b" font-weight="700">≈ 45°</text>'
                     f'<text x="{x0 + 42}" y="318" font-size="14" fill="#46515e">son 2 mm</text>'
                     f'<text x="{x0 + 44}" y="112" font-size="14" fill="#46515e">işaret = eğim yönü</text>')
        else:
            g.append(f'<line x1="{x0}" y1="270" x2="{x0}" y2="312" stroke="#7b8590" stroke-width="4.5"/>')
        g.append(f'<text x="{x0}" y="345" font-size="16" fill="#14283d" text-anchor="middle" font-weight="700">{lab}</text>')
    return f'<svg class="sem" viewBox="0 0 470 360" style="font-family:Inter">{"".join(g)}</svg>'


rr9 = lambda *c: "<tr>" + "".join(f"<td>{x}</td>" for x in c) + "</tr>"  # noqa: E731

# ================================================================ 9.1 what a ledge is and how it forms
pg = "9.1"
fa = c9fig("lg_1", 50, [("lastik stop = referans", "ref", "R"), ("eğri başlangıcı", "curve", "R"), ("çalışma boyu", "wl", "R")],
           "Normal: ön eğimli #10 K-eğe eğriyi izler ve çalışma boyuna ulaşır.", "A")
fb = c9fig("lg_2", 56, [("sert #25 eğe", "shaft", "L"), ("dış duvara kesiyor", "tip", "L"), ("orijinal kanal", "orig", "R")],
           "Hata: düz ve sert eğe zorlanır; eğrinin başında dış duvarı keser.", "B")
fc = c9fig("lg_3", 56, [("basamak (kör cep)", "floor", "L"), ("orijinal kanal: dar, şekillenmemiş", "orig", "R")],
           "Komplikasyon: dış duvarda kör cep (basamak); orijinal kanal aşağıda dar kalır.", "C")
inc = "".join(rr9(*r) for r in [
    ("Öğrenci, 3. sınıf (171 vaka, 336 kanal)", "kanalların %46’sında basamak; eğrilik > 20°’de belirgin artış, > 30°’de çoğunluk", f"Greene ve Krell 1990{cite(GRE)}", "retrospektif klinik"),
    ("Öğrenci ve endodontist (244 vaka, 626 kanal)", "öğrenci %51,5 · endodontist (ilk tedavi) %33,2 · yeniden tedavi %40,6", f"Kapalas ve Lambrianidis 2000{cite(KAP)}", "retrospektif klinik"),
    ("Öğrenci kliniği (388 diş, 620 kanal)", "kanalların %24,8’inde basamak; molarlarda %38,9", f"Eleftheriadis ve Lambrianidis 2005{cite(ELE)}", "retrospektif klinik"),
])
body = f"""<div class="intro">Basamak (ledge), çalışma boyuna artık ulaşılamadığı ve kanalın orijinal yolunun kaybedildiği, kanal duvarında oluşmuş yapay
bir çıkıntı ve cep oluşumudur{cite(JAF)}. Neredeyse her zaman <b>eğrinin dış duvarında</b> oluşur: eğe ne kadar sertse ve ne kadar zorlanırsa eğriyi izlemek yerine
düzleşmek ister ve dış duvarı keser.</div>
<div class="r3k" style="grid-template-columns:50fr 56fr 56fr">{fa}{fb}{fc}</div>
<div class="gh" style="margin-top:1.4mm"><b>Ne kadar sık?</b> {ev4('EO')} radyografik değerlendirme; basamak tanısı radyografiye dayanır</div>
<table class="tb"><tr><th>Popülasyon</th><th>Bulgu</th><th>Kaynak</th><th>Tasarım</th></tr>{inc}</table>
<div class="note" style="margin-top:1.4mm"><b>Yorum</b> Üç çalışmada da en güçlü belirleyici <b>kanal eğriliğidir</b>{cite(GRE, KAP)}; eğrilik Schneider yöntemiyle
ölçülür{cite(SCH)}. Bu sıklıklar eski, çoğunlukla paslanmaz çelik el eğesiyle yapılmış öğrenci tedavilerindendir; günümüz NiTi pratiğine doğrudan genellenemez.</div>"""
page(KICK9, "9.1", "Basamak nedir ve nasıl oluşur?", body, "A–C özgün 3B modeldir. " + BLK9)

# ================================================================ 9.2 early signs and diagnosis
pg = "9.2"
fd = c9fig("lg_4", 52, [("stop referansın üstünde", "stopgap", "R"), ("eğe ucu basamakta", "floor", "R")],
           "Tespit: eğe çalışma boyundan ≈ 1,5 mm kısa kalır; stop referansa inmez.", "D")
bf = licensed("berutti2022_PMC9650826_fig1.jpg", "c9_ber1.jpg", 59)
lic("9-E", pg, "VIT", "berutti2022_PMC9650826_fig1.jpg", kln_cred(BER, "1", "değiştirilmedi"), "CC BY 4.0", "yok")
fE = fig("c9_ber1.jpg", bf, [], 59, "VIT", f"<b>E</b> Mikro-BT: alt molar MB kanalında basamak (L), eğrinin dış tarafında; kırmızı: şekillendirilen kısım, "
         f"yeşil: şekillendirilmemiş orijinal kanal. Basamaklar deneyde bilerek oluşturulmuştur (ex vivo). {kln_cred(BER, '1', 'değiştirilmedi')}", 6.6, dark=False)
sg = "".join(rr9(*r) for r in [
    ("Eğe ucunun kanal içinde “sıkışma” hissi kaybolur; sert, net bir durma", "uç kanal yerine duvara dayanıyor", "zorlamayı bırak, irrigasyon, küçük eğe", ev4("EO")),
    ("Aynı eğe daha önce ulaştığı boya artık ulaşmıyor", "basamak veya dentin talaşı tıkanması", "patensi #08–#10 ile dene; geçmezse basamak varsay", ev4("EO")),
    ("Eğe sapı kanal ekseninden sapıyor; ön eğim yönü kayboluyor", "eğe dış duvardaki cebe girdi", "eğeyi çıkar, ucun eğimini kontrol et", ev4("ED")),
    ("Radyografide eğe ucu kanal hattından dış tarafa sapıyor", "basamak (en güvenilir klinik işaret)", "eğe yerindeyken açılı radyografi", ev4("EO")),
    ("Apeks bulucu beklenenden kısa ölçüyor; irrigasyon iğnesi aynı derinlikte duruyor", "lümen kaybı", "bulgulardan biri; tek başına tanı koydurmaz", ev4("ED")),
])
causes = ("Yetersiz düz hat giriş · ön eğim verilmemiş veya sert eğe · zorlama, aşırı apikal baskı · eğe boyunun atlanması (sıralı geçiş yapılmaması) · "
          "çalışma boyunu kaybetmek, rekapitülasyon ve patens yapmamak · kuru kanalda çalışmak · kalsifiye veya tıkalı kanal · yeniden tedavide eski dolgu/tıkanma")
body = f"""<div class="intro">Basamak çoğu zaman sessiz oluşur: hekim bir eğenin “bir anda kısa kaldığını” fark eder. Erken fark etmek önemlidir; ilk birkaç
denemede doğru yöntemle geçilmeyen basamak, her yeni zorlamada derinleşir.</div>
<div class="row" style="align-items:flex-start;gap:4mm"><div style="flex:52">{fd}</div><div style="flex:60">{fE}</div><div style="flex:58">
<div class="labw" style="margin-top:0"><b>Mekanizma: neden dış duvar?</b> Ex vivo mikro-BT çalışmasında yapay basamaklar en fazla eğrilik noktasında, eğrinin dış tarafında
oluştu; basamak ile orijinal lümen arasındaki ortalama açı 36,4° idi ve eğrilik arttıkça bu açı azaldı{cite(BER)}. Klinik çıkarım: bypass için eğenin ucu
<b>iç duvara (eğrinin içine)</b> çevrilir {ev4('ED')}.</div></div></div>
<div class="gh" style="margin-top:1.4mm"><b>Erken belirtiler</b></div>
<table class="tb"><tr><th>Bulgu</th><th>Anlamı</th><th>Ne yapmalı</th><th>Kanıt</th></tr>{sg}</table>
<div class="note" style="margin-top:1.4mm"><b>Bilinen nedenler</b>{cite(JAF)} {causes}.</div>"""
page(KICK9, "9.2", "Erken belirtiler, nedenler ve tanı", body, "D özgün 3B modeldir. " + BLK9 + " E yayımlanmış ex vivo çalışmadır (CC BY 4.0).")

# ================================================================ 9.3 prevention + standard block (ledge as a problem)
pg = "9.3"
pv = "".join(rr9(*r) for r in [
    ("Düz hat giriş, koronal genişletme", "eğe eğriye serbestçe girer; koronal temas kalmaz", ev4("EO")),
    ("Ön eğilim (precurving) ve küçük eğeyle başlamak", "eğe eğriyi izler, dış duvara bastırmaz", ev4("EO")),
    ("Zorlamamak; dengeli kuvvet (balanced force), pasif step-back", "uçta aşırı kuvvet olmaz", ev4("ED")),
    ("Kayma yolu (glide path) #10–#15, sonra NiTi", "esnek alet merkezde kalır", ev4("EO")),
    ("Sırayla eğe boyu atlamamak; rekapitülasyon ve patens", "talaş tıkanması ve boy kaybı önlenir", ev4("EO")),
    ("Bol irrigasyon ve kayganlaştırıcı (EDTA jel)", "kuru kanalda kesme ve sıkışma azalır", ev4("ED")),
    ("Kanalı tam çalışma boyuna kadar şekillendirmek", "orijinal şekil ve boy korunur", ev4("EO")),
])
body = f"""<div class="intro">Basamağın en iyi tedavisi önlemektir. Önleme ilkeleri Jafarzadeh ve Abbott derlemesinde özetlenmiştir{cite(JAF)}; ESE kalite kılavuzu
şekillendirmede orijinal kanal şeklinin ve konumunun korunmasını ister{cite(ESEQ)}.</div>
<table class="tb"><tr><th>Önlem</th><th>Neden işe yarar</th><th>Kanıt</th></tr>{pv}</table>
<div class="note" style="margin-top:1.4mm"><b>Kanıt sınırı</b> NiTi ve el eğelerinin öğrenci tedavilerindeki işlem hatalarını karşılaştıran çalışmalar çoğunlukla randomize değildir.
Önleme maddeleri büyük ölçüde mekanik mantık ve uzman görüşüne dayanır.</div>""" + std10([
    f"Sert, düz veya ön eğimsiz eğe eğrinin başında düzleşir ve dış duvarı keser (B). Kesilen cep derinleştikçe eğe her seferinde cebe girer{cite(JAF)}.",
    "Eğe kısa kalır; uç sıkışma hissi yerine sert durma; radyografide uç kanal hattından sapar (9.2).",
    "Düz hat giriş, ön eğim, küçük eğeyle başlamak, zorlamamak, kayma yolu, rekapitülasyon ve patens, bol irrigasyon (tablo).",
    "#06–#10 paslanmaz çelik K-eğe, eğe bükücü veya steril pens, yön işaretli lastik stop, EDTA jel, NaOCl, apeks bulucu, büyütme.",
    "Şekil A–D: normal → hata → basamak → tespit. Çözüm ve değerlendirme: 9.4–9.5 (Şekil F–H).",
    "<b>Doğru:</b> eğri kanalda ön eğimli küçük eğe, hafif kuvvet. <b>Yanlış:</b> büyük ve düz eğeyi eğri kanalda boya “zorlamak” (B).",
    "Eğe boyunu atlamak; boy kaybını fark etmeden büyük eğeyle devam etmek; kuru kanalda çalışmak; radyografi almadan “tıkanma” sanmak.",
    "Risk: orijinal kanalın temizlenememesi, perforasyon (Bölüm 16), eğe kırılması (Bölüm 10). Sevk: 9.6.",
    f"Klinik çalışmalarda basamak, öğrenci kanallarının %24,8–51,5’inde bulunmuştur{cite(ELE, KAP)}.",
    f"Sıklık verileri retrospektif radyografik değerlendirmedir {ev4('EO')}; önleme yöntemlerinin etkisini doğrudan ölçen randomize klinik çalışma yoktur {ev4('ED')}.",
], "Basamak oluşumu: standart klinik anlatım")
page(KICK9, "9.3", "Basamağı önlemek", body)

# ================================================================ 9.4–9.5 bypass with a precurved K-file
pg = "9.4"
ff = c9fig("lg_5", 56, [("ön eğimli #10 K-eğe", "shaft", "L"), ("uç iç duvara çevrili", "inner", "R"), ("basamak", "floor", "L")],
           "Çözüm: ucu 45° bükülmüş #10 K-eğe, eğim iç duvara çevrili; basamağın yanından orijinal kanala kayar.", "F")
fw = c9fig("lg_w", 56, [("eğim dış duvara", "shaft", "L"), ("uç yine cepte", "tip", "L")],
           "Yanlış: eğim basamağa (dış duvara) çevrili; uç her denemede aynı cebe girer.", "G")
fh = c9fig("lg_6", 56, [("tam çalışma boyu", "tip", "R"), ("basamak düzeltildi", "outer", "L")],
           "Değerlendirme: orijinal kanalda tam boy; basamak küçük genlikli eğeleme ile yumuşatıldı.", "H")
steps = ["Kanalı NaOCl ile doldur, EDTA jel; boy ve basamak derinliğini radyografiden ölç",
         "#08–#10 K-eğenin son 2 mm’sini ≈ 45° bük; stop işaretini eğim yönüne çevir",
         "Basamak derinliğine in, ucu iç duvara (eğrinin içine) çevir; hafif “arama” (picking) hareketi",
         "Uç takılınca eğeyi çıkarmadan çeyrek tur ve 1–2 mm’lik çok küçük genlikle ilerle",
         "Çalışma boyunda: apeks bulucu ve radyografi; eğeyi kanalda tutarak küçük genlikle eğele",
         "#15 ile tekrar, sonra kayma yolu ve esnek NiTi; her eğe değişiminde patens"]
seq = '<div class="seq6">' + "".join(f'<div class="s6"><span class="sn">{i}</span>{x}</div>' for i, x in enumerate(steps, 1)) + "</div>"
body = f"""<div class="intro">Bypass, basamağın yanından geçerek orijinal kanala yeniden ulaşmaktır. Anahtar, belirgin uç eğimli küçük bir eğe ve
hafif dönme ile birleşen “arama” hareketidir{cite(JAF)}. Eğimin yönü stop üzerindeki işaretle takip edilir.</div>
<div class="r3k" style="grid-template-columns:1fr 1fr 1fr">{ff}{fw}{fh}</div>
<div class="row" style="align-items:flex-start;gap:4mm;margin-top:1.4mm"><div style="flex:40"><div class="gh"><b>Ön eğim nasıl verilir?</b> şema, ölçekli değil</div>{bend_svg()}</div>
<div style="flex:100"><div class="gh"><b>Bypass: adım adım</b> {ev4('ED')} derleme ve uzman görüşü</div>{seq}</div></div>"""
page(KICK9, "9.4–9.5", "Basamağı geçmek (bypass): ön eğimli K-eğe", body, "F–H özgün 3B modeldir. " + BLK9)

pg = "9.5"
body = std10([
    f"Basamak dış duvarda bir cep oluşturur; orijinal lümen iç tarafta ve genellikle koronale yakın bir açıyla devam eder{cite(BER)}. Düz eğe cebe, iç duvara bakan eğimli uç lümene girer.",
    "Ön eğimli eğe basamak derinliğinde takılmadan biraz daha ilerler; stop yönü değiştirilince “yakalama” hissi; apeks bulucuda değer değişimi.",
    "Bypass sırasında yeni basamak açmamak için zorlamamak, eğeyi döndürerek ilerletmemek; NiTi döner alete ancak #15 ile tam boy elde edilince geçmek.",
    "#06, #08, #10 ve #15 paslanmaz çelik K-eğe (21 veya 25 mm), eğe bükücü, yön işaretli stop, EDTA jel, NaOCl, apeks bulucu, mikroskop.",
    "Şekil F–H ve 6 adım. Yanlış yön: Şekil G.",
    "<b>Doğru:</b> eğim iç duvara, küçük genlik, sabır, sık radyografi. <b>Yanlış:</b> eğim dış duvara (G), büyük eğe, saat yönünde çevirerek zorlamak.",
    "Basamağa ulaşınca eğeyi çıkarıp yeniden eğim vermemek; tam boy bulunduktan sonra eğeyi çıkarıp yolu kaybetmek; hemen büyük NiTi ile ilerlemek.",
    "Endikasyon: basamak derinliğinde orijinal kanalın varlığı ve yeterli eğe kontrolü. Risk: yeni basamak, perforasyon, eğe kırılması. Sevk: birkaç dikkatli denemede geçilemiyorsa 9.6.",
    "Yayımlanmış güvenilir CC BY klinik bypass vakası bulunamadı; Şekil E ex vivo bir çalışmadır. Klinik vaka görselleri sonraki partilerde eklenecektir.",
    f"Teknik derleme ve uzman görüşüne dayanır {ev4('ED')}{cite(JAF)}. Akrilik blokta yapay basamak düzeltme çalışması (Ünlü 2023) laboratuvar verisidir{cite(UNL)} {ev4('VIT')}.",
], "Bypass: standart klinik anlatım")
body += f"""<div class="labw" style="margin-top:2mm"><b>Laboratuvar ≠ klinik</b> Ünlü ve ark., VDW eğitim bloklarında (yarıçap 5 mm, 55°) yapay basamağı el eğesiyle geçtikten sonra
iki NiTi sistemini el eğesiyle karşılaştırdı: NiTi sistemler basamağı daha iyi düzeltti, el eğeleri apikalde en fazla taşımaya (transportation) neden oldu{cite(UNL)}.
Reçine blok dentinin sertliğini, anatomisini ve klinik görüşü taklit etmez; bu sonuç klinik başarı oranı değildir.</div>
<div class="gh" style="margin-top:1.4mm"><b>Doğru ve yanlış uygulama</b></div>
<table class="tb"><tr><th>Durum</th><th>Doğru</th><th>Yanlış</th></tr>
{rr9("Eğe seçimi", "#08–#10 paslanmaz çelik, belirgin uç eğimi", "büyük, düz veya NiTi eğe ile bypass denemesi")}
{rr9("Yön", "eğim iç duvara, stop işaretiyle izlenir", "eğim rastgele veya basamağa")}
{rr9("Hareket", "hafif arama + çeyrek tur, 1–2 mm genlik", "saat yönünde zorlamak, apikal baskı")}
{rr9("Boy bulununca", "eğe kanalda kalır, küçük genlikle eğelenir, radyografi", "eğe çıkarılır, yol yeniden kaybolur")}
{rr9("Sonrası", "#15 → kayma yolu → esnek NiTi, patens", "hemen büyük konik döner eğe")}</table>"""
page(KICK9, "9.4–9.5", "Bypass: standart anlatım, laboratuvar kanıtı ve doğru/yanlış", body)

def flow9():
    """decision flow for a suspected ledge (schematic)"""
    B = [("a", 300, 20, "Eğe çalışma boyundan kısa kaldı", "#14283d"), ("b", 300, 92, "Eğe yerindeyken açılı radyografi: basamak?", "#14283d"),
         ("c", 300, 164, "Bypass denemesi: ön eğimli #08–#10, 6 adım (9.4)", "#14283d"),
         ("d", 120, 250, "Geçti: tam boyda şekillendir, basamağı yumuşat, doldur", "#1f7a4a"),
         ("e", 480, 250, "Birkaç dikkatli denemede geçilemedi", "#a8312a"),
         ("f", 340, 336, "Lezyon / semptom yok: basamağa kadar doldur, kaydet, takip", "#8a6a2f"),
         ("g", 620, 336, "Lezyon, semptom veya perforasyon şüphesi: uzmana sevk", "#a8312a")]
    g = ['<defs><marker id="fA" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#46515e"/></marker></defs>']
    W, Hh = 270, 58
    pos = {k: (x, y) for k, x, y, _, _ in B}
    for a, b in (("a", "b"), ("b", "c"), ("c", "d"), ("c", "e"), ("e", "f"), ("e", "g")):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        g.append(f'<line x1="{x1}" y1="{y1 + Hh}" x2="{x2}" y2="{y2 - 2}" stroke="#46515e" stroke-width="1.6" marker-end="url(#fA)"/>')
    for k, x, y, t, col in B:
        words, lines, cur = t.split(), [], ""
        for w_ in words:
            if len(cur) + len(w_) > 28:
                lines.append(cur); cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        g.append(f'<rect x="{x - W / 2}" y="{y}" width="{W}" height="{Hh}" rx="7" fill="#fff" stroke="{col}" stroke-width="1.8"/>')
        for i, ln in enumerate(lines):
            g.append(f'<text x="{x}" y="{y + Hh / 2 + 5 + (i - (len(lines) - 1) / 2) * 15}" font-size="14.5" fill="{col}" text-anchor="middle">{ln}</text>')
    return f'<svg viewBox="-30 10 820 392" style="font-family:Inter;width:100%;height:auto;display:block">{"".join(g)}</svg>'


# ================================================================ 9.6 ledge that cannot be bypassed · prognosis · referral
pg = "9.6"
dec = "".join(rr9(*r) for r in [
    ("Bypass başarılı", "orijinal kanalı tam boyda şekillendir, basamağı yumuşat, kanalı tam boyda doldur", ev4("EO")),
    ("Geçilemiyor, semptom ve lezyon yok", "basamağa kadar temizle ve doldur; durumu kaydet, hastaya bildir, radyografik takip", ev4("ED")),
    ("Geçilemiyor, apikal lezyon var veya semptom sürüyor", "uzmana sevk: mikroskop altında yeniden deneme, cerrahi endodonti değerlendirmesi", ev4("ED")),
    ("Perforasyon şüphesi (kanama, apeks bulucu “0”)", "dur, radyografi / KIBT; tamir için Bölüm 16, sevk", ev4("EO")),
])
body = f"""<div class="intro">Her basamak geçilemez. Karar, orijinal kanalın kalan kısmının durumuna, periapikal bulgulara ve hekimin deneyimine göre verilir.
Hastaya durum açıkça anlatılır ve kayda geçirilir.</div>
<div class="stats s3" style="margin-top:1mm"><div class="stat"><span class="num">%86,8</span><span>yeniden tedavide başarı: kanal morfolojisi korunmuş dişler<br/><span class="src">prospektif kohort, 452 diş, 24 ay{cite(GOR)}</span></span></div>
<div class="stat"><span class="num">%47</span><span>yeniden tedavide başarı: morfolojisi değişmiş dişler (basamak, taşıma, perforasyon)<br/><span class="src">aynı kohort{cite(GOR)}</span></span></div></div>
<div class="note" style="margin-top:1.4mm"><b>Yorum</b> Bu fark tek merkezli bir kohortta gözlenmiştir; “değişmiş morfoloji” basamağı, taşımayı ve perforasyonu birlikte içerir.
Yine de orijinal kanal yolunun korunmasının prognoz için önemli olduğunu gösterir {ev4('EO')}.</div>
<div class="gh" style="margin-top:1.4mm"><b>Karar akışı</b> şema {ev4('ED')} uzman görüşü</div><div style="width:150mm;margin:0 auto">{flow9()}</div>
<div class="gh" style="margin-top:1.4mm"><b>Karar tablosu</b></div>
<table class="tb"><tr><th>Durum</th><th>Yaklaşım</th><th>Kanıt</th></tr>{dec}</table>
<div class="labw" style="margin-top:2mm"><b>Uzman koşulu</b> Geçilemeyen basamakta mikroskop altında yeniden deneme, ultrasonik düzeltme ve cerrahi endodonti uzman eğitimi
gerektirir; bu atlasta ayrıntıları uzman gözetiminde eğitim amacıyla verilir.</div>"""
page(KICK9, "9.6", "Geçilemeyen basamak, prognoz ve sevk", body)

# ================================================================ Chapter 9 pearls
c9p = [
    ("Eğri kanalda her zaman ön eğimli küçük eğeyle başlayın; eğe kısa kalırsa zorlamayın, durun ve ölçün.", "EO"),
    ("Büyük ve düz eğeyi eğri kanalda zorlamak; eğe boyunu atlamak; patens ve rekapitülasyon yapmamak; kuru kanalda çalışmak.", "EO"),
    (f"Sert eğe eğrinin dış duvarını keser{cite(JAF)}; en güçlü risk etkeni kanal eğriliğidir{cite(GRE)}.", "EO"),
    ("Sıkışma hissi yerine sert durma, kısa kalan eğe, kanal hattından sapan uç: eğe yerindeyken açılı radyografi alın.", "EO"),
    ("Düz hat giriş, ön eğim, kayma yolu, bol irrigasyon ve EDTA jel, tam boyda şekillendirme.", "EO"),
    (f"#08–#10 K-eğe, son 2 mm’de 45° eğim, iç duvara çevrilmiş uç, küçük genlik{cite(JAF)}; boy bulununca eğeyi kanaldan çıkarmayın.", "ED"),
    (f"Birkaç dikkatli denemede geçilemiyorsa, lezyon varsa veya perforasyon şüphesi doğduysa sevk edin; değişmiş morfoloji prognozu düşürür{cite(GOR)}.", "EO"),
]
page("BÖLÜM 9 · KLİNİK PÜF NOKTALARI", "9", "Bölüm 9 klinik püf noktaları: basamak",
     '<div class="intro">Basamak, eğri kanallarda en sık görülen işlem hatasıdır. Önlemek, geçmekten; geçmek, kaybedilmiş bir kanalı yönetmekten kolaydır.</div>'
     + pearls(c9p))

# ================================================================ Chapter 9 references
items = []
for i, d in enumerate(USED, 1):
    r_ = REFS[d]
    au = ", ".join(r_["authors"][:6]) + (", ve ark." if len(r_["authors"]) > 6 else "")
    items.append(f'<li><span class="rn">{i}</span>{H.escape(au)}. {H.escape(r_["title"])} <i>{r_["journal"]}</i> {r_["year"]};{r_["volume"]}'
                 f'{"(" + r_["issue"] + ")" if r_["issue"] else ""}:{r_["pages"]}. <a href="https://doi.org/{d}">doi:{d}</a> · PMID {r_["pmid"]}</li>')
items.append('<li><span class="rn">–</span>Berman LH, Hargreaves KM (ed.). <i>Cohen’s Pathways of the Pulp</i>, 12. baskı. Elsevier, 2021: temizleme ve şekillendirme, işlem hataları (ders kitabı).</li>')
items.append('<li><span class="rn">–</span>Rotstein I, Ingle JI (ed.). <i>Ingle’s Endodontics</i>, 7. baskı. PMPH USA, 2019: işlem hataları ve yönetimi (ders kitabı).</li>')
page("BÖLÜM 9 · KAYNAKÇA", "", "Bölüm 9 kaynakçası", f'<ol class="refs">{"".join(items)}</ol><div class="note">Tüm DOI’ler PubMed kayıtlarıyla doğrulanmıştır. Ders kitapları genel klinik bilgi için kaynak gösterilmiştir; görselleri kullanılmamıştır.</div>')
USED[:] = _CH9_BEFORE + [d for d in USED if d not in _CH9_BEFORE]
