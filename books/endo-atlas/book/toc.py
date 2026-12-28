"""Endodonti Klinik Atlası: the book's table of contents (single source for TOC.md and the printed contents pages).

Each chapter: (no, title, [(section no, title, [planned visual types])]). Visual-type codes, as printed in the book:
  MCT  3B render from a real micro-CT specimen        SIM  simulation computed from a specimen (DRR, virtual section)
  KLN  real clinical photo / radiograph / CBCT (licensed)  SEM  original schematic drawing
"""
TITLE = "Endodonti Klinik Atlası"
SUBTITLE = "Klinik Püf Noktaları, Komplikasyonlar ve İleri Tedavi Teknikleri"
SUBTITLE_V1 = "Kök Kanal Anatomisinden İleri Klinik Uygulamalara"  # first subtitle (kept for the record)
AUTHORS = ["Dt. Sidi Mohamed Taleb Bouhemadi", "Dt. Muaz Alhomsi"]

FRONT = ["Önsöz", "Atlas nasıl kullanılır: görsel türleri, kanıt düzeyi, eğitim modeli / hasta ayrımı",
         "Klinik püf noktaları şablonu ve altı aşamalı görsel anlatım", "Kısaltmalar ve terimler"]

# every chapter closes with a "Klinik püf noktaları" spread (7 fields, see PEARLS)
PEARLS = ["Deneyimli hekimin ipuçları", "Öğrencilerin sık yaptığı hatalar", "Hatanın oluşma mekanizması",
          "Erken teşhis", "Önleme", "Çözüm seçenekleri", "Durdurma ve uzmana sevk ölçütleri"]
# every clinical problem is shown, where possible, in this order
SEQUENCE = ["Normal anatomi", "Hatalı işlem", "Komplikasyonun oluşumu", "Tespit", "Çözüm seçenekleri",
            "Tedavi sonrası değerlendirme"]

