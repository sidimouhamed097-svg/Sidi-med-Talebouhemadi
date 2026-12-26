# Batch-2 pages, exec'd inside build_b2.py (shares its namespace: page, fig, cite, REFS, write, lic, ...).
# Chapter 1 clinical pearls + Chapter 23.1 manual loop technique (training model) + 23.1 references.
# Content rule: low-evidence techniques are flagged, handmade devices are shown on training models only.

LOOP = os.environ.get("LOOP_DIR", R)
if not REFS["10.1186/s12903-026-10208-6"]["pages"]:
    REFS["10.1186/s12903-026-10208-6"]["pages"] = "2452"  # article number (online-only journal)
ESE = "10.1111/iej.13974"


def ev(code):
    return f'<span class="bd2 {BADGE[code][1]}">{BADGE[code][0]}</span>'


def pearls(items):
    """7-field clinical pearls block; items = [(text, evidence code, cites)] in T.PEARLS order"""
    cells = []
    for i, ((txt, e), head) in enumerate(zip(items, T.PEARLS), 1):
        cells.append(f'<div class="pl"><div class="plh"><span class="pn2">{i}</span>{head}{ev(e)}</div><div class="plb">{txt}</div></div>')
    return f'<div class="pls">{"".join(cells)}</div>'


# ================================================================ Chapter 1 · clinical pearls
c1 = [
    ("Her dişe “bir kanal fazlası olabilir” varsayımıyla başlayın. Mandibular kesici ve premolarlarda ikinci kanal, maksiller molarlarda MB2 "
     f"istisna değil, sık görülen bir varyasyondur{cite(V)}. Ortoradyal filme ek olarak 20–30° açılı ikinci bir film çekin.", "EO"),
    ("Giriş kavitesini “kron şekline göre küçük” açmak (lingual omuz bırakmak); tek kanal bulunca aramayı bırakmak; çalışma boyunu radyografik "
     f"apekse göre almak. Majör foramen anatomik apeksten ortalama ≈ 0,5–0,6 mm uzaktadır{cite(KUT)} (bu atlastaki üç mikro-BT "
     "örneğinde 0,80–0,84 mm).", "EO"),
    ("Atlanan kanal temizlenmez ve şekillendirilmez; içindeki mikroorganizmalar periapikal enflamasyonu sürdürür. Foramenin apeksten sapması "
     "fark edilmezse eğe foramenden taşar (aşırı şekillendirme) ya da kısa kalır.", "EO"),
    ("Radyografide eğe kökün merkezinde değilse ya da kanal görüntüsü kökün ortasında aniden kayboluyorsa kanal ikiye ayrılıyor olabilir. "
     "Pulpa odası tabanında kanama noktası ve koyu çizgiler (dentin haritası) ek orifisi gösterir. Bu bulguların dayanağı klinik deneyim ve uzman görüşüdür.", "ED"),
    ("İki açılı preoperatif film, büyütme (lup/mikroskop), dişin tipik varyasyonlarını bilerek giriş kavitesinin planlanması. Şüpheli "
     f"vakada sınırlı alan KIBT{cite(ESE)}.", "EY"),
    ("Kaviteyi atlanan kanal yönüne genişletme, ultrasonik uçla tabanı temizleme, açılı film veya KIBT ile doğrulama; yeniden tedavide "
     "atlanan kanalı mutlaka arayın.", "EO"),
    ("C-şekilli kanal, radix, ileri kalsifikasyon, apikal deltada taşan dolgu riski veya kanal 2/3’te bulunamıyorsa: işlemi durdurun, "
     "mevcut durumu belgeleyin ve endodonti uzmanına sevk edin (AAE vaka zorluk formu).", "EO"),
]
page("BÖLÜM 1 · KLİNİK PÜF NOKTALARI", "1", "Bölüm 1 klinik püf noktaları: anatomiden kliniğe",
     '<div class="intro">Kök kanal anatomisinin klinikteki karşılığı: atlanan kanal, yanlış çalışma boyu ve gereksiz dentin kaybı. '
     'Her başlıktaki etiket, önerinin dayandığı kanıt düzeyini gösterir.</div>' + pearls(c1)
     + '<div class="note" style="margin-top:3mm"><b>Uyarı</b> Klinik püf noktaları ders kitabı ve kılavuz bilgisinin yerini almaz; '
       'deneyime dayalı ipuçları “KANIT: DÜŞÜK” olarak işaretlenmiştir.</div>')

