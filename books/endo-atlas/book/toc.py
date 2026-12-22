"""Endodonti Klinik Atlası: the book's table of contents (single source for TOC.md and the printed contents pages).

Each chapter: (no, title, [(section no, title, [planned visual types])]). Visual-type codes, as printed in the book:
  MCT  3B render from a real micro-CT specimen        SIM  simulation computed from a specimen (DRR, virtual section)
  KLN  real clinical photo / radiograph / CBCT (licensed)  SEM  original schematic drawing
"""
TITLE = "Endodonti Klinik Atlası"
SUBTITLE = "Kök Kanal Anatomisinden İleri Klinik Uygulamalara"
AUTHORS = ["Dt. Sidi Mohamed Taleb Bouhemadi", "Dt. Muaz Alhomsi"]

FRONT = ["Önsöz", "Atlas nasıl kullanılır: görsel türleri ve işaretler", "Kısaltmalar ve terimler"]

CHAPTERS = [
    (1, "Kök Kanal Anatomisi", [
        ("1.1", "Pulpa–dentin kompleksi: dokular ve terimler", ["MCT", "SIM"]),
        ("1.2", "Kanal konfigürasyonları: Vertucci ve Ahmed sınıflamaları", ["SEM", "MCT", "KLN"]),
        ("1.3", "Apikal bölge: apikal daralma, foramen, apikal delta", ["MCT", "SIM"]),
        ("1.4", "Maksiller anterior dişler", ["MCT", "SIM", "KLN"]),
        ("1.5", "Mandibular anterior dişler ve ikinci kanal", ["MCT", "SIM", "KLN"]),
        ("1.6", "Premolarlar: dallanan kanallar", ["MCT", "SIM", "KLN"]),
        ("1.7", "Maksiller molarlar ve MB2", ["MCT", "SIM", "KLN"]),
        ("1.8", "Mandibular molarlar: radix entomolaris, C-şekilli kanal", ["MCT", "KLN"]),
        ("1.9", "Komplikasyon: pulpaya ulaşan çürük, kalsifikasyon ve yaşla daralma", ["MCT", "SIM", "KLN"]),
    ]),
    (2, "Klinik Muayene ve Teşhis", [
        ("2.1", "Anamnez, ağrı öyküsü ve klinik muayene", ["KLN", "SEM"]),
        ("2.2", "Pulpa duyarlılık testleri ve sınırları", ["KLN", "SEM"]),
        ("2.3", "Pulpa ve periapikal teşhis terminolojisi (AAE)", ["SEM", "KLN"]),
        ("2.4", "Vaka zorluğu değerlendirmesi ve sevk", ["SEM", "KLN"]),
    ]),
    (3, "Endodontik Radyoloji ve KIBT", [
        ("3.1", "Paralel teknik ve açılı çekim (SLOB)", ["SIM", "KLN"]),
        ("3.2", "Periapikal lezyonun radyografik görünümü (PAI)", ["KLN", "SIM"]),
        ("3.3", "KIBT endikasyonları, okuma ve artefaktlar", ["KLN", "SIM"]),
    ]),
    (4, "İzolasyon ve Tedaviye Hazırlık", [
        ("4.1", "Rubber dam uygulaması", ["KLN", "SEM"]),
        ("4.2", "Endodonti öncesi restorasyon ve kron boyu", ["KLN", "MCT"]),
    ]),
    (5, "Giriş Kavitesi", [
        ("5.1", "Genel ilkeler ve pulpa odası yasaları", ["MCT", "SEM"]),
        ("5.2", "Anterior dişlerde giriş", ["MCT", "KLN"]),
        ("5.3", "Premolarlarda giriş", ["MCT", "KLN"]),
        ("5.4", "Molarlarda giriş ve kanal arama", ["MCT", "KLN"]),
        ("5.5", "Komplikasyonlar: perforasyon, oyuk, atlanan kanal", ["MCT", "KLN"]),
    ]),
    (6, "Çalışma Boyu", [
        ("6.1", "Apikal sınır: biyolojik gerekçe", ["MCT", "SIM"]),
        ("6.2", "Elektronik apeks bulucu ve radyografik doğrulama", ["SIM", "KLN"]),
    ]),
    (7, "Kayma Yolu ve El Aletleri", [
        ("7.1", "ISO aletleri: geometri ve kullanım hareketleri", ["MCT", "SEM"]),
        ("7.2", "Kayma yolu oluşturma", ["MCT", "SIM"]),
    ]),
    (8, "Kanal Şekillendirme", [
        ("8.1", "Şekillendirmenin amaçları (Schilder)", ["MCT", "SIM"]),
        ("8.2", "NiTi metalurjisi ve döner/resiprokal sistemler", ["MCT", "SEM"]),
        ("8.3", "Eğri ve şerit kanallarda şekillendirme", ["MCT", "SIM", "KLN"]),
        ("8.4", "Hatalar: basamak, transportasyon, zip, perforasyon", ["MCT", "SIM", "KLN"]),
    ]),
    (9, "İrrigasyon ve Aktivasyon", [
        ("9.1", "İrriganlar: NaOCl, EDTA, CHX", ["SEM", "KLN"]),
        ("9.2", "Aktivasyon yöntemleri", ["MCT", "SEM"]),
        ("9.3", "Komplikasyon: hipoklorit kazası", ["KLN", "SEM"]),
    ]),
    (10, "Kanal İçi Medikasyon", [("10.1", "Kalsiyum hidroksit: endikasyon, uygulama, uzaklaştırma", ["MCT", "KLN"])]),
    (11, "Kanal Dolumu", [
        ("11.1", "Dolum maddeleri ve patlar (biyoseramikler dahil)", ["SEM", "KLN"]),
        ("11.2", "Soğuk lateral ve sıcak vertikal kondensasyon", ["MCT", "SIM", "KLN"]),
        ("11.3", "Tek kon ve hidrolik kondensasyon", ["MCT", "KLN"]),
        ("11.4", "Dolumun radyografik değerlendirmesi", ["KLN", "SIM"]),
    ]),
    (12, "Endodonti Sonrası Restorasyon", [
        ("12.1", "Koronal sızıntı ve restorasyon zamanlaması", ["KLN", "SEM"]),
        ("12.2", "Post ve kor: endikasyonlar", ["MCT", "KLN"]),
    ]),
    (13, "Prosedürel Komplikasyonlar", [
        ("13.1", "Alet kırığı: önleme ve yönetim", ["MCT", "KLN"]),
        ("13.2", "Perforasyon tamiri (kalsiyum silikat simanlar)", ["MCT", "KLN"]),
    ]),
    (14, "Kanal Tedavisinin Yenilenmesi", [
        ("14.1", "Başarısızlığın nedenleri ve karar", ["KLN", "SEM"]),
        ("14.2", "Dolgunun ve postun sökülmesi", ["MCT", "KLN"]),
    ]),
    (15, "Endodontik Cerrahi", [
        ("15.1", "Endikasyonlar ve KIBT ile planlama", ["KLN", "SIM"]),
        ("15.2", "Apikal rezeksiyon ve retrograd dolgu", ["MCT", "KLN"]),
    ]),
    (16, "Travmatik Diş Yaralanmaları", [("16.1", "Kırıklar ve lüksasyonlarda pulpa yönetimi (IADT)", ["KLN", "SEM"])]),
    (17, "Vital Pulpa Tedavileri ve Rejeneratif Endodonti", [
        ("17.1", "Pulpa kuafajı ve pulpotomi", ["MCT", "KLN"]),
        ("17.2", "Açık apeksli dişler: apeksifikasyon ve rejeneratif tedavi", ["MCT", "KLN"]),
    ]),
    (18, "Kök Rezorpsiyonları", [
        ("18.1", "İnternal rezorpsiyon", ["KLN", "SIM"]),
        ("18.2", "Eksternal servikal rezorpsiyon", ["KLN", "SIM"]),
    ]),
    (19, "Endodontik–Periodontal Lezyonlar", [("19.1", "Sınıflama ve ayırıcı tanı", ["KLN", "SEM"])]),
    (20, "Tedavi Sonucu ve Takip", [
        ("20.1", "İyileşmenin değerlendirilmesi", ["KLN", "SIM"]),
        ("20.2", "Kalite ölçütleri ve kontrol aralıkları (ESE)", ["SEM", "KLN"]),
    ]),
]

BACK = ["Ek A · Lisans arşivi (görsel başına kaynak ve lisans)", "Ek B · Kaynakça (DOI)", "Dizin"]

if __name__ == "__main__":
    import sys
    out = [f"# {TITLE}", f"## {SUBTITLE}", "", " · ".join(AUTHORS), "",
           "Visual codes: MCT real micro-CT specimen (3D render) · SIM simulation from a specimen · KLN real clinical image "
           "(licensed) · SEM original schematic.", "", "**Ön bölüm:** " + " · ".join(FRONT), ""]
    for no, t, secs in CHAPTERS:
        out.append(f"### Bölüm {no} · {t}")
        out += [f"- {s} {st}  `{' '.join(v)}`" for s, st, v in secs]
        out.append("")
    out.append("**Arka bölüm:** " + " · ".join(BACK))
    open(sys.argv[1], "w").write("\n".join(out) + "\n")