CHAPTERS = [
    (1, "Kök Kanal Anatomisi", [
        ("1.1", "Pulpa–dentin kompleksi: dokular ve terimler", ["MCT", "SIM"]),
        ("1.2", "Kanal konfigürasyonları: Vertucci ve Ahmed sınıflamaları", ["SEM", "MCT", "KLN"]),
        ("1.3", "Apikal bölge: apikal daralma, foramen, apikal delta", ["MCT", "SIM", "KLN"]),
        ("1.4", "Maksiller anterior dişler", ["MCT", "SIM"]),
        ("1.5", "Mandibular anterior dişler ve ikinci kanal", ["MCT", "SIM", "KLN"]),
        ("1.6", "Premolarlar: dallanan kanallar", ["MCT", "SIM", "KLN"]),
        ("1.7", "Maksiller molarlar ve MB2", ["MCT", "SIM", "KLN"]),
        ("1.8", "Mandibular molarlar: radix entomolaris, C-şekilli kanal", ["MCT", "KLN"]),
        ("1.9", "Komplikasyon: pulpaya ulaşan çürük, kalsifikasyon ve yaşla daralma", ["MCT", "SIM", "KLN"]),
    ]),
    (2, "Klinik Muayene, Teşhis ve Vaka Seçimi", [
        ("2.1", "Anamnez, ağrı öyküsü ve klinik muayene", ["KLN", "SEM"]),
        ("2.2", "Pulpa duyarlılık testleri ve yanıltıcı sonuçlar", ["KLN", "SEM"]),
        ("2.3", "Pulpa ve periapikal teşhis terminolojisi (AAE)", ["SEM", "KLN"]),
        ("2.4", "Vaka zorluğu değerlendirmesi (AAE) ve sevk", ["SEM", "KLN"]),
    ]),
    (3, "Endodontik Radyoloji ve KIBT", [
        ("3.1", "Paralel teknik ve açılı çekim (SLOB): üst üste binen kanallar", ["SIM", "KLN"]),
        ("3.2", "Periapikal lezyonun radyografik görünümü (PAI)", ["KLN", "SIM"]),
        ("3.3", "KIBT endikasyonları, okuma hataları ve artefaktlar", ["KLN", "SIM"]),
    ]),
    (4, "İzolasyon ve Tedaviye Hazırlık", [
        ("4.1", "Rubber dam: zor vakalarda izolasyon püf noktaları", ["KLN", "SEM"]),
        ("4.2", "Endodonti öncesi restorasyon ve kron boyu", ["KLN", "MCT"]),
    ]),
    (5, "Giriş Kavitesi ve Kanal Bulma", [
        ("5.1", "Amaç ve ilkeler: pulpa odası yasaları (Krasner–Rankow)", ["MCT", "SEM"]),
        ("5.2", "Tavana penetrasyon: “drop / fall-through” hissi", ["MCT", "SIM"]),
        ("5.3", "Pulpa odasına giriş ile kanal orifisine giriş arasındaki fark", ["MCT", "SEM"]),
        ("5.4", "Kalsifiye pulpa odası: drop hissi neden alınamaz?", ["MCT", "KLN"]),
        ("5.5", "Pulpa odası tabanını tanıma: gerçek orifisler ve yanıltıcı çukurluklar", ["MCT", "KLN"]),
        ("5.6", "MB2’yi bulma: DG-16, mikroskop, ultrasonik uçlar", ["MCT", "KLN"]),
        ("5.7", "Furkasyon perforasyonunu ve gereksiz dentin kaybını önleme", ["MCT", "SIM", "KLN"]),
        ("5.8", "Doğru–yanlış: anterior, premolar ve molar giriş kaviteleri", ["MCT", "SEM"]),
    ]),
    (6, "Çalışma Boyu", [
        ("6.1", "Apikal sınır: biyolojik gerekçe", ["MCT", "SIM"]),
        ("6.2", "Elektronik apeks bulucu ve yanıltıcı ölçümler", ["SIM", "KLN"]),
    ]),
    (7, "Kayma Yolu ve El Aletleri", [
        ("7.1", "ISO aletleri: geometri ve hareketler", ["MCT", "SEM"]),
        ("7.2", "Önceden eğilmiş K-eğe mantığı ve kayma yolu", ["MCT", "SIM"]),
    ]),
    (8, "Kanal Şekillendirme ve Şekillendirme Hataları", [
        ("8.1", "Amaçlar (Schilder) ve NiTi sistemleri", ["MCT", "SEM"]),
        ("8.2", "Kanal transportasyonu, apikal zip ve elbow", ["MCT", "SIM", "KLN"]),
        ("8.3", "Strip perforasyonu: tehlikeli bölge", ["MCT", "SIM", "KLN"]),
        ("8.4", "Apikal blokaj: oluşum ve aşma", ["MCT", "SIM"]),
    ]),
    (9, "Basamak Oluşumu (Ledge)", [
        ("9.1", "Mekanizma ve nedenler: eğri kanalda yapılan hatalar", ["MCT", "SIM"]),
        ("9.2", "Eğeyi zorlama, yanlış yönlendirme ve çalışma boyu kaybı", ["MCT", "SIM"]),
        ("9.3", "Basamak mı, blokaj mı? Ayırıcı tanı", ["MCT", "SIM", "KLN"]),
        ("9.4", "Önceden eğilmiş K-eğe ile basamağı bypass etme", ["MCT", "SEM"]),
        ("9.5", "Orijinal kanal yolunu yeniden bulma ve kayma yolu", ["MCT", "SIM"]),
        ("9.6", "Başarısız girişimlerin komplikasyonları ve sevk", ["MCT", "KLN"]),
    ]),
    (10, "Kırık Eğe Yönetimi", [
        ("10.1", "Torsiyonel kırılma ve döngüsel yorulma", ["MCT", "SEM", "KLN"]),
        ("10.2", "Kırılma öncesi uyarı belirtileri", ["MCT", "KLN"]),
        ("10.3", "Parçanın konumuna göre plan: koronal, orta, apikal, eğri ötesi", ["MCT", "SIM"]),
        ("10.4", "Bypass", ["MCT", "SIM"]),
        ("10.5", "Ultrasonik çıkarma ve staging platform", ["MCT", "KLN"]),
        ("10.6", "Mikrotüp teknikleri", ["MCT", "KLN"]),
        ("10.7", "Loop teknikleri: ticari sistemler ve el yapımı tel loop (ilke)", ["MCT", "KLN"]),
        ("10.8", "Çıkar, bypass et ya da bırak: klinik karar algoritması", ["SEM"]),
    ]),
    (11, "İrrigasyon ve Aktivasyon", [
        ("11.1", "İrriganlar: NaOCl, EDTA, CHX", ["SEM", "KLN"]),
        ("11.2", "Aktivasyon yöntemleri", ["MCT", "SEM"]),
        ("11.3", "İrrigasyon komplikasyonları ve NaOCl kazası", ["KLN", "SEM"]),
    ]),
    (12, "Kanal İçi Medikasyon", [("12.1", "Kalsiyum hidroksit: uygulama ve uzaklaştırma", ["MCT", "KLN"])]),
    (13, "Kanal Dolumu", [
        ("13.1", "Dolum maddeleri ve patlar (biyoseramikler dahil)", ["SEM", "KLN"]),
        ("13.2", "Kondensasyon teknikleri", ["MCT", "SIM", "KLN"]),
        ("13.3", "Dolumun radyografik değerlendirmesi", ["KLN", "SIM"]),
    ]),
    (14, "Endodonti Sonrası Restorasyon", [
        ("14.1", "Koronal sızıntı ve restorasyon zamanlaması", ["KLN", "SEM"]),
        ("14.2", "Post ve kor: endikasyonlar", ["MCT", "KLN"]),
    ]),
    (15, "Kanal Tedavisinin Yenilenmesi", [
        ("15.1", "Başarısız kanal tedavilerinin analizi", ["KLN", "SEM"]),
        ("15.2", "Gutta-perka uzaklaştırma", ["MCT", "KLN"]),
        ("15.3", "Post uzaklaştırma", ["MCT", "KLN"]),
        ("15.4", "Retreatment teknikleri ve atlanan kanal", ["MCT", "KLN"]),
    ]),
    (16, "Perforasyon Tamiri, MTA ve Biyoseramikler", [
        ("16.1", "Kalsiyum silikat simanlar: özellikler ve kullanım", ["SEM", "KLN"]),
        ("16.2", "Furkasyon ve strip perforasyonu tamiri", ["MCT", "KLN"]),
    ]),
    (17, "Açık Apeks, Vital Pulpa ve Rejeneratif Tedaviler", [
        ("17.1", "Pulpa kuafajı ve pulpotomi", ["MCT", "KLN"]),
        ("17.2", "Açık apeks: apikal tıkaç ve rejeneratif tedavi", ["MCT", "KLN"]),
    ]),
    (18, "Endodontik Cerrahi", [
        ("18.1", "Endikasyonlar ve KIBT ile planlama", ["KLN", "SIM"]),
        ("18.2", "Apikal rezeksiyon ve retrograd dolgu", ["MCT", "KLN"]),
    ]),
    (19, "Travmatik Diş Yaralanmaları", [("19.1", "Kırıklar ve lüksasyonlarda pulpa yönetimi (IADT)", ["KLN", "SEM"])]),
    (20, "Kök Rezorpsiyonları", [
        ("20.1", "İnternal rezorpsiyon", ["KLN", "SIM"]),
        ("20.2", "Eksternal servikal rezorpsiyon", ["KLN", "SIM"]),
    ]),
    (21, "Endodontik–Periodontal Lezyonlar", [("21.1", "Sınıflama ve ayırıcı tanı", ["KLN", "SEM"])]),
    (22, "Klinik Karar Verme, Sonuç ve Takip", [
        ("22.1", "Endodontik tedavide klinik karar verme", ["SEM", "KLN"]),
        ("22.2", "İyileşmenin değerlendirilmesi ve kalite ölçütleri (ESE)", ["KLN", "SIM"]),
    ]),
    (23, "İleri Endodontik Püf Noktaları ve El Yapımı Klinik Teknikler", [
        ("23.1", "Manuel loop tekniği (enjektör–kanül–tel): eğitim modelinde aşamalı rehber", ["MCT", "KLN", "SEM"]),
        ("23.2", "Özelleştirilmiş mikrotüp tekniği", ["MCT", "KLN"]),
        ("23.3", "Örgü (braiding) tekniği", ["MCT", "KLN"]),
        ("23.4", "Modifiye iğne teknikleri", ["MCT", "SEM"]),
        ("23.5", "Önceden eğilmiş K-eğe ve basamak bypass teknikleri", ["MCT", "SEM"]),
        ("23.6", "Kalsifiye kanal girişlerini bulma", ["MCT", "KLN"]),
        ("23.7", "Modifiye ultrasonik uç teknikleri", ["MCT", "KLN"]),
        ("23.8", "Gutta-perka ve post uzaklaştırma püf noktaları", ["MCT", "KLN"]),
        ("23.9", "Klinik irrigasyon ve izolasyon püf noktaları", ["KLN", "SEM"]),
    ]),
]

BACK = ["Ek A · Lisans arşivi (görsel başına kaynak ve lisans)", "Ek B · Kaynakça (DOI)",
        "Ek C · Kanıt düzeyi tablosu", "Ek D · Sterilizasyon ve cihaz güvenliği", "Dizin"]

if __name__ == "__main__":
    import sys
    out = [f"# {TITLE}", f"## {SUBTITLE}", "", " · ".join(AUTHORS), "",
           "Visual codes: MCT real micro-CT specimen (3D render) · SIM simulation from a specimen · KLN real clinical image "
           "(licensed) · SEM original schematic. Every chapter closes with a clinical-pearls spread: " + " · ".join(PEARLS) + ".",
           "", "**Ön bölüm:** " + " · ".join(FRONT), ""]
    for no, t, secs in CHAPTERS:
        out.append(f"### Bölüm {no} · {t}")
        out += [f"- {s} {st}  `{' '.join(v)}`" for s, st, v in secs]
        out.append("")
    out.append("**Arka bölüm:** " + " · ".join(BACK))
    open(sys.argv[1], "w").write("\n".join(out) + "\n")