#@@PART2
# ================================================================ Chapter 23 · opener for 23.1
C1_USED = list(USED)
USED.clear()  # chapter 23 has its own reference list
ROIG, MAH, THO = "10.1016/S0099-2399(83)80193-9", "10.4103/JCDE.JCDE_844_24", "10.7759/cureus.115469"
TER06, TER07, SUT, WARD = "10.1016/j.joen.2005.12.009", "10.1016/j.joen.2006.12.018", "10.1111/j.1365-2591.2004.00916.x", "10.1097/00004770-200311000-00017"
MAD, PAN, SPI, MOH = "10.1016/j.joen.2012.12.033", "10.1016/j.joen.2009.12.029", "10.1097/01.don.0000164127.62864.7c", "10.1186/s12903-026-10208-6"
WEF, HUL, HAS = "10.1016/j.joen.2026.07.009", "10.1111/j.1600-9657.1993.tb00278.x", "10.1186/s12903-024-05370-8"
KICK = "BÖLÜM 23 · İLERİ PÜF NOKTALARI VE EL YAPIMI TEKNİKLER"
LABTAG = '<div class="labw"><b>EĞİTİM MODELİ</b> Bu sayfadaki el yapımı cihaz ve şeffaf blok görselleri laboratuvar gösterimidir; hasta üzerinde uygulanabilir, doğrulanmış standart bir yöntem değildir.</div>'


def lplate(name, out, wmm, crop=True, dark=True):
    js = json.load(open(os.path.join(LOOP, name + ".json")))
    f = os.path.join(LOOP, name + ".png")
    if dark:
        im = composite([f])
        im, off = autocrop(im, f) if crop else (im, (0, 0))
    else:
        im, off = Image.open(f).convert("RGB"), (0, 0)
    sz = write(im, out, wmm)
    return sz, {k: (v[0] - off[0], v[1] - off[1]) for k, v in js["anchors"].items()}


def lab_fig(name, out, wmm, labels, cap, dark=True, fs=7.2, extra_tags=("LAB",)):
    sz, a = lplate(name, out, wmm, dark=dark)
    lbs = [(t, a[k], sd) for t, k, sd in labels if k in a]
    lic(out, pg, "3B", out, "Özgün 3B model (bu atlas için üretildi)", "—", "—")
    return fig(out, sz, lbs, wmm, "3B", cap, fs, dark=dark, tags=extra_tags), sz, a


pg = "23.1"
# ---------------------------------------------------------------- 23.1 a · principle, materials, safety frame
fm, _, _ = lab_fig("loop_mat", "c23_mat.jpg", 118,
                   [("1 ml enjektör", "syringe", "L"), ("metal kanül (27 G)", "needle", "L"), ("Luer göbeği", "hub", "R"), ("ince paslanmaz çelik tel", "wire", "R")],
                   "<b>A</b> Malzemeler (özgün 3B, gerçek boyutlarında). Tel ve kanül birbirine göre seçilir: telin iki ucu kanül lümenine birlikte sığmalıdır.")
