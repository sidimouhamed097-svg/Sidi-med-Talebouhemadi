# Batch-4 pages: Chapter 2 (clinical examination, pulp testing, diagnosis, case difficulty), exec'd in build_b4.py
# after the Chapter 1 reference page. Own reference list (USED is saved and restored).
C2D = os.environ.get("C2_DIR", os.path.join(R, "c2"))
KICK2 = "BÖLÜM 2 · KLİNİK MUAYENE, TEŞHİS VE VAKA SEÇİMİ"
_CH_BEFORE = list(USED)
USED.clear()
MAI, JES, PET, MEJ = "10.1016/j.joen.2018.01.021", "10.1016/j.joen.2013.11.009", "10.1111/j.1600-9657.1999.tb00769.x", "10.1111/j.1365-2591.2012.02016.x"
ALG, YAN, BEN, TSE = "10.1111/iej.12611", "10.3290/j.qi.a41498", "10.14219/jada.archive.1989.0096", "10.1016/j.joen.2010.05.003"
JON, FUL, GLI, ABB = "10.1097/00004770-200207000-00011", "10.1111/j.1600-0722.1976.tb00491.x", "10.1016/j.joen.2009.09.029", "10.1111/j.1834-7819.2007.tb00522.x"
ESE3 = "10.1111/iej.13974"
SAR, PAT, NIX = "10.1002/ccr3.8049", "10.3390/ijerph19159599", "10.1016/j.joen.2010.06.020"
MCT11 = ("Diş: maksiller santral kesici (11), Melbourne Dental School mikro-BT modeli (Sketchfab 4db3d1aa…), CC BY 4.0; "
         "pamuk pelet, pens, EPT probu ve diş eti bu atlas için modellendi.")


def ev4(code):
    return f'<span class="bd2 {BADGE[code][1]}">{BADGE[code][0]}</span>'


def c2fig(name, wmm, labels, cap, letter, fs=8.0, tags=()):
    sz, a, _ = vplate(C2D, name, f"{name}.jpg", wmm)
    lbs = [(t, a[k], sd) for t, k, sd in labels if k in a]
    return fig(f"{name}.jpg", sz, lbs, wmm, "3B", f"<b>{letter}</b> {cap}", fs, tags=tags)


def acc_chart():
    """dot plot: pooled sensitivity (circle) and specificity (square) of five pulp tests (Mainkar & Kim 2018)"""
    data = [("Soğuk test", .87, .84), ("Elektrikli (EPT)", .72, .93), ("Sıcak test", .78, .67),
            ("Lazer Doppler", .98, .95), ("Puls oksimetri", .97, .95)]
    W, L, Rr, T, rowh = 600, 118, 150, 34, 30
    tr = lambda v: f"{v:.2f}".replace(".", ",")  # noqa: E731
    x = lambda v: L + (v - 0.6) / 0.4 * (W - L - Rr)  # noqa: E731
    H = T + rowh * len(data) + 16
    g = []
    for v in (0.6, 0.7, 0.8, 0.9, 1.0):
        g.append(f'<line x1="{x(v):.1f}" y1="{T - 12}" x2="{x(v):.1f}" y2="{T + rowh * len(data) - 14}" stroke="#e3e7ec" stroke-width="1"/>'
                 f'<text x="{x(v):.1f}" y="{T + rowh * len(data) + 2}" font-size="12" fill="#6a7480" text-anchor="middle">{v:.1f}</text>'.replace(f">{v:.1f}<", f">{str(v).replace('.', ',')}<"))
    for i, (nm, se, sp) in enumerate(data):
        y = T + i * rowh
        g.append(f'<text x="{L - 10}" y="{y + 4.5}" font-size="13" fill="#14283d" text-anchor="end">{nm}</text>'
                 f'<line x1="{x(min(se, sp)):.1f}" y1="{y}" x2="{x(max(se, sp)):.1f}" y2="{y}" stroke="#b9c1cb" stroke-width="2"/>'
                 f'<circle cx="{x(se):.1f}" cy="{y}" r="6" fill="#2756a8" stroke="#fff" stroke-width="2"/>'
                 f'<rect x="{x(sp) - 5.5:.1f}" y="{y - 5.5}" width="11" height="11" fill="#c0392b" stroke="#fff" stroke-width="2"/>'
                 f'<text x="{W - Rr + 14}" y="{y + 4.5}" font-size="12" fill="#46515e">duy. {tr(se)} · özg. {tr(sp)}</text>')
    leg = (f'<circle cx="{L + 6}" cy="10" r="5.5" fill="#2756a8"/><text x="{L + 16}" y="14.5" font-size="12" fill="#14283d">duyarlılık</text>'
           f'<rect x="{L + 100}" y="4.5" width="11" height="11" fill="#c0392b"/><text x="{L + 117}" y="14.5" font-size="12" fill="#14283d">özgüllük</text>')
    return f'<svg class="sem" viewBox="0 0 {W} {H}" style="font-family:Inter">{leg}{"".join(g)}</svg>'


