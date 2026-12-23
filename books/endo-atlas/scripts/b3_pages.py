# Batch-3 pages (Chapter 1.7–1.9), exec'd inside build_b3.py after the 1.6 tooth page (shares its namespace).
# Visuals: approved v3 micro-CT maxillary first molar renders (V3P1, V3P2 dirs), Chapter-1.9 simulation renders
# (C19 dir, render_ch1b.py), CC BY 4.0 clinical figures, original SEM schematics.
import html as _h

V3P1 = os.environ.get("V3P1", os.path.join(R, "v3p1"))
V3P2 = os.environ.get("V3P2", os.path.join(R, "v3p2"))
C19 = os.environ.get("C19", os.path.join(R, "c19"))
KICK1 = "BÖLÜM 1 · KÖK KANAL ANATOMİSİ"
MCT26 = ("Örnek: maksiller birinci molar (26), Melbourne Dental School mikro-BT modeli (Sketchfab: Ritasodontology), CC BY 4.0; "
         "yeniden işlendi: dokular ayrıldı, kesit ve render bu atlas için üretildi; boy 20,5 mm’ye ölçeklendi.")

CLE06, STR, BUH, GOR = "10.1016/j.joen.2006.04.014", "10.1016/S0099-2399(99)80276-3", "10.1097/00004770-200204000-00016", "10.1097/00004770-200111000-00008"
TON, KRA, DEG, LEE = "10.1590/1807-3107bor-2021.vol35.0060", "10.1097/00004770-200401000-00002", "10.1016/j.joen.2010.02.017", "10.5395/rde.2020.45.e46"
LIN, CAR, DEM, CAL = "10.1186/s12903-021-01771-1", "10.1111/j.1600-0722.1990.tb00986.x", "10.1111/j.1365-2591.2004.00870.x", "10.1016/j.joen.2006.05.007"
FAN, MEL, JAF, SAB, GOM = "10.1097/01.DON.0000136207.12204.E4", "10.1016/S0099-2399(06)81990-4", "10.1016/j.joen.2007.01.005", "10.1186/s12903-023-02939-7", "10.1186/s12903-021-01787-7"
MCC, JIA = "10.1111/j.1365-2591.2011.01963.x", "10.1186/s12903-022-02387-9"
ESE3 = "10.1111/iej.13974"


def ev3(code):
    return f'<span class="bd2 {BADGE[code][1]}">{BADGE[code][0]}</span>'


def vplate(d, name, out, wmm, passes=None, op=0.25, crop=True, white=False):
    """render (or t/p ghost passes) from directory d on the charcoal plate (or white), cropped; returns size, anchors"""
    js = json.load(open(os.path.join(d, name + ".json"))) if os.path.exists(os.path.join(d, name + ".json")) else {"anchors": {}}
    fs = [os.path.join(d, p + ".png") for p in (passes or [name])]
    if white:
        im0 = Image.open(fs[0]).convert("RGBA")
        bg = Image.new("RGBA", im0.size, (255, 255, 255, 255))
        bg.alpha_composite(im0)
        im, off = bg.convert("RGB"), (0, 0)
    else:
        im = composite(fs, op)
        im, off = autocrop(im, fs[0]) if crop else (im, (0, 0))
    sz = write(im, out, wmm)

    def sh(v):
        if isinstance(v, dict):
            return {k: sh(x) for k, x in v.items()}
        return (v[0] - off[0], v[1] - off[1])
    return sz, {k: sh(v) for k, v in js["anchors"].items()}, js


def kfig(fn, out, wmm, box, doi, figno, cap, letter):
    s = licensed(fn, out, wmm, box)
    ch = "kırpıldı" if box else "değiştirilmedi"
    lic(out, pg, "KLN", fn, kln_cred(doi, figno, ch), "CC BY 4.0", "kırpma" if box else "yok")
    return fig(out, s, [], wmm, "KLN", f"<b>{letter}</b> {cap} {kln_cred(doi, figno, ch)}", dark=False)


rr = lambda a, b, c: f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>"  # noqa: E731