mat_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
    ("Enjektör (1–2 ml)", "Gövde tutamak görevi görür; tel uçları pistona sarılarak gerdirilir.", "Tek kullanımlıktır; otoklava girmez."),
    ("Metal kanül (25–27 G)", "Kanala ve staging platforma sığacak dış çap; ucu körleştirilir.", f"Klinik çalışmada 27 G kanül bildirilmiştir{cite(MAH)}."),
    ("Paslanmaz çelik tel", "İnce, esnek ama kopmayacak dayanımda; iki kat hâlinde lümenden geçer.", "Tel kalınlığı için doğrulanmış bir standart yoktur."),
    ("Hemostat / pens", "Tel uçlarını kavrayıp gerdirmek için alternatif.", "Steril alet kullanılmalıdır."),
    ("Mikroskop + ultrasonik uç", "Parça başını serbestleştirmek ve loop’u görerek yerleştirmek için.", f"Başarının ön koşuludur{cite(WARD, TER06)}."),
])
body = f"""<div class="intro">Loop (tel ilmek) tekniğinde ince bir tel, metal bir kanülün ucunda küçük bir ilmek oluşturur. İlmek, çevresi açılmış kırık
parçanın koronal ucuna geçirilir, tel uçları çekilerek sıkıştırılır ve parça kanal ekseninde geri çekilir. İlk kez basit bir yardımcı yöntem olarak
tanımlanmıştır{cite(ROIG)}; bugün ultrasonik yöntem başarısız olduğunda veya parça başı serbestleştirildiğinde kullanılan tamamlayıcı bir yöntemdir{cite(MAD, SUT)}.</div>
<div class="g231">{fm}<div class="col">
 <div class="evbox"><div class="tt">Kanıt düzeyi</div>{ev('ED')} <b>El yapımı loop:</b> teknik not ve olgu sunumları{cite(ROIG, THO)}; tek merkezli klinik seri{cite(MAH)}.<br/>
 {ev('EO')} <b>Ticari loop sistemleri:</b> laboratuvar karşılaştırmaları ve klinik seriler{cite(TER06, TER07, MOH, WEF)}.<br/>
 Kırık eğe yönetimi için yüksek düzeyde kanıt yoktur; kılavuz niteliğinde bir protokol oluşturulmamıştır{cite(MAD)}.</div>
 <div class="tip"><div class="tt">Güvenlik çerçevesi</div>El yapımı cihazların biyouyumluluğu, sterilizasyonu ve tel dayanımı doğrulanmamıştır.
 Bu bölüm tekniği <b>şeffaf eğitim bloklarında ve çekilmiş dişlerde</b> öğretmek için hazırlanmıştır. Hasta üzerinde uygulama yalnızca uzman gözetiminde,
 ticari/onaylı alternatifler değerlendirildikten sonra ve hastanın aydınlatılmış onamıyla düşünülebilir.</div></div></div>
<div class="gh" style="margin-top:3mm"><b>Malzemeler ve özellikleri</b></div>
<table class="tb"><tr><th>Malzeme</th><th>Özellik / görev</th><th>Not</th></tr>{mat_rows}</table>"""
page(KICK, "23.1", "Manuel loop tekniği: ilke, malzemeler ve güvenlik çerçevesi", LABTAG + body,
     notes="Tüm 3B görseller bu atlas için üretilmiş özgün modellerdir; ölçüler tipik ürün boyutlarına göre modellenmiştir.")

# ---------------------------------------------------------------- 23.1 b · preparation steps
steps = [
    ("loop_p1", "c23_p1.jpg", [("orijinal bizote uç", "bev", "L"), ("körleştirilmiş uç", "blunt", "R")],
     "Kanül ucunun hazırlanması",
     "Kanülün keskin bizote ucu kesilip düzeltilir (körleştirilir). Böylece uç kanal duvarını kesmez ve tel lümenden çıkarken sıyrılmaz. Ucun çapaksız olduğu büyütmeyle kontrol edilir."),
    ("loop_p2", "c23_p2.jpg", [("kanül ucu", "tip", "L"), ("telin büküm noktası", "bight", "R"), ("iki uç lümende", "lumen", "L")],
     "Telin iki kat geçirilmesi",
     "Tel ortasından ikiye katlanır; iki serbest ucu kanül ucundan girilip göbeğe kadar ilerletilir. Uçta bir ilmek kalır."),
    ("loop_p3", "c23_p3.jpg", [("kanül ucu", "tip", "L"), ("ilmek (≈ 1 mm)", "loop", "R")],
     "İlmeğin boyutlandırılması ve açılandırılması",
     "Uçlar çekilerek ilmek parça başından biraz büyük olacak şekilde küçültülür ve kanül eksenine yaklaşık dik açıyla bükülür; ilmek düzlemi kanal eksenine bakar."),
    ("loop_p4", "c23_p4.jpg", [("ilmek", "loop", "R"), ("kanül", "cannula", "R"), ("tel uçları pistona sarılı", "wrap", "L"), ("piston", "plunger", "L")],
     "Montaj ve gerdirme",
     "Tel uçları göbek ve gövdeden geçirilip piston çubuğuna sarılır. Piston geri çekildiğinde tel gerilir ve ilmek kapanır. Önce blok dışında açılıp kapanma test edilir."),
]
cells = []
for i, (nm, out, lbs, t, txt) in enumerate(steps, 1):
    w = 88 if nm != "loop_p4" else 186
    f_, _, _ = lab_fig(nm, out, w, lbs, f"<b>{i}</b> {t}", fs=7.0)
    cells.append((f_, t, txt, nm))