def flow_svg():
    """two-track diagnostic flow: pulp tests -> pulp diagnosis; percussion/palpation/radiograph -> apical diagnosis"""
    def box(x, y, w, h, t, fill="#ffffff", stroke="#c9d2dc", col="#14283d", bold=False):
        lines = t.split("|")
        tx = "".join(f'<text x="{x + w / 2}" y="{y + h / 2 + 4 + (i - (len(lines) - 1) / 2) * 14}" text-anchor="middle" font-size="12" '
                     f'fill="{col}"{" font-weight=\"700\"" if bold else ""}>{ln}</text>' for i, ln in enumerate(lines))
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>{tx}'
    def arr(x1, y1, x2, y2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#7b8794" stroke-width="1.6" marker-end="url(#ah)"/>'
    g = ['<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#7b8794"/></marker></defs>']
    g.append(box(10, 8, 200, 44, "Soğuk test + EPT|(kontrol dişiyle)", "#eef3f9", "#2756a8", bold=True))
    outs = [("normal, kısa yanıt", "Normal pulpa /|geri dönüşümlü pulpitis"), ("uyaran sonrası süren", "Geri dönüşümsüz|pulpitis"), ("yanıt yok", "Pulpa nekrozu|(doğrula: ikinci test)")]
    for i, (a, b) in enumerate(outs):
        y = 72 + i * 58
        g.append(f'<text x="24" y="{y + 26}" font-size="11.5" fill="#46515e">{a}</text>')
        g.append(arr(148, y + 22, 176, y + 22))
        g.append(box(180, y, 170, 44, b))
    g.append(f'<line x1="18" y1="60" x2="18" y2="{72 + 2 * 58 + 22}" stroke="#7b8794" stroke-width="1.4"/>')
    g.append(box(390, 8, 200, 44, "Perküsyon, palpasyon|+ radyografi", "#f9efee", "#c0392b", bold=True))
    outs = [("hassasiyet yok, PDL normal", "Normal apikal|dokular"), ("ağrı ± radyolüsensi", "Semptomatik apikal|periodontitis"),
            ("radyolüsensi, semptom yok", "Asemptomatik apikal|periodontitis"), ("fistül / şişlik", "Kronik / akut|apikal apse")]
    for i, (a, b) in enumerate(outs):
        y = 72 + i * 58
        g.append(f'<text x="404" y="{y + 26}" font-size="11.5" fill="#46515e">{a}</text>')
    g2 = []
    for i, (a, b) in enumerate(outs):
        y = 72 + i * 58
        g2.append(arr(560, y + 22, 588, y + 22))
        g2.append(box(592, y, 170, 44, b))
    g.append(f'<line x1="398" y1="60" x2="398" y2="{72 + 3 * 58 + 22}" stroke="#7b8794" stroke-width="1.4"/>')
    g.append(box(10, 308, 752, 34, "Teşhis = pulpa teşhisi + apikal teşhis  →  tedavi planı", "#14283d", "#14283d", col="#ffffff", bold=True))
    return f'<svg class="sem" viewBox="0 0 772 348" style="font-family:Inter">{"".join(g + g2)}</svg>'


rr4 = lambda a, b, c: f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>"  # noqa: E731

# ================================================================ 2.1 history, examination, bite test
pg = "2.1"
fb = c2fig("c2_bite", 66, [("Tooth Slooth tipi ısırma çubuğu", "cup", "L"), ("tek tüberkül", "cusp", "R")],
           "Isırma testi: çubuğun ucu tek bir tüberküle yerleştirilir, hasta yavaşça ısırır ve bırakır. Tüberküller tek tek test edilir.", "A")
lic("2.1-A", pg, "3B", "c2_bite.jpg", MCT26 + " Isırma çubuğu bu atlas için modellendi.", "CC BY 4.0 (diş modeli)", "yeniden render")
hist = "".join(rr4(a, b, c) for a, b, c in [
    ("Soğuk/sıcakla başlayan, uyaran kalkınca birkaç saniyede geçen ağrı", "geri dönüşümlü pulpitis", "pulpa testi + çürük/restorasyon kontrolü"),
    ("Uyaran kalktıktan sonra süren (lingering), kendiliğinden, gece uyandıran ağrı", "semptomatik geri dönüşümsüz pulpitis", "soğuk test: uzayan yanıt"),
    ("Isırınca, perküsyonda ağrı; pulpa testine yanıt yok", "pulpa nekrozu + semptomatik apikal periodontitis", "perküsyon, palpasyon, radyografi"),
    ("Isırırken ani, keskin ağrı; bırakınca da ağrı", "çatlak diş şüphesi", "tüberkül tüberkül ısırma testi, transilüminasyon"),
    ("Yaygın, yeri belirsiz ağrı; yansıyan ağrı", "pulpitis (yer tespiti zor)", "karşılaştırmalı testler; gerekirse seçici anestezi"),
    ("Şişlik, fistül, yavaş başlangıç", "kronik / akut apikal apse", "fistülden gutta-perka ile iz sürme radyografisi"),
])
body = f"""<div class="intro">Teşhis tek bir testten değil, öykü, muayene ve testlerin birlikte değerlendirilmesinden çıkar. Ağrının başlangıcı, süresi,
tetikleyicisi ve uyaran kalktıktan sonra devam edip etmediği pulpa durumunun en güçlü klinik ipuçlarıdır. Terimler AAE uzlaşı terminolojisini izler{cite(GLI)}.</div>
<div class="g21"><div class="col"><div class="gh"><b>Ağrı öyküsü → olası teşhis → doğrulama</b> {ev4('EO')}</div>
<table class="tb"><tr><th>Hastanın tarifi</th><th>Olası teşhis</th><th>Doğrulayan muayene</th></tr>{hist}</table>
<div class="note" style="margin-top:2mm"><b>Kanıtın sınırı</b> Diş ağrısı ve soğuk/sıcağa anormal yanıtın pulpanın histolojik durumunu belirlemedeki değeri
sistematik derlemede “yetersiz kanıt” olarak değerlendirilmiştir{cite(MEJ)}. Öykü yön gösterir, testler ve radyografi ile doğrulanır.</div></div>
<div class="col">{fb}<div class="stats"><div class="stat"><span class="num">%91,3</span><span>Tooth Slooth ile ağrının yeniden üretilmesi<br/><span class="src">ıslak pamuk rulo: %32,6 · 46 çatlak diş{cite(YAN)}</span></span></div></div></div></div>
<div class="g2t"><div class="tip"><div class="tt">Perküsyon ve palpasyon</div>Önce şüphesiz komşu ve karşı taraf dişini, sonra şüpheli dişi test edin. Perküsyon parmak ucuyla
başlar, gerekirse ayna sapıyla dikey ve yatay yapılır; şiddetli ağrı veren dişte sapla vurulmaz. Palpasyon apeks bölgesindeki vestibülde yapılır; hassasiyet
enflamasyonun kortikal kemiğe ulaştığını düşündürür.</div>
<div class="note"><b>Dikey kök kırığı</b> Kanal tedavili dişte izole, dar ve derin cep, fistül veya “J” şeklinde radyolüsensi dikey kök kırığını düşündürür.
Ancak bu klinik ve radyografik işaretlerin tanı doğruluğu için yeterli kanıt yoktur{cite(TSE)}: kesin tanı çoğu zaman cerrahi görüntüleme ile konur.</div></div>"""
k6 = licensed("sarraf2023_PMC10577159_fig6.jpg", "c21_sar_skin.jpg", 30, (330, 120, 709, 536))
lic("2.1-B", pg, "KLN", "sarraf2023_PMC10577159_fig6.jpg", kln_cred(SAR, "6B", "kırpıldı"), "CC BY 4.0", "kırpma (yalnız yanak lezyonu)")
k1 = licensed("sarraf2023_PMC10577159_fig1.jpg", "c21_sar_rec.jpg", 58)
lic("2.1-D", pg, "KLN", "sarraf2023_PMC10577159_fig1.jpg", kln_cred(SAR, "1", "değiştirilmedi"), "CC BY 4.0", "yok")
case = (f'<div class="case"><div class="ch2">KLİNİK VAKA · yüzde nodül, kaynağı diş {ev4("ED")}</div><div class="cr">'
        + fig("c21_sar_skin.jpg", k6, [], 30, "KLN", "<b>B</b> Yanakta kırmızı nodül", dark=False)
        + fig("c21_sar_rec.jpg", k1, [], 58, "KLN", "<b>C</b> Yeniden tedavi sonrası, 4. ve 12. ay kontrolü", dark=False)
        + f'<div class="ctx">21 yaşında hasta; yanaktaki nodül epidermoid kist, kistik akne ve parotis fistülü olarak tedavi edilmiş, başarısız olmuş. '
        f'Rutin diş muayenesinde kaynağın kanal tedavili maksiller birinci molar (16) olduğu anlaşılmış. Yalnız cerrahi olmayan kanal yeniden tedavisi ile lezyon '
        f'küçülmüş ve 1 yılda tamamen iyileşmiştir{cite(SAR)}. <b>Ders:</b> yüzde iyileşmeyen nodül veya fistülde önce dişler muayene edilir; '
        f'deri lezyonu eksize edilmez, kaynak diş tedavi edilir.<div class="src">{kln_cred(SAR, "6B ve 1", "B kırpıldı")}</div></div></div></div>')
body += case
page(KICK2, "2.1", "Anamnez, ağrı öyküsü ve klinik muayene", body, "A özgün 3B modeldir, hasta görüntüsü değildir. B–C yayımlanmış gerçek hasta vakasıdır (CC BY 4.0).")

# ================================================================ 2.2 pulp sensibility tests: correct use, accuracy, pitfalls
pg = "2.2"
f1 = c2fig("c2_cold_ok", 52, [("soğutucu spreyli pamuk pelet", "pellet", "R")],
           "Doğru: pelet kuronun orta üçlüsünde, sağlam minede.", "A", tags=())
f2 = c2fig("c2_cold_bad", 52, [("pelet servikal bölgede", "pellet", "R"), ("diş eti", "gum", "L")],
           "Yanlış: pelet diş etine ve kök yüzeyine değiyor; yanıt pulpadan değil yumuşak dokudan gelebilir.", "B")
f3 = c2fig("c2_ept", 52, [("iletken (diş macunu)", "paste", "R"), ("EPT probu", "tip", "L")],
           f"EPT: prob kesici kenara yakın (en düşük eşik kesici kenarda{cite(BEN)}), iletken ortamla.", "C")
lic("2.2-A–C", pg, "3B", "c2_cold_ok/cold_bad/ept.jpg", MCT11, "CC BY 4.0 (diş modeli)", "yeniden render")
rows = (rr4("Soğuk test (Endo-Ice), 656 hasta", "doğruluk 0,90 · duyarlılık 0,92 · özgüllük 0,90", f"Jespersen 2014{cite(JES)}")
        + rr4("EPT, aynı seri", "doğruluk 0,75 · duyarlılık 0,84 · özgüllük 0,74", f"Jespersen 2014{cite(JES)}")
        + rr4("Sıcak test", "özgüllük 0,41: nekroz tanısında en zayıf", f"Petersson 1999{cite(PET)}")
        + rr4("CO₂ karı ve soğutucu sprey", "eşdeğer; sprey yanıtı daha hızlı", f"Jones 2002{cite(JON)}")
        + rr4("EPT + soğuk test birlikte", "tek testten daha güvenilir bilgi", f"Alghaithy 2017{cite(ALG)}"))
pit = "".join(rr4(a, b, c) for a, b, c in [
    ("Yalancı pozitif (nekrozda yanıt)", "çok köklü dişte kısmi nekroz; diş eti/komşu metal restorasyona temas; kaygılı hasta; sıvı ile dolu nekrotik kanal (EPT)", "izolasyon, kuru alan, kontrol dişi, ikinci test"),
    ("Yalancı negatif (vital pulpada yanıt yok)", f"kök gelişimi tamamlanmamış diş (EPT){cite(FUL)}; travma sonrası geçici sinir yanıtsızlığı; kalsifikasyon / yaşlı hasta; kalın restorasyon, kuron; analjezik", "tekrar test, soğuk test tercih, takip"),
])
body = f"""<div class="intro">Duyarlılık testleri pulpanın kan akımını değil, sinir yanıtını ölçer. Bu yüzden sonuç her zaman klinik tabloyla birlikte yorumlanır.
Test sırası: önce kontrol dişi (hasta hissi öğrenir), sonra şüpheli diş. Alan pamuk rulo ile izole edilir ve kurutulur.</div>
<div class="r3k" style="grid-template-columns:1fr 1fr 1fr">{f1}{f2}{f3}</div>
<div class="g2t" style="margin-top:2mm"><div class="col"><div class="gh"><b>Beş pulpa testinin birleştirilmiş doğruluğu</b> (28 çalışma, meta-analiz){cite(MAI)} {ev4('EY')}</div>
<div class="semw sm">{acc_chart()}</div><div class="note">Benzer sonuç: ayrı bir meta-analizde puls oksimetri soğuk test ve EPT’den daha doğru bulunmuştur{cite(PAT)}. Lazer Doppler ve puls oksimetri en doğru yöntemlerdir ama rutin klinikte yaygın değildir. Klinik pratikte soğuk test + EPT kombinasyonu önerilir{cite(ALG)}.</div></div>
<div class="col"><table class="tb"><tr><th>Klinik çalışma</th><th>Sonuç</th><th>Kaynak</th></tr>{rows}</table></div></div>
<div class="gh" style="margin-top:2.4mm"><b>Soğuk test: adım adım</b> {ev4('EO')}</div><div class="seq6"><div class="s6"><span class="sn">1</span>Hastaya anlat: “soğuk hissedince elinizi kaldırın”</div><div class="s6"><span class="sn">2</span>Kontrol dişi: sağlam komşu veya karşı taraf dişi</div><div class="s6"><span class="sn">3</span>İzole et ve kurut (pamuk rulo, hava)</div><div class="s6"><span class="sn">4</span>Pelet: ≈ −26 °C sprey, orta üçlü; yanıta dek, en çok ≈15 s</div><div class="s6"><span class="sn">5</span>Kaydet: yanıt var/yok, şiddet, uyaran sonrası süre (s)</div><div class="s6"><span class="sn">6</span>Karşılaştır ve EPT ile doğrula; tek testle karar verme</div></div>
<div class="gh" style="margin-top:2.4mm"><b>Yanıltıcı sonuçlar: neden ve önlem</b></div>
<table class="tb"><tr><th>Sonuç</th><th>Olası neden</th><th>Ne yapmalı</th></tr>{pit}</table>"""
page(KICK2, "2.2", "Pulpa duyarlılık testleri: doğru uygulama ve yanıltıcı sonuçlar", body, "A–C özgün 3B modeldir, hasta görüntüsü değildir. " + MCT11)

# ================================================================ 2.3 AAE diagnostic terminology
pg = "2.3"
pulp = "".join(rr4(a, b, c) for a, b, c in [
    ("Normal pulpa", "semptom yok; soğuğa hafif, kısa yanıt", "tedavi gerekmez"),
    ("Geri dönüşümlü pulpitis", "uyaranla gelen, uyaran kalkınca hızla geçen ağrı", "nedeni gider (çürük, restorasyon)"),
    ("Semptomatik geri dönüşümsüz pulpitis", "uzayan termal ağrı, kendiliğinden ağrı, yansıyan ağrı", "vital pulpa tedavisi veya kanal tedavisi"),
    ("Asemptomatik geri dönüşümsüz pulpitis", "semptom yok; derin çürük, ekspozisyon beklenir", "vital pulpa tedavisi veya kanal tedavisi"),
    ("Pulpa nekrozu", "pulpa testlerine yanıt yok", "kanal tedavisi"),
    ("Önceden tedavi edilmiş / tedavisi başlanmış", "kanal dolgusu veya pulpotomi/pulpektomi mevcut", "değerlendirme, gerekirse yeniden tedavi"),
])
apic = "".join(rr4(a, b, c) for a, b, c in [
    ("Normal apikal dokular", "perküsyon/palpasyonda hassasiyet yok, lamina dura sağlam", ""),
    ("Semptomatik apikal periodontitis", "ısırma, perküsyon veya palpasyonda ağrı; radyolüsensi olabilir veya olmayabilir", ""),
    ("Asemptomatik apikal periodontitis", "apikal radyolüsensi, klinik semptom yok", ""),
    ("Kronik apikal apse", "yavaş başlangıç, az/yok ağrı, aralıklı fistül drenajı", ""),
    ("Akut apikal apse", "hızlı başlangıç, kendiliğinden ağrı, hassasiyet, şişlik", ""),
    ("Kondanse osteit", "apeks çevresinde yaygın radyoopak lezyon", ""),
])
body = f"""<div class="intro">Teşhis iki parçadan oluşur: <b>pulpa teşhisi + apikal teşhis</b> (ör. “semptomatik geri dönüşümsüz pulpitis, semptomatik apikal periodontitis”).
Ortak bir dil, tedavi planını ve hekimler arası iletişimi standartlaştırır{cite(GLI)}. Alternatif bir klinik sınıflama Abbott ve Yu tarafından önerilmiştir{cite(ABB)}.</div>
<div class="g2t" style="margin-top:0"><div class="col"><div class="gh"><b>Pulpa teşhisleri</b> (AAE)</div>
<table class="tb"><tr><th>Teşhis</th><th>Temel bulgu</th><th>Olası tedavi</th></tr>{pulp}</table></div>
<div class="col"><div class="gh"><b>Apikal teşhisler</b> (AAE)</div><table class="tb"><tr><th>Teşhis</th><th>Temel bulgu</th><th></th></tr>{apic}</table></div></div>
<div class="g2t" style="grid-template-columns:1.45fr 1fr"><div class="col"><div class="gh"><b>Teşhise giden iki yol</b> {ev4('EO')}</div><div class="semw sm">{flow_svg()}</div></div>
<div class="case" style="margin-top:0"><div class="ch2">ÇÖZÜMLÜ ÖRNEK</div><div style="font-size:7.4pt;line-height:1.45">
<b>Bulgular:</b> 36’da derin çürük; soğuk testte 25 s süren keskin ağrı, gece ağrısı; perküsyonda hassasiyet; radyografide mezyal kökte PDL genişlemesi.<br/>
<b>Teşhis:</b> semptomatik geri dönüşümsüz pulpitis + semptomatik apikal periodontitis.<br/>
<b>Plan:</b> kanal tedavisi; seçilmiş vakalarda kanama kontrol edilebiliyorsa tam pulpotomi seçenek olarak değerlendirilebilir{cite(ESE3)}.<br/>
<span class="src">Örnek eğitim amaçlı kurgudur; gerçek hasta verisi değildir.</span></div></div></div>
<div class="tip" style="margin-top:3mm"><div class="tt">Güncel yaklaşım</div>Avrupa Endodonti Derneği’nin S3 kılavuzu, derin çürükte vital pulpa tedavilerini (kuafaj, kısmi/tam pulpotomi)
geri dönüşümsüz pulpitis belirtileri olan seçilmiş dişlerde de seçenek olarak ele alır; karar klinik bulgular ve kanamanın kontrolüne göre verilir{cite(ESE3)}.
Ayrıntılar Bölüm 17’dedir.</div>"""
page(KICK2, "2.3", "Pulpa ve periapikal teşhis terminolojisi (AAE)", body)

# ================================================================ 2.4 case difficulty and referral
pg = "2.4"
cd = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in [
    ("Hasta", "sağlıklı, iş birliği iyi", "sistemik hastalık, sınırlı ağız açıklığı, öğürme refleksi", "ciddi sistemik durum, anestezi güçlüğü, ileri ağız açıklığı kısıtlılığı"),
    ("Teşhis", "belirtiler tutarlı, tanı açık", "tanıda ayırım gerekir", "çelişkili bulgular, yansıyan ağrı, odontojenik olmayan ağrı şüphesi"),
    ("Radyografi", "kanallar net görünür", "kanal sınırları belirsiz", "kanallar seçilemiyor, rezorpsiyon"),
    ("Kanal eğriliği", "hafif (< 10°)", "orta (10–30°)", "ileri (> 30°) veya S-şekli"),
    ("Kanal morfolojisi", "tek, düz kanal", "ek kanal olasılığı", "kalsifikasyon, C-şekli, radix, açık apeks"),
    ("İzolasyon / restorasyon", "rutin rubber dam", "kuron, ön restorasyon gerekir", "ciddi madde kaybı, post, kuron altı çürük"),
    ("Önceki tedavi", "yok", "basit yeniden tedavi", "basamak, kırık alet, perforasyon, post"),
])
body = f"""<div class="intro">AAE Vaka Zorluk Değerlendirme Formu, her vakayı hasta, teşhis ve tedavi ölçütlerine göre <b>minimal, orta ve yüksek</b> zorlukta
sınıflar. Tek bir “yüksek” ölçüt bile vakayı yüksek zorluğa taşır. Amaç vakayı hekimin deneyim ve donanımıyla eşleştirmek ve gerekirse tedaviye
başlamadan sevk etmektir.</div>
<table class="tb lvl"><tr><th>Ölçüt</th><th class="l1">Minimal</th><th class="l2">Orta</th><th class="l3">Yüksek</th></tr>{cd}</table>
<div class="g2t"><div class="tip"><div class="tt">Sevk zamanlaması</div>Sevk, işleme başlamadan önce en değerlidir. Başlanmış ve komplikasyon gelişmiş bir vakada
(basamak, kırık alet, perforasyon) uzmanın başarı şansı azalır. Kanal girişi bulunamıyorsa, çalışma boyu belirlenemiyorsa ya da beklenmeyen kanama
varsa durun, belgeleyin ve sevk edin.</div>
<div class="note"><b>Kaynak</b> American Association of Endodontists. <i>Endodontic Case Difficulty Assessment Form and Guidelines</i> (aae.org, güncel sürüm).
Tablo formun yapısını özetler; tam ölçüt listesi için formun kendisi kullanılmalıdır. {ev4('EO')} uzman uzlaşısı.</div></div>
<div class="g2t" style="grid-template-columns:1fr 1fr"><div class="note"><b>Odontojenik olmayan ağrı: uyarı işaretleri</b> {ev4('EO')}<ul class="rf"><li>Ağrı birden fazla dişe yayılıyor, yer değiştiriyor ya da iki tarafta</li><li>Yanıcı, elektrik çarpması gibi, tetik noktalı ağrı (nöropatik / trigeminal nevralji)</li><li>Çiğneme kaslarında, şakakta palpasyonla artan ağrı (miyofasiyal)</li><li>Baş ağrısı, burun tıkanıklığı, eğilince artan üst çene ağrısı (sinüzit)</li><li>Diş bulgusu yok: testler normal, radyografi temiz</li><li>Önceki diş tedavileri ağrıyı geçirmemiş</li></ul>Bu işaretlerde kanal tedavisine başlamadan orofasiyal ağrı değerlendirmesi istenir.</div>
<div class="col"><div class="stats s3"><div class="stat"><span class="num">%3,4</span><span>kanal tedavisinden ≥ 6 ay sonra diş bulgusu olmayan (odontojenik olmayan) ağrı sıklığı<br/><span class="src">10 prospektif çalışma, meta-analiz{cite(NIX)}</span></span></div></div>
<div class="stats s3" style="margin-top:2mm"><div class="stat"><span class="num">%56</span><span>kalıcı diş ağrısı vakalarının odontojenik olmayan nedenli olduğu düşünülen oranı<br/><span class="src">44/78 vaka{cite(NIX)}</span></span></div></div>
<div class="tip" style="margin-top:2mm"><div class="tt">Pratik sonuç</div>Tedavi sonrası süren ağrıda “bir kez daha aç” refleksi yerine önce teşhisi yeniden kurun: KIBT, karşılaştırmalı testler, ağrı haritası ve gerekirse orofasiyal ağrı uzmanı.</div></div></div>"""
page(KICK2, "2.4", "Vaka zorluğu değerlendirmesi (AAE) ve sevk", body)