# ================================================================ 1.7 a · maxillary molar anatomy and the MB root
pg = "1.7"
WG = 52
sA, aA, _ = vplate(V3P1, "v3p1_canals", "c17_gh.jpg", WG, passes=["v3p1_canals_t", "v3p1_canals_p"])
ori = aA.get("ori", {})
fA = fig("c17_gh.jpg", sA, [(t, ori[k], sd) for t, k, sd in (("MB", "MB_a", "R"), ("DB", "DB", "L"), ("P", "P", "L")) if k in ori]
         + ([("Pulpa odası", aA["chamber"], "R")] if "chamber" in aA else []), WG, "MCT",
         "<b>A</b> Gerçek kanal sistemi, mezyalden (diş yarı saydam)", 8.5)
xs = []
for i, (zname, t) in enumerate((("v3p1_sec1", "Koronal"), ("v3p1_sec2", "Orta"), ("v3p1_sec3", "Apikal")), 1):
    s2, a2, j2 = vplate(V3P1, zname, f"c17_xs{i}.jpg", 30)
    cn = a2.get("canals", {})
    d = j2.get("mb_dims_mm")
    lb = [(nm, cn[k], "L" if k != "P" else "R") for nm, k in (("MB", "MB_a"), ("DB", "DB"), ("P", "P")) if k in cn]
    xs.append(fig(f"c17_xs{i}.jpg", s2, lb, 30, "MCT", f"<b>{t}</b>" + (f"<br/>MB kanalı {fmt(d[0], 2)} × {fmt(d[1], 2)} mm" if d else ""), 7.0))