grid = "".join(f'<div class="stp">{c[0]}<div class="stx"><span class="sq">{i}</span>{c[2]}</div></div>' for i, c in enumerate(cells[:3], 1))
body = f"""<div class="intro">Hazırlık tamamen laboratuvar ortamında, büyütme altında yapılır. Aşağıdaki adımlar olgu sunumlarında tanımlanan genel ilkeyi
özetler{cite(ROIG, THO, MAH)}; ölçüler ve malzeme seçimi için doğrulanmış bir standart yoktur.</div>
<div class="g3s">{grid}</div>
<div class="stp wide">{cells[3][0]}<div class="stx"><span class="sq">4</span>{cells[3][2]}</div></div>"""
page(KICK, "23.1", "Laboratuvarda aşamalı hazırlık: kanül, tel ve ilmek", LABTAG + body)

# ---------------------------------------------------------------- 23.1 c · mechanism (open / cinched)
fo, _, _ = lab_fig("loop_open", "c23_open.jpg", 90, [("ilmek açık", "loop", "L"), ("parçanın serbest başı", "top", "R")],
                   "<b>A</b> Açık ilmek, oluk içinde serbest kalan parça başının etrafına geçirilir.", dark=False)
ft, _, _ = lab_fig("loop_tight", "c23_tight.jpg", 90, [("ilmek sıkıştırıldı", "loop", "L"), ("parça", "top", "R")],
                   "<b>B</b> Tel çekilince ilmek parçanın gövdesini başın hemen altından kavrar.", dark=False)
body = f"""<div class="intro">İlmek, ancak parçanın koronal ucu çevresindeki dentin uzaklaştırılıp birkaç milimetre serbest kaldığında tutunabilir.
Bu nedenle loop tekniği tek başına değil, staging platform ve ultrasonik oluk (trough) hazırlığından sonra uygulanır{cite(WARD, SUT, TER06)}.</div>
<div class="row" style="align-items:flex-start">{fo}{ft}</div>
<div class="g2t">
 <div class="tip"><div class="tt">Açılma ve sıkışma mekanizması</div>Tel uçları gevşekken ilmek kendi esnekliğiyle açık kalır. Uçlar çekildiğinde ilmeğin çevresi
 kısalır, ilmek kanül ucuna doğru çekilir ve parçayı kanül ucuna karşı sıkıştırır. Kavrama, ilmeğin parça başının <b>altına</b> geçmesine bağlıdır: baş serbest değilse ilmek kayar.</div>
 <div class="note"><b>Kuvvetin yönü</b> Çekme kuvveti kanal ekseninde uygulanmalıdır. Açılı çekiş parçayı duvara sıkıştırır, tel kopabilir veya kanal duvarı
 zorlanır. Ticari sistemlerde bu nedenle ince tüp ile ilmek birlikte tasarlanmıştır{cite(TER06)}.</div></div>"""