# ================================================================ Chapter 2 pearls
c2p = [
    ("Önce kontrol dişini test edin; hasta beklenen hissi öğrensin. Soğuk test + EPT birlikte kullanılsın: tek test kararı belirlemesin"
     f"{cite(ALG)}. Şüpheli dişi en sona bırakın, test sırasını hastaya söylemeyin.", "EO"),
    (f"Peleti diş etine veya restorasyona koymak; EPT’yi kök gelişimi tamamlanmamış dişte güvenilir saymak{cite(FUL)}; sıcak testi nekroz tanısında tek ölçüt almak"
     f"{cite(PET)}; yanıtın uyaran kalktıktan sonra sürüp sürmediğini sormamak.", "EO"),
    ("Testler sinir yanıtını ölçer: travma sonrası sinir geçici olarak yanıtsız kalabilir (yalancı negatif), çok köklü dişte bir kökte vital doku kalabilir"
     " (yalancı pozitif).", "EO"),
    (f"Çatlak diş: tüberkül tüberkül ısırma testi ağrıyı ıslak pamuk ruloya göre çok daha sık yeniden üretir{cite(YAN)}. Fistül varsa gutta-perka ile iz sürün.", "EO"),
    ("İzolasyon, kurutma, standart uygulama yeri (orta üçlü / kesici kenar), kayıt (yanıt süresi, şiddeti). Analjezik kullanımını sorun.", "ED"),
    ("Bulgular çelişkiliyse tekrar test, farklı açılı radyografi, gerekirse sınırlı alan KIBT; pulpanın vitalitesi belirlenemiyorsa “test kavitesi” ve seçici anestezi "
     "son seçeneklerdir (uzman görüşü).", "ED"),
    ("Odontojenik olmayan ağrı şüphesi (diş bulgusu yok, yaygın, yanıcı, çok bölgeli ağrı), AAE formunda yüksek zorluk ölçütleri veya sistemik risk: tedaviye başlamadan sevk.", "EO"),
]
page("BÖLÜM 2 · KLİNİK PÜF NOKTALARI", "2", "Bölüm 2 klinik püf noktaları: teşhiste yanılmamak",
     '<div class="intro">Yanlış teşhis, yanlış dişin tedavisine veya gereksiz kanal tedavisine yol açar. Teşhis birden fazla bulgunun uyumuyla konur.</div>'
     + pearls(c2p))

# ================================================================ Chapter 2 references
items = []
for i, d in enumerate(USED, 1):
    r_ = REFS[d]
    au = ", ".join(r_["authors"][:6]) + (", ve ark." if len(r_["authors"]) > 6 else "")
    items.append(f'<li><span class="rn">{i}</span>{H.escape(au)}. {H.escape(r_["title"])} <i>{r_["journal"]}</i> {r_["year"]};{r_["volume"]}'
                 f'{"(" + r_["issue"] + ")" if r_["issue"] else ""}:{r_["pages"]}. <a href="https://doi.org/{d}">doi:{d}</a> · PMID {r_["pmid"]}</li>')
items.append('<li><span class="rn">–</span>American Association of Endodontists. <i>Endodontic Case Difficulty Assessment Form and Guidelines</i>. Chicago: AAE (aae.org).</li>')
page("BÖLÜM 2 · KAYNAKÇA", "", "Bölüm 2 kaynakçası", f'<ol class="refs">{"".join(items)}</ol><div class="note">Tüm DOI’ler PubMed kayıtlarıyla doğrulanmıştır.</div>')
USED[:] = _CH_BEFORE + [d for d in USED if d not in _CH_BEFORE]