lic("1.7-A,B", pg, "MCT", "c17_gh/xs1-3.jpg", MCT26, "CC BY 4.0", "yeniden render")
drr = []
for deg, cap in ((0, "0° (ortoradyal)"), (20, "20° mezyal açılı")):
    im = Image.open(os.path.join(V3P1, f"v3p1_drr{deg}.png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    sd = write(bg.convert("RGB"), f"c17_drr{deg}.jpg", 27)
    drr.append(fig(f"c17_drr{deg}.jpg", sd, [], 27, "SIM", f"<b>{'CD'[deg // 20]}</b> {cap}", dark=False,
                   extra=scalebar(sd[0], sd[1], 48, 5, 27, pos=(0.12, 0.06), dark=True)))
lic("1.7-C,D", pg, "SIM", "c17_drr0/20.jpg", "Simülasyon: " + MCT26, "CC BY 4.0 (kaynak model)", "hesaplandı")
rows = (rr("MB kökünde 2 kanal (34 çalışma, 8399 diş)", "%56,8 (laboratuvar %60,5 · klinik %54,7)", f"Cleghorn 2006{cite(CLE06)}")
        + rr("DB kökünde 1 kanal · P kökünde 1 kanal", "%98,3 · > %99", f"Cleghorn 2006{cite(CLE06)}")
        + rr("MB2 (mikro-BT, 62 diş)", "%69,4; şerit istmus %25,8", f"Tonelli 2021{cite(TON)}")
        + rr("MB kökünde iki ana kanal arası (kesit)", "1,2 ± 0,6 mm", f"Degerness 2010{cite(DEG)}")
        + rr("MB kökü distal duvarı (koronal)", "mezyal duvardan ≈ %33 ince: tehlikeli bölge", f"Degerness 2010{cite(DEG)}"))
body = f"""<div class="intro">Maksiller birinci molar genellikle üç köklüdür (MB, DB, P). Klinik açıdan en önemli yapı mezyobukkal (MB) köktür: yassı,
şerit biçimli bu kökte ikinci bir kanal (MB2) yayımlanmış çalışmaların ağırlıklı ortalamasında dişlerin yarısından fazlasında bulunur{cite(CLE06)}.
Bu örnekte MB kökünde tek, şerit biçimli bir kanal vardır (B); MB2 taşıyan bir olgu 1.7b’de gerçek görüntülerle gösterilmiştir.</div>
<div class="g17"><div>{fA}</div><div class="col"><div class="gh"><b>B</b> Kök kesitleri (mikro-BT, koronalden apikale)</div><div class="row">{''.join(xs)}</div>
<table class="tb"><tr><th>Bulgu</th><th>Sıklık / değer</th><th>Kaynak</th></tr>{rows}</table>
<div class="row" style="align-items:flex-start;margin-top:2mm">{''.join(drr)}<div class="note" style="flex:1.3"><b>Açılı çekim</b> Ortoradyal filmde MB ve DB kökleri ile
palatinal kök üst üste düşer. Tüp mezyale çevrildiğinde (SLOB kuralı: lingualdeki yapı tüple aynı yöne kayar) palatinal kök ayrılır; MB kökündeki ikinci kanal
ise iki boyutlu filmde çoğu zaman yine görünmez. Şüphede sınırlı alan KIBT kullanılır{cite(ESE3)}.</div></div></div></div>
<div class="tip"><div class="tt">Klinik sonuç</div>MB kökü mezyo-distal yönde incedir; distal duvar koronal bölümde belirgin şekilde daha incedir{cite(DEG)}.
MB kanalı genişletilirken eğe distale (furkasyona) doğru zorlanırsa strip perforasyonu riski artar. Koronal genişletme mezyale yönlendirilir.</div>"""
page(KICK1, "1.7", "Maksiller molarlar: MB kökü ve ikinci mezyobukkal kanal (MB2)", body, MCT26)

# ================================================================ 1.7 b · finding MB2: floor map, search line, clinical case
s4, a4, _ = vplate(V3P2, "v3p2_s4", "c17_floor.jpg", 78)
W4, H4 = s4
mb1, db, pp = [np.array(a4[k]) for k in ("ori_MB", "ori_DB", "ori_P")]
# px/mm from the 3D orifice distance MB–P (u26.json orifices of this specimen)
O = SPJ26 = json.load(open(os.environ.get("U26JSON", os.path.join(R, "u26.json"))))["orifice"]
mm_mbp = float(np.linalg.norm(np.array(O["MB_a"][:2]) - np.array(O["P"][:2])))
ppm = float(np.linalg.norm(pp - mb1)) / mm_mbp
dvec = (pp - db) / np.linalg.norm(pp - db)  # DB → P direction: the MB1–MB2 line runs nearly parallel to it
mb2 = mb1 + dvec * 2.1 * ppm
z0, z1 = mb1 + dvec * 1.66 * ppm, mb1 + dvec * 2.54 * ppm  # 2,1 ± 0,44 mm
fs = 7.6 * 0.3528 / 78 * W4
ov = (f'<line x1="{db[0]:.0f}" y1="{db[1]:.0f}" x2="{pp[0]:.0f}" y2="{pp[1]:.0f}" stroke="#f2b84b" stroke-width="{W4 / 320:.1f}" stroke-dasharray="{W4 / 90:.0f},{W4 / 140:.0f}"/>'
      f'<line x1="{mb1[0]:.0f}" y1="{mb1[1]:.0f}" x2="{(mb1 + dvec * 3.4 * ppm)[0]:.0f}" y2="{(mb1 + dvec * 3.4 * ppm)[1]:.0f}" stroke="#7fd3ff" stroke-width="{W4 / 260:.1f}"/>'
      f'<line x1="{z0[0]:.0f}" y1="{z0[1]:.0f}" x2="{z1[0]:.0f}" y2="{z1[1]:.0f}" stroke="#7fd3ff" stroke-width="{W4 / 60:.1f}" stroke-linecap="round" opacity=".55"/>'
      f'<circle cx="{mb2[0]:.0f}" cy="{mb2[1]:.0f}" r="{0.35 * ppm:.0f}" fill="none" stroke="#7fd3ff" stroke-width="{W4 / 300:.1f}" stroke-dasharray="{W4 / 200:.0f},{W4 / 300:.0f}"/>')
ff = fig("c17_floor.jpg", s4, [("MB1", tuple(mb1), "R"), ("DB", tuple(db), "L"), ("P", tuple(pp), "L"), ("MB2 arama bölgesi (≈ 2,1 mm)", tuple(mb2), "R")],
         78, "MCT", "<b>A</b> Pulpa odası tabanı ve dentin haritası (aynı mikro-BT örneği, okluzalden). Sarı kesikli: DB–P hattı; mavi: MB1’den bu hatta paralel çizgi ve "
         f"MB2’nin beklendiği bölge (MB1–MB2 2,1 ± 0,44 mm{cite(LEE)}).", 8.0, extra=ov)
s5, a5, _ = vplate(V3P2, "v3p2_s5", "c17_dg16.jpg", 40)
f5 = fig("c17_dg16.jpg", s5, [("DG-16", a5.get("o010", a5.get("o005", (s5[0] * 0.7, s5[1] * 0.4))), "R")], 40, "MCT",
         "<b>B</b> DG-16 sond ucu MB1’den palatinale, MB–P hattı boyunca kaydırılarak “takılma” noktası aranır.", 7.6)
lic("1.7b-A,B", pg, "MCT", "c17_floor/dg16.jpg", MCT26 + " Sond: katalog ölçülerine göre modellendi.", "CC BY 4.0", "yeniden render")
k1 = kfig("lin2021_PMC8404290_fig2.jpg", "c17_lin_access.jpg", 42, (0, 1168, 515, 1682), LIN, "2g",
          "Gerçek hasta: mikroskop altında giriş kavitesi, altı giriş (MB1, MB2, DB1, DB2, P1, P2).", "C")
k2 = kfig("lin2021_PMC8404290_fig4.jpg", "c17_lin_cbct.jpg", 70, None, LIN, 4, "Aynı olgunun KIBT aksiyal kesitleri (üç seviye): ek kanallar okla.", "D")
law = "".join(f"<li><b>{a}</b> {b}</li>" for a, b in [
    ("Merkezilik:", "pulpa odası tabanı, MSS seviyesinde dişin merkezindedir."),
    ("Eş merkezlilik:", "pulpa odası duvarları MSS seviyesinde dış yüzeyle eş merkezlidir; dış kontur iç konturu yansıtır."),
    ("MSS yasası:", "MSS, pulpa odasının yerini bulmak için en güvenilir sabit işarettir."),
    ("Renk değişimi:", "taban, duvarlardan daha koyudur; tabanla duvarın birleşim çizgisi orifisleri gösterir."),
    ("Orifis konumu:", "orifisler taban–duvar birleşiminde, köşelerde ve koyu gelişim çizgilerinin uçlarında bulunur."),
])
steps = "".join(f'<div class="evr"><span class="sq">{i}</span><span>{t}</span></div>' for i, t in enumerate([
    f"Giriş kavitesini üçgen değil, mezyale uzanan <b>eşkenar dörtgen (rhomboid)</b> forma getirin; mezyal duvardaki dentin çıkıntısını (omuz) kaldırın.",
    f"MB1 ile DB–P hattına paralel bir çizgi düşünün; MB2, MB1’in yaklaşık 2 mm palatinalinde bu çizgi üzerindedir{cite(LEE)}.",
    f"Büyütme kullanın: MB2 bulunma oranı mikroskopla %71,1, lupla %62,5, büyütmesiz %17,2’dir (maksiller birinci molar){cite(BUH)}.",
    f"Koyu gelişim çizgisini ince ultrasonik uçla, tabanı korumak için sığ olarak takip edin; DG-16 ile takılma noktasını arayın{cite(KRA)}.",
    f"Giriş bulunduğunda #06–#08 K-eğe ile hafif “watch-winding” hareketiyle ilerleyin; orifislerin %96’sı görünse de kanalların ancak %80’i baştan sona izlenebilir{cite(GOR)}.",
    f"Deneyim ve zaman ayırmak sonucu değiştirir: aynı hekimin serisinde MB2 bulma oranı %73,2’den %93’e yükselmiştir{cite(STR)}.",
], 1))
body = f"""<div class="g17b"><div>{ff}</div><div class="col"><div class="gh"><b>Pulpa odası tabanı yasaları</b> (Krasner–Rankow, 500 diş){cite(KRA)}</div>
<ul class="laws">{law}</ul><div class="row" style="align-items:flex-start"><div style="width:40mm;flex:none">{f5}</div><div style="flex:1">{k1}</div></div></div></div>
<div class="g17c"><div class="col"><div class="gh"><b>MB2’yi bulma: adım adım</b> {ev3('EO')}</div>{steps}</div><div>{k2}</div></div>
<div class="note" style="margin-top:2mm"><b>Sınır</b> Taban yasaları ve MB1–MB2 mesafesi ortalamalardır; KIBT ölçümleri popülasyona göre değişir. Tabanı derin oymak
(ör. kör ultrasonik oluk) furkasyon perforasyonuna yol açabilir; kanal görülmüyorsa önce KIBT ve uzman görüşü.</div>"""
page(KICK1, "1.7", "MB2’yi bulmak: taban haritası, arama hattı ve klinik olgu", body, MCT26)

# ================================================================ 1.8 · mandibular molars: radix entomolaris, C-shaped canal
pg = "1.8"


def c_svg():
    """Fan (2004) modification of Melton: C1–C5 canal cross-sections, original schematic"""
    shp = {
        "C1": '<path d="M20,40 A28,22 0 1,0 76,40" fill="none" stroke="#a8312a" stroke-width="7" stroke-linecap="round"/>',
        "C2": '<path d="M20,40 A28,22 0 0,0 62,60" fill="none" stroke="#a8312a" stroke-width="7" stroke-linecap="round"/><circle cx="74" cy="44" r="5" fill="#a8312a"/>',
        "C3": '<circle cx="26" cy="44" r="5.5" fill="#a8312a"/><circle cx="70" cy="44" r="5.5" fill="#a8312a"/><path d="M38,60 Q48,64 58,60" stroke="#a8312a" stroke-width="5" fill="none"/>',
        "C4": '<ellipse cx="48" cy="44" rx="10" ry="8" fill="#a8312a"/>',
        "C5": '',
    }
    lab = {"C1": "kesintisiz C", "C2": "C + ayrı kanal", "C3": "2–3 ayrı kanal", "C4": "tek oval kanal", "C5": "lümen yok"}
    cells = []
    for i, (k, s) in enumerate(shp.items()):
        x = i * 118
        cells.append(f'<g transform="translate({x},0)"><path d="M8,44 C8,10 88,10 88,44 C88,78 60,84 48,76 C36,84 8,78 8,44z" fill="#efe3c8" stroke="#8a6a2f" stroke-width="1.4"/>{s}'
                     f'<text x="48" y="104" class="vn" text-anchor="middle">{k}</text><text x="48" y="120" class="vc" text-anchor="middle">{lab[k]}</text></g>')
    return f'<svg class="sem" viewBox="-4 0 590 128">{"".join(cells)}</svg>'


def re_svg():
    """occlusal outline of a mandibular first molar: classic triangular access vs trapezoidal access for radix entomolaris"""
    return ('<svg class="sem" viewBox="0 -22 330 222"><path d="M30,60 C40,20 290,15 300,55 C312,105 300,160 250,172 C180,188 90,190 50,165 C20,145 22,95 30,60z" fill="#efe3c8" stroke="#8a6a2f" stroke-width="1.6"/>'
            '<polygon points="110,70 110,130 225,100" fill="none" stroke="#14283d" stroke-width="2" stroke-dasharray="6,4"/>'
            '<polygon points="110,70 110,130 205,150 230,92" fill="rgba(47,122,91,.12)" stroke="#2f7a5b" stroke-width="2.4"/>'
            '<circle cx="110" cy="72" r="6" fill="#a8312a"/><circle cx="110" cy="128" r="6" fill="#a8312a"/><circle cx="228" cy="94" r="6" fill="#a8312a"/><circle cx="203" cy="146" r="6" fill="#a8312a"/>'
            '<text x="92" y="58" class="vc">MB</text><text x="92" y="150" class="vc">ML</text><text x="238" y="88" class="vc">D</text><text x="196" y="162" class="vn" fill="#a8312a" text-anchor="middle">RE (distolingual)</text>'
            '<text x="10" y="196" class="vc">mezyal ←</text><text x="262" y="196" class="vc">→ distal</text><text x="300" y="120" class="vc" text-anchor="end"></text>'
            '<text x="165" y="-6" class="vc" text-anchor="middle">kesikli: klasik üçgen · yeşil: trapez giriş</text></svg>')


k3 = kfig("saber2023_PMC10105946_fig4.png", "c18_saber4.jpg", 98, None, SAB, 4, "Mandibular ikinci molarlarda KIBT kesitleri.", "C")
k4 = kfig("saber2023_PMC10105946_fig6.png", "c18_saber6.jpg", 80, None, SAB, 6, "C-şekilli kanal konfigürasyonları (KIBT aksiyal).", "D")
k5 = kfig("gomez2021_PMC8411505_fig4.jpg", "c18_gomez4.jpg", 70, None, GOM, 4, "C-şekilli kanal sistemi, KIBT aksiyal kesit (daire).", "E")
rows = (rr("Radix entomolaris (mand. 1. molar)", "Afrika < %3 · Kafkas ≤ %4,2 · Avrasya/Asya < %5 · Moğol kökenli > %5 (%40’a kadar)", f"De Moor 2004{cite(DEM)}")
        + rr("C-şekilli kanal (mand. 2. molar, KIBT)", "%12,8 (Mısır, n = 350) · %19,5 (Venezuela, n = 190)", f"Saber 2023{cite(SAB)} · Gomez 2021{cite(GOM)}")
        + rr("C-şekilli orifis konumu (mikro-BT)", "%98,1’i MSS’nin ≤ 3 mm altında", f"Fan 2004{cite(FAN)}")
        + rr("Apikal bölünme", "çoğu apeksin 2 mm yakınında", f"Fan 2004{cite(FAN)}"))
body = f"""<div class="intro">Mandibular molarların iki önemli varyasyonu: distolingual ek kök (<b>radix entomolaris</b>, RE){cite(CAR, CAL)} ve kökleri kaynaşmış ikinci
molarda <b>C-şekilli kanal</b>{cite(MEL, JAF)}. İkisi de giriş kavitesinin şeklini, şekillendirme ve irrigasyon stratejisini değiştirir.</div>
<div class="row" style="align-items:flex-start;gap:4mm"><div style="flex:1"><div class="gh"><b>A</b> Radix entomolaris için trapez giriş kavitesi {badge('SEM').replace('class="bd', 'class="bd2')}</div>
<div class="semw sm">{re_svg()}</div><div class="note" style="margin-top:1.6mm">RE orifisi mezyal ve distal kök arasında ortada değildir; giriş distolinguale uzatılarak trapez biçim alır.
RE kökü çoğu zaman koronal üçlüde eğrilir ve apikalde bukkale döner (De Moor tip I–III){cite(DEM)}: ön eğilmiş #08–#10 ile kayma yolu açılmadan döner alet kullanılmaz.</div></div>
<div style="flex:1.25"><div class="gh"><b>B</b> C-şekilli kanal kesitleri (Fan ve ark. 2004, Melton modifikasyonu) {badge('SEM').replace('class="bd', 'class="bd2')}</div>
<div class="semw sm">{c_svg()}</div><div class="note" style="margin-top:1.6mm">Kesit şekli kök boyunca değişir: koronalde C1, ortada C2–C3, apikalde ayrı kanallar görülebilir{cite(FAN)}.
Oluk (groove) tarafındaki ince dentin duvarı strip perforasyonu bölgesidir; C’nin yay bölümü eğelerle değil, aktive irrigasyonla temizlenir.</div></div></div>
<table class="tb" style="margin-top:2.4mm"><tr><th>Bulgu</th><th>Sıklık / değer</th><th>Kaynak</th></tr>{rows}</table>
<div class="r3k">{k3}{k4}{k5}</div>
<div class="tip"><div class="tt">Klinik sonuç</div>Mandibular birinci molarda distal kökün radyografide “çift kontur” vermesi veya distal kanalın merkez dışında görünmesi RE’yi düşündürür:
farklı açılı ikinci film çekin{cite(DEM)}. İkinci molarda kaynaşmış konik kök ve şerit biçimli orifis C-şekilli kanalın işaretidir; KIBT ile doğrulayın.</div>"""
page(KICK1, "1.8", "Mandibular molarlar: radix entomolaris ve C-şekilli kanal", body,
     "A ve B özgün şemadır (ölçeksiz). C–E gerçek hasta KIBT görüntüleridir.")

# ================================================================ 1.9 · pulp narrowing, calcification, PCO
pg = "1.9"
WS = 44
stg = [("v3p1_canals", V3P1, "Gerçek pulpa (mikro-BT)", "MCT", None)]
for k in (1, 2):
    stg.append((f"c19_pco{k}", C19, f"Simülasyon {k}", "SIM", json.load(open(os.path.join(C19, f"c19_stage{k}.json")))))
cells = []
for i, (nm, d, cap, code, js) in enumerate(stg):
    s_, a_, _ = vplate(d, nm, f"c19_{i}.jpg", WS, passes=[nm + "_t", nm + "_p"])
    vol = f" · pulpa hacmi %{100 * js['pulp_mm3'][1] / js['pulp_mm3'][0]:.0f}" if js else f" · {fmt(json.load(open(os.path.join(C19, 'c19_stage1.json')))['pulp_mm3'][0])} mm³"
    cells.append(fig(f"c19_{i}.jpg", s_, [], WS, code, f"<b>{'ABC'[i]}</b> {cap}{vol}", 7.4))
lic("1.9-A", pg, "MCT", "c19_0.jpg", MCT26, "CC BY 4.0", "yeniden render")
lic("1.9-B,C,E", pg, "SIM", "c19_1/2.jpg, c19_drr.jpg", "Simülasyon (pulpa alanı hesapla daraltıldı): " + MCT26, "CC BY 4.0 (kaynak model)", "hesaplandı")
dr = []
for fn, cap, code in ((os.path.join(V3P1, "v3p1_drr0.png"), "Gerçek pulpa", "SIM"), (os.path.join(C19, "c19_drr2.png"), "Simülasyon 2", "SIM")):
    im = Image.open(fn).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    out = "c19_drrA.jpg" if "v3p1" in fn else "c19_drrB.jpg"
    sd = write(bg.convert("RGB"), out, 26)
    dr.append(fig(out, sd, [], 26, code, f"{cap}", dark=False))
k6 = kfig("jiandong2022_PMC9380356_fig3.jpg", "c19_jia3.jpg", 100, None, JIA, 3, "Gerçek hasta: obliterasyonlu molarda mikroskop altında kanal girişlerinin aranması.", "F")
k7 = kfig("jiandong2022_PMC9380356_fig1.jpg", "c19_jia1.jpg", 80, None, JIA, 1, "Aynı hastada yaygın pulpa kanal obliterasyonu (periapikal ve panoramik).", "G")
rows = (rr("Travma sonrası pulpa kanal obliterasyonu (PKO)", "travmalı dişlerin %4–24’ü", f"McCabe 2012{cite(MCC)}")
        + rr("PKO’lu dişte pulpa nekrozu ve periapikal lezyon", "%7–27", f"McCabe 2012{cite(MCC)}")
        + rr("Semptomsuz, yalnız takip gerektiren", "%75’e kadar", f"McCabe 2012{cite(MCC)}")
        + rr("Duyarlılık testleri", "güvenilir değil (yanlış negatif)", f"McCabe 2012{cite(MCC)}"))
body = f"""<div class="intro">Çürük, travma, restorasyon ve yaşlanma gibi uyaranlar pulpa-dentin kompleksinde ikincil ve üçüncül (tersiyer) dentin oluşumuna yol açar.
Pulpa odası önce tavan ve tabandan daralır, kanallar incelir. Travma sonrası ileri formu <b>pulpa kanal obliterasyonudur</b> (PKO){cite(MCC)}.
A gerçek pulpa; B ve C bu örnekte daralmanın <b>hesapla yapılmış simülasyonudur</b> (gerçek obliterasyon düzensizdir).</div>
<div class="row" style="align-items:flex-start">{''.join(cells)}<div class="col" style="flex:.9"><div class="gh"><b>D–E</b> Sanal radyografi</div><div class="row">{''.join(dr)}</div>
<div class="note">Radyografide kanal “kaybolsa” da histolojik olarak dar bir kanal çoğunlukla vardır; kanalın görünmemesi yokluğu kanıtlamaz.</div></div></div>
<table class="tb" style="margin-top:2.4mm"><tr><th>Bulgu</th><th>Sıklık / değer</th><th>Kaynak</th></tr>{rows}</table>
<div class="row" style="align-items:flex-start;margin-top:2mm">{k6}{k7}</div>
<div class="tip"><div class="tt">Klinik sonuç</div>Kalsifiye odada tavana girildiğinde “düşme” hissi alınmaz. Pulpa odasının yeri MSS’ye ve dişin merkezine göre belirlenir{cite(KRA)};
taban koyu renkli, duvarlar açıktır. Derin, kör frezleme yerine mikroskop altında ince ultrasonik uçla küçük adımlarla ilerleyin ve her adımda açılı film ile yönü kontrol edin{cite(MCC)}.
Semptomsuz PKO’da profilaktik kanal tedavisi önerilmez; takip yeterlidir{cite(MCC)}. Kanal bulunamıyorsa: dur, KIBT, uzman / yönlendirilmiş endodonti.</div>"""
page(KICK1, "1.9", "Pulpanın daralması: kalsifikasyon ve pulpa kanal obliterasyonu", body,
     "B, C ve E simülasyondur, hasta görüntüsü değildir. " + MCT26)