page(KICK, "23.1", "Mekanizma: ilmeğin açılması ve sıkışması", LABTAG + body,
     notes="Büyütülmüş görünüm (yaklaşık 15×). Kanal içi kırmızı boya ile doldurulmuş şeffaf eğitim bloğu.")

# ---------------------------------------------------------------- 23.1 d · training block sequence
seq = [("blk_s1", "Normal başlangıç: düz bölümde kırık NiTi parçası", [("kırık parça", "top", "R"), ("kanal eğriliği", "curve", "R")]),
       ("blk_s2", "Staging platform ve ultrasonik oluk: baş serbest", [("serbest baş", "top", "R")]),
       ("blk_s3", "Açık ilmek başın üzerine geçirilir", [("ilmek", "loop", "R")]),
       ("blk_s4", "İlmek sıkıştırılır", [("sıkışmış ilmek", "loop", "R")]),
       ("blk_s5", "Parça kanal ekseninde geri çekilir", [("parça", "top", "R")])]
cs = []
for i, (nm, cap, lbs) in enumerate(seq, 1):
    f_, _, _ = lab_fig(nm, f"c23_{nm}.jpg", 36, lbs, f"<b>{i}</b> {cap}", dark=False, fs=6.4)
    cs.append(f_)
f1 = licensed("mohamed2026_PMC13822279_fig1.png", "c23_moh1.jpg", 120)
lic("c23_moh1.jpg", pg, "KLN", "mohamed2026_PMC13822279_fig1.png", kln_cred(MOH, 1, "değiştirilmedi"), "CC BY 4.0", "—")
f4 = licensed("mohamed2026_PMC13822279_fig4.png", "c23_moh4.jpg", 66)
lic("c23_moh4.jpg", pg, "KLN", "mohamed2026_PMC13822279_fig4.png", kln_cred(MOH, 4, "değiştirilmedi"), "CC BY 4.0", "—")
body = f"""<div class="intro">Altı aşamalı anlatım: normal durum → işlem → tespit → çözüm → değerlendirme. Şeffaf blokta her aşamada ilmek ve parça
doğrudan görülür; klinikte aynı aşamalar mikroskop ve radyografi ile izlenir.</div>
<div class="r5">{''.join(cs)}</div>
<div class="gh" style="margin-top:3mm"><b>Gerçek in vitro görüntüler</b> {ev('VIT')} çekilmiş insan molarlarında, yayımlanmış çalışma{cite(MOH)}</div>
<div class="row" style="align-items:flex-start">
 <figure class="f" style="flex:120"><div class="im wt" style="aspect-ratio:{f1[0]}/{f1[1]}"><img src="../figures/ch1/c23_moh1.jpg"/>{badge('KLN')}</div>
 <figcaption><b>6</b> Staging platform öncesi ve sonrası. {kln_cred(MOH, 1, "değiştirilmedi")}</figcaption></figure>
 <figure class="f" style="flex:66"><div class="im wt" style="aspect-ratio:{f4[0]}/{f4[1]}"><img src="../figures/ch1/c23_moh4.jpg"/>{badge('KLN')}</div>
 <figcaption><b>7</b> A 360° ultrasonik oluk, B ticari loop (LeoPen) parça başında. {kln_cred(MOH, 4, "değiştirilmedi")}</figcaption></figure></div>
<div class="note" style="margin-top:2mm"><b>Laboratuvar sonuçları</b> Aynı çalışmada çıkarma başarısı loop + ultrasonik %88,9, yalnız ultrasonik %66,7 (fark anlamlı değil),
XP-Endo Shaper %11,1 bulunmuştur; işlem süreleri yaklaşık 20–25 dakikadır{cite(MOH)}. Küçük örneklemli in vitro sonuçlar klinik başarıya doğrudan aktarılamaz.</div>"""
page(KICK, "23.1", "Şeffaf kanal modelinde kırık eğenin yakalanması ve çıkarılması", LABTAG + body)

# ---------------------------------------------------------------- 23.1 e · failures
fails = [("blk_f1", "Parça tamamen eğrilik ötesinde", [("eğrilik", "curve", "R"), ("parça", "top", "R")],
          f"Düz erişim yoktur; ilmek parçaya ulaşamaz, zorlama basamak ve perforasyon yaratır. Ward ve ark.: parçanın bir kısmı düz bölümde ise başarı yüksektir, tamamen eğrilik ötesinde ise başarı düşer ve hasar artar{cite(WARD)}."),
         ("blk_f2", "Baş serbestleştirilmeden ilmek takılır", [("ilmek kayıyor", "slip", "R")],
          "Oluk açılmadığında ilmek parçanın başında tutunamaz ve sıkıştırılınca kayar. Tekrarlanan girişimler zaman kaybettirir ve dentini inceltir."),
         ("blk_f3", "Parça apikale itilir", [("apikale itilen parça", "top", "R")],
          f"Kanül veya ilmek parçanın üzerine bastırılırsa parça daha derine, hatta foramenden dışarı itilebilir. Uzayan işlem süresi başarıyı azaltır{cite(SUT)}.")]
fc = []
for i, (nm, cap, lbs, txt) in enumerate(fails, 1):
    f_, _, _ = lab_fig(nm, f"c23_{nm}.jpg", 58, lbs, f"<b>{'ABC'[i - 1]}</b> {cap}", dark=False, fs=6.6)
    fc.append(f'<div class="stp">{f_}<div class="stx">{txt}</div></div>')
cmp_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
    ("El yapımı loop (enjektör–kanül–tel)", "Ucuz, kolay erişilir; boyut serbestçe ayarlanır. Dayanım, sterilizasyon ve biyouyumluluk doğrulanmamış; uç kalitesi kişiye bağlı.", f"{ev('ED')} teknik not, olgu{cite(ROIG, THO)}; klinik seri{cite(MAH)}"),
    ("Ticari loop (ör. Terauchi FRS, LeoPen)", "Standart tel ve mikrotüp, ergonomik tutamak; maliyetli. Loop + ultrasonik birlikte kullanılır.", f"{ev('EO')} laboratuvar ve klinik{cite(TER06, TER07, MOH)}"),
    ("Ultrasonik yöntem (+ staging platform)", "İlk tercih edilen yöntem; dentin kaybı ve ısı riski, eğrilik ötesinde sınırlı.", f"{ev('EO')} klinik seriler{cite(SUT, WARD)}"),
    ("Tüp teknikleri (Masserann, mikrotüp, modifiye tüp)", "Parça başına tüp geçirilip kavranır; geniş tüpler fazla dentin kaldırır.", f"{ev('EO')} laboratuvar ve klinik{cite(TER07, WEF, HUL)}"),
])
body = f"""<div class="intro">Başarısız girişimlerin çoğu teknik hatadan değil, yanlış vaka seçiminden kaynaklanır. Aşağıdaki örnekler eğitim bloğunda gösterilmiştir.</div>
<div class="g3s">{''.join(fc)}</div>
<div class="gh" style="margin-top:3mm"><b>Ticari sistemlerle karşılaştırma</b></div>
<table class="tb"><tr><th>Yöntem</th><th>Avantaj / sınırlılık</th><th>Kanıt</th></tr>{cmp_rows}</table>"""
page(KICK, "23.1", "Başarısız uygulama örnekleri ve ticari sistemlerle karşılaştırma", LABTAG + body)

# ---------------------------------------------------------------- 23.1 f · indications, complications, sterilisation, algorithm, pearls
ALG = """<svg class="sem" viewBox="0 0 600 330"><defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="#14283d"/></marker></defs>
<style>.bx{fill:#fff;stroke:#14283d;stroke-width:1.4}.bq{fill:#eef3f8;stroke:#14283d;stroke-width:1.4}.bo{fill:#e8f3ec;stroke:#2f7a5b;stroke-width:1.6}.br{fill:#f8efee;stroke:#a8312a;stroke-width:1.6}
.tx{font-family:Inter;font-size:12.5px;fill:#14283d;text-anchor:middle}.tl{font-family:Inter;font-size:11px;fill:#8a6a2f;font-weight:700}.ln{stroke:#14283d;stroke-width:1.3;fill:none;marker-end:url(#ar)}</style>
<rect class="bq" x="200" y="6" width="200" height="40" rx="6"/><text class="tx" x="300" y="23">Parça nerede? Radyografi / KIBT</text><text class="tx" x="300" y="39">+ mikroskopta görülüyor mu?</text>
<path class="ln" d="M240,46 L110,84"/><path class="ln" d="M360,46 L490,84"/>
<text class="tl" x="120" y="66">Düz bölümde / kısmen eğrilikte</text><text class="tl" x="390" y="66">Tamamen eğrilik ötesi</text>
<rect class="bq" x="10" y="86" width="200" height="40" rx="6"/><text class="tx" x="110" y="103">Bypass edilebiliyor mu?</text><text class="tx" x="110" y="119">(önceden eğilmiş ince K-eğe)</text>
<rect class="bq" x="390" y="86" width="200" height="40" rx="6"/><text class="tx" x="490" y="103">Kanal parçanın koronaline kadar</text><text class="tx" x="490" y="119">temizlenebiliyor mu?</text>
<path class="ln" d="M60,126 L60,170"/><path class="ln" d="M160,126 L220,170"/>
<text class="tl" x="20" y="152">Evet</text><text class="tl" x="196" y="152">Hayır</text>
<rect class="bo" x="0" y="172" width="135" height="48" rx="6"/><text class="tx" x="67" y="192">Bypass + şekillendirme,</text><text class="tx" x="67" y="208">parça dolguya dahil</text>
<rect class="bx" x="150" y="172" width="170" height="48" rx="6"/><text class="tx" x="235" y="192">Staging platform +</text><text class="tx" x="235" y="208">ultrasonik (+ loop/tüp)</text>
<path class="ln" d="M235,220 L235,256"/>
<rect class="bq" x="140" y="258" width="190" height="40" rx="6"/><text class="tx" x="235" y="275">Çıktı mı? Süre / dentin</text><text class="tx" x="235" y="291">kaybı sınırında mı?</text>
<path class="ln" d="M490,126 L490,172"/><text class="tl" x="500" y="152">Evet / lezyon yok</text>
<rect class="bo" x="400" y="172" width="190" height="48" rx="6"/><text class="tx" x="495" y="192">Parçayı bırak, koronaline</text><text class="tx" x="495" y="208">kadar doldur, takip et</text>
<path class="ln" d="M330,280 L400,280"/><rect class="br" x="402" y="256" width="190" height="56" rx="6"/>
<text class="tx" x="497" y="276">Hayır → dur, belgele,</text><text class="tx" x="497" y="292">uzmana sevk / cerrahi</text><text class="tx" x="497" y="306">seçeneği</text></svg>"""
ind = """<div class="ic"><div class="tt">Endikasyon</div>Parçanın koronal ucu düz bölümde veya eğriliğin başında; staging platform ve oluk ile en az ~1–2 mm serbestleştirilebilen baş; ultrasonik yöntemle gevşeyen ama çıkmayan parça; mikroskop ve deneyim mevcut.</div>
<div class="ic"><div class="tt">Kontrendikasyon</div>Parça tamamen eğrilik ötesinde veya apikal üçlüde; ince kök (ör. mandibular molar mezyal kökü) — strip perforasyonu riski; görüş yok; operatör deneyimsiz; ticari/onaylı alternatif mevcut ve uygun.</div>
<div class="ic"><div class="tt">Komplikasyonlar</div>Aşırı dentin kaybı ve kök zayıflaması, strip/lateral perforasyon, basamak, parçanın apikale itilmesi, tel kopması ve kanalda ikinci yabancı cisim, ultrasonik ısı, uzayan işlem süresi.</div>
<div class="ic st"><div class="tt">Sterilizasyon ve cihaz güvenliği</div>Plastik enjektör otoklavlanamaz; el yapımı montajın tamamının steril olduğu doğrulanamaz. Kanül ve tel tek kullanımlıktır, tekrar kullanılmaz. Tel dayanımı test edilmemiştir: kopma riski hasta güvenliğini doğrudan etkiler. Hasta uygulamasında cihaz mevzuatı ve kurum kuralları geçerlidir.</div>"""
c23 = [
    ("Önce parçayı görün: büyütme olmadan loop denenmez. Önce staging platform, sonra ultrasonik oluk; loop en son ve yalnızca baş serbest kaldığında.", "EO"),
    ("Baş serbestleşmeden ilmek takmak, açılı çekmek, süre sınırı koymadan devam etmek, ince kökte oluğu derinleştirmek.", "ED"),
    ("İlmek başın altına geçmezse kayar; açılı kuvvet parçayı duvara sıkıştırır; derin oluk kökü inceltir.", "EO"),
    (f"Ara radyografi: parçanın konumu değişti mi, apikale gitti mi? Kanama veya ani ağrı perforasyon belirtisi olabilir.", "EO"),
    (f"Eğeyi yorulmadan değiştirin, kayma yolu oluşturun; döner aletleri eğri kanalda zorlamayın. Kırılma bir kez olduysa kayıt altına alın{cite(SUT)}.", "EO"),
    (f"Bypass, ultrasonik, loop/tüp veya parçayı bırakıp koronaline kadar doldurma. Lezyon yoksa kalan parça prognozu anlamlı düşürmez{cite(SPI, PAN)}.", "EY"),
    ("İşlem ~45 dakikayı aşıyor, kök duvarı inceliyor, parça hareket etmiyor veya eğrilik ötesine gidiyorsa: durdurun, hastayı bilgilendirin, sevk edin.", "ED"),
]
body = f"""<div class="g2t"><div class="col">{ind}</div><div class="col"><div class="gh"><b>Klinik karar algoritması</b> çıkar · bypass et · bırak{cite(MAD, WARD)}</div>
<div class="semw sm">{ALG}</div>
<div class="note">Süre sınırı ve sevk ölçütleri kişisel deneyime dayalı önerilerdir; parça bırakıldığında hasta bilgilendirilmeli ve kayıt tutulmalıdır.</div></div></div>
<div class="gh" style="margin-top:3mm"><b>23.1 klinik püf noktaları</b></div>{pearls(c23)}"""
page(KICK, "23.1", "Endikasyon, komplikasyon, güvenlik ve karar algoritması", body,
     notes="Algoritma Madarati ve ark. 2013 ile Ward ve ark. 2003’ten özetlenmiş özgün şemadır (SEM).")

# ---------------------------------------------------------------- 23.1 references
items = []
for i, d in enumerate(USED, 1):
    rr = REFS[d]
    au = ", ".join(rr["authors"][:3]) + (" et al" if len(rr["authors"]) > 3 else "")
    tag = {ROIG: " · teknik not", THO: " · olgu sunumu", MAH: " · görsel lisansı uygun değil, yalnızca atıf", HAS: ""}.get(d, "")
    items.append(f'<li><span class="rn">{i}</span>{au}. {rr["title"]} <i>{rr["journal"]}</i> {rr["year"]};{rr["volume"]}'
                 f'{"(" + rr["issue"] + ")" if rr["issue"] else ""}:{rr["pages"]}. <a href="https://doi.org/{d}">doi:{d}</a> · PMID {rr["pmid"]}{tag}</li>')
page(KICK + " · KAYNAKÇA", "", "Bölüm 23.1 kaynakçası",
     f'<ol class="refs">{"".join(items)}</ol><div class="note">Tüm DOI’ler PubMed kayıtlarıyla doğrulanmıştır. Ders kitapları: Berman LH, Hargreaves KM. '
     '<i>Cohen’s Pathways of the Pulp</i>; Rotstein I, Ingle JI. <i>Ingle’s Endodontics</i> (kırık alet ve yeniden tedavi bölümleri).</div>')
USED[:] = C1_USED + [d for d in USED if d not in C1_USED]  # all refs for the licence/ref bookkeeping
