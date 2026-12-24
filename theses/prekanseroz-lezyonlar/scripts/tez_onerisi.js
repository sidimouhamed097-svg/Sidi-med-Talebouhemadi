// Bitirme tezi "Prekanseröz Lezyonlar": Tez Önerisi ve Araştırma Protokolü (düzenlenebilir Word)
// node tez_onerisi.js <kaynaklar.json> <arama_bloklari.json> <out.docx>
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, BorderStyle, PageBreak, Footer, Header, PageNumber, LevelFormat, 
} = require("docx");

const [, , refsPath, qPath, out] = process.argv;
const REFS = JSON.parse(fs.readFileSync(refsPath, "utf8"));
const Q = JSON.parse(fs.readFileSync(qPath, "utf8"));
const F = "Times New Roman";
const W = 9638; // A4 text width with 3 cm left / 2.5 cm right margin (DXA)

// ---- numbered citations (Vancouver, order of first use)
const byPmid = Object.fromEntries(REFS.map((r) => [r.pmid, r]));
const used = [];
const cite = (...p) => {
  const n = p.map((x) => {
    if (!byPmid[x]) throw new Error("ref " + x);
    if (!used.includes(x)) used.push(x);
    return used.indexOf(x) + 1;
  }).sort((a, b) => a - b);
  return `[${n.join(",")}]`;
};

// ---- text helpers: "**bold**" and "_italic_" inline markup
function runs(t, o = {}) {
  const parts = t.split(/(\*\*[^*]+\*\*|_[^_]+_)/g).filter(Boolean);
  return parts.map((s) => s.startsWith("**") ? new TextRun({ text: s.slice(2, -2), bold: true, font: F, ...o })
    : s.startsWith("_") && s.endsWith("_") && s.length > 2 ? new TextRun({ text: s.slice(1, -1), italics: true, font: F, ...o })
      : new TextRun({ text: s, font: F, ...o }));
}
const P = (t, o = {}) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 360 }, indent: { firstLine: 567 }, ...o });
const PL = (t, o = {}) => P(t, { indent: {}, ...o });
const B = (t, lvl = 0) => new Paragraph({ children: runs(t), numbering: { reference: "bul", level: lvl }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 320 } });
const N = (t) => new Paragraph({ children: runs(t), numbering: { reference: "num", level: 0 }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 320 } });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, font: F })] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: F })] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: t, font: F })] });
const CAP = (t) => new Paragraph({ children: runs(t, { size: 22 }), spacing: { before: 160, after: 80 }, keepNext: true });
const NOTE = (t) => new Paragraph({ children: runs(t, { size: 19, color: "55606B" }), spacing: { before: 60, after: 160 } });
const BR = () => new Paragraph({ children: [new PageBreak()] });

const bd = { style: BorderStyle.SINGLE, size: 4, color: "B7BEC6" };
const borders = { top: bd, bottom: bd, left: bd, right: bd };
function table(widths, rows, { head = true, size = 20, mono = false } = {}) {
  const tw = widths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: tw, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: head && i === 0,
      children: r.map((c, j) => new TableCell({
        width: { size: widths[j], type: WidthType.DXA }, borders,
        shading: head && i === 0 ? { fill: "E9ECEF", type: ShadingType.CLEAR, color: "auto" } : undefined,
        margins: { top: 60, bottom: 60, left: 100, right: 100 },
        children: String(c).split("\n").map((ln) => new Paragraph({
          children: runs(ln, { size, bold: head && i === 0 ? true : undefined, font: mono && j > 0 && i > 0 ? "Liberation Mono" : F }),
          spacing: { after: 20 },
        })),
      })),
    })),
  });
}

// ---- PMIDs
const WAR21 = "33128420", WAR07 = "17944749", KRA78 = "280847", MUL22 = "35312982", PIM25 = "39314164", IOC20 = "31803979";
const RGO21 = "33616234", RGP21 = "34009718", MUR22 = "35407401", CAR23 = "36892803", MEL18 = "29738071", SRI26 = "42947082";
const P53 = "35091134", ROK24 = "38217733", ARD26 = "42360612", ARA26 = "42493423", WAL21 = "34282854", WAL21b = "34891214";
const ADA_C = "41781073", ADA_V = "41941357", ADA_L = "42227938", ADA_S = "42803738", KUJ06 = "16731030", MEH09 = "19455705";
const PRISMA = "33782057", QUADAS = "22007046", GLOB = "38572751", ZHA24 = "38816724", ARDb = "41078233", BUE21 = "33392809", PDTA = "29362800";

// ---------------------------------------------------------------- content
const C = [];
// cover
C.push(
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 0, line: 360 }, children: [new TextRun({ text: "T.C.", bold: true, font: F, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 360 }, children: [new TextRun({ text: "BOLU ABANT İZZET BAYSAL ÜNİVERSİTESİ", bold: true, font: F, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 360 }, children: [new TextRun({ text: "DİŞ HEKİMLİĞİ FAKÜLTESİ", bold: true, font: F, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 2400 }, children: [new TextRun({ text: "[Anabilim Dalı]", font: F, size: 22, color: "55606B" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 }, children: [new TextRun({ text: "PREKANSERÖZ LEZYONLAR", bold: true, font: F, size: 40 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 2000 }, children: [new TextRun({ text: "BİTİRME TEZİ ÖNERİSİ VE ARAŞTIRMA PROTOKOLÜ", bold: true, font: F, size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Hazırlayan", font: F, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 500 }, children: [new TextRun({ text: "Muaz ALHOMSİ", bold: true, font: F, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Danışman", font: F, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 500 }, children: [new TextRun({ text: "[Unvan, Ad SOYAD]", bold: true, font: F, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Bilimsel katkı ve kaynak doğrulama", font: F, size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1000 }, children: [new TextRun({ text: "Dt. Sidi Mohamed TALEB BOUHEMADİ", bold: true, font: F, size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "BOLU – 2027", bold: true, font: F, size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600 }, children: [new TextRun({ text: "Sürüm 1.1 · 24.12.2026 · Durum: danışman onayı bekleniyor", font: F, size: 18, color: "55606B", italics: true })] }),
  BR(),
);
C.push(new Paragraph({ children: [new TextRun({ text: "İÇİNDEKİLER", bold: true, font: F, size: 26 })], alignment: AlignmentType.CENTER, spacing: { after: 200 } }),
  ...["1. Belgenin Amacı ve Kullanımı", "2. Konu, Gerekçe ve Önem", "3. Araştırma Problemi", "4. Amaç ve Hedefler", "5. Araştırma Soruları",
    "6. Tez Türü ve Araştırma Tasarımı Seçenekleri", "7. Arama Stratejisi", "8. Uygunluk Ölçütleri", "9. Seçim Süreci ve Veri Çıkarma",
    "10. Yanlılık Riski, Kanıt Kesinliği ve Sentez", "11. Etik Kurul Onayı Gerektiren Özgün Çalışma Önerileri", "12. Görsel Planı ve Lisans Politikası",
    "13. Ayrıntılı İçindekiler Planı", "14. Çalışma Takvimi", "15. Çalışma Sistemi ve Muaz Alhomsi’nin Rolü", "16. Sınırlılıklar ve Açık Konular",
    "17. Doğrulanmış Kaynak Arşivi", "Kaynaklar", "Danışman Onayı"].map((t) => new Paragraph({ children: [new TextRun({ text: t, font: F, size: 24 })], spacing: { after: 100, line: 360 } })),
  BR());

// 1
C.push(H1("1. Belgenin Amacı ve Kullanımı"),
  P("Bu belge, “Prekanseröz Lezyonlar” başlıklı bitirme tezinin kapsamını, araştırma sorularını, yöntemini ve çalışma takvimini danışman onayına sunmak için hazırlanmıştır. Danışman onayı alınmadan tez bölümlerinin yazımına geçilmeyecek; onaydan sonra bölümler aşamalı olarak geliştirilecektir."),
  P("**Başlık kuralı:** Tezin resmî başlığı “Prekanseröz Lezyonlar” olup kapakta ve tüm resmî belgelerde yalnızca bu başlık kullanılacaktır. Metin içinde ise güncel uluslararası terminoloji olan “oral potansiyel malign bozukluklar (OPMD)” terimi ve Dünya Sağlık Örgütü (DSÖ) sınıflandırması ayrıntılı biçimde açıklanacaktır."),
  P("**Bilimsel dürüstlük kuralları:** Her kaynak DOI veya PMID üzerinden doğrulanacak; uydurma kaynak, hasta verisi, istatistik veya sonuç kullanılmayacaktır. Bu belgede raporlanan arama sonuçları yalnızca gerçekten çalıştırılmış aramalardır (Bölüm 7). Yapay zekâ ile üretilmiş veya bilgisayar ortamında modellenmiş görseller hiçbir zaman gerçek hasta ya da gerçek histopatoloji görüntüsü olarak sunulmayacak, “simülasyon / eğitim modeli” olarak etiketlenecektir."));

// 2
C.push(H1("2. Konu, Gerekçe ve Önem"),
  P(`Ağız ve dudak kanserleri, GLOBOCAN 2022 verilerine göre dünya genelinde önemli bir hastalık yüküne sahiptir ${cite(GLOB)}. Oral skuamöz hücreli karsinomların bir bölümü, klinik olarak görülebilen ve kanser riski taşıyan mukozal değişikliklerden gelişir. Bu değişiklikler tarihsel olarak “prekanseröz lezyon” ve “prekanseröz durum” olarak adlandırılmış ${cite(KRA78)}, 2005’te “potansiyel malign bozukluklar” ${cite(WAR07)}, 2020’de ise “oral potansiyel malign bozukluklar (OPMD)” terimiyle güncellenmiştir ${cite(WAR21)}. DSÖ Baş-Boyun Tümörleri Sınıflandırması’nın 5. baskısı OPMD ile oral epitelyal displaziyi ayrı başlıklar olarak ele almaktadır ${cite(MUL22)}.`),
  P(`Konu, birinci basamak diş hekimi için doğrudan klinik öneme sahiptir: OPMD’lerin dünya genelindeki prevalansı yaklaşık %4,5 olarak bildirilmiş ${cite(MEL18)}; malign dönüşüm oranları ise alt tipe göre oral liken planusta %1,4’ten proliferatif verrüköz lökoplakide yaklaşık %44–50’ye kadar değişmektedir ${cite(IOC20, RGP21)}. Oral lökoplakide en güncel meta-analiz havuzlanmış dönüşüm oranını %6,64 olarak bildirmiştir ${cite(PIM25)}.`),
  P(`Son yıllarda yapay zekâ, dijital patoloji, tükürük biyobelirteçleri ve ışık temelli yöntemler gibi yeni tanı yaklaşımları hızla yayılmaktadır. Ancak Amerikan Diş Hekimleri Birliği’nin (ADA) 2026 kanıta dayalı kılavuz serisi, sitoloji, vital boyama ve ışık temelli yardımcı yöntemlerin biyopsi gereksinimini belirlemek için rutin kullanımına karşı koşullu öneri vermiş, tükürük testlerini yalnızca araştırma ortamında önermiş ve biyopsinin referans standart olduğunu vurgulamıştır ${cite(ADA_C, ADA_V, ADA_L, ADA_S)}. Yapay zekâ çalışmalarında ise yanlılık riski yüksek, dış doğrulama sınırlıdır ${cite(ROK24, ARD26)}. Bu nedenle tez, yeni yöntemlerin gerçek kanıt düzeyini klinik olarak doğrulanmış uygulamalardan açıkça ayıracaktır.`));

// 3
C.push(H1("3. Araştırma Problemi"),
  P("Diş hekimliği öğrencisi ve genel diş hekimi açısından temel sorun, (i) eski ve yeni terminolojinin bir arada kullanılması, (ii) farklı OPMD’lerin çok farklı dönüşüm risklerine sahip olması, (iii) hangi lezyonun ne zaman biyopsi veya sevk gerektirdiğinin belirsizliği ve (iv) yeni tanı yöntemlerinin kanıt düzeyinin çoğu zaman olduğundan yüksek algılanmasıdır. Tez, güncel ve doğrulanmış kanıtı eleştirel biçimde sentezleyerek klinik karar sürecine yönelik uygulanabilir bir çerçeve sunmayı hedeflemektedir."));

// 4
C.push(H1("4. Amaç ve Hedefler"),
  PL("**Genel amaç:** Prekanseröz lezyonların (OPMD) güncel DSÖ terminolojisi ve sınıflandırması, histopatolojisi, malign dönüşüm riski, erken tanısı, yeni tanı yöntemleri ve takip-tedavi yaklaşımlarına ilişkin kanıtı eleştirel olarak sentezlemek."),
  PL("**Özgül hedefler:**"),
  N("Prekanseröz lezyon kavramının OPMD terminolojisine evrimini ve DSÖ 2020 konsensüsü ile 2022 sınıflandırmasının getirdiği değişiklikleri açıklamak."),
  N("Normal oral mukoza histolojisinden invaziv karsinoma uzanan hücresel ve moleküler karsinogenez basamaklarını ve oral epitelyal displazi derecelendirme sistemlerini (DSÖ üç basamaklı ve ikili sistem) karşılaştırmak."),
  N("Her OPMD için klinik özellikleri, ayırıcı tanıyı ve meta-analizlere dayalı malign dönüşüm oranlarını sentezlemek."),
  N("Yardımcı tanı yöntemleri, biyobelirteçler, yapay zekâ ve dijital patoloji için tanısal doğruluk, kanıt kesinliği ve klinik doğrulama durumunu belirlemek."),
  N("Birinci basamak için erken tanı, biyopsi ve sevk algoritması ile risk temelli takip önerileri geliştirmek."));

// 5
C.push(H1("5. Araştırma Soruları"),
  P("Araştırma soruları, kanıtın türüne uygun çerçevelerle tanımlanmıştır: tanısal doğruluk için PIRD, prognoz için PECO / PICOTS, kavramsal sorular için yapılandırılmış anlatı soruları."),
  CAP("**Tablo 5.1.** Araştırma soruları ve çerçeveleri"),
  table([600, 3200, 3600, 2238], [
    ["No", "Soru", "Çerçeve", "Kanıt türü"],
    ["AS1", "OPMD terminolojisi ve DSÖ sınıflandırması 1978’den 2022’ye nasıl değişmiştir?", "Kavramsal; uzlaşı raporları ve DSÖ sınıflandırmaları", "Anlatı / kavramsal sentez"],
    ["AS2", "OPMD alt tiplerinde malign dönüşüm oranları ve bağımsız risk etkenleri nelerdir?", "P: OPMD tanılı hastalar · E: klinik tip, displazi, yerleşim, alışkanlık · C: etkenin yokluğu · O: OSCC gelişimi", "SR / meta-analiz, kohortlar"],
    ["AS3", "Yardımcı tanı yöntemleri ve yapay zekâ, OPMD ve erken oral kanseri ayırt etmede ne kadar doğrudur?", "P: klinik lezyonu olan hastalar · I: indeks test · R: histopatoloji · D: duyarlılık, özgüllük, AUC", "Tanısal doğruluk SR, kılavuzlar"],
    ["AS4", "p53, Ki-67 ve diğer biyobelirteçler dönüşüm riskini bağımsız olarak öngörüyor mu?", "P: OPMD · E: belirteç ekspresyonu · O: malign dönüşüm", "Prognostik SR"],
    ["AS5", "Güncel kanıta göre OPMD’lerde takip ve tedavi yaklaşımı nasıl olmalıdır?", "Kılavuzlar ve SR’ler", "Anlatı + kılavuz sentezi"],
  ]));

// 6
C.push(H1("6. Tez Türü ve Araştırma Tasarımı Seçenekleri"),
  P("Bir literatür derlemesi ile sistematik derleme arasındaki fark tezde açıkça korunacaktır. **Literatür (anlatı) derlemesi** konuyu geniş biçimde ele alır, ancak tekrarlanabilir bir arama ve seçim süreci iddia etmez. **Sistematik derleme** ise önceden kaydedilmiş bir protokole, tekrarlanabilir aramalara, iki bağımsız değerlendiriciye ve PRISMA 2020 raporlamasına dayanır " + cite(PRISMA) + "; tanısal doğruluk derlemelerinde PRISMA-DTA uzantısı kullanılır " + cite(PDTA) + ". Danışmanın seçimine sunulan üç seçenek aşağıdadır."),
  CAP("**Tablo 6.1.** Tasarım seçenekleri"),
  table([1300, 3700, 2400, 2238], [
    ["Seçenek", "Kapsam", "Gereksinimler", "Öneri"],
    ["A. Yapılandırılmış literatür derlemesi", "Tüm başlıklar (Bölüm 13). Arama stratejisi şeffaf biçimde raporlanır, ancak “sistematik derleme” olarak adlandırılmaz.", "Danışman onayı; etik kurul gerekmez.", "Tezin ana gövdesi için önerilir."],
    ["B. Sistematik derleme ± meta-analiz", "Tek odaklı soru: örn. AS3 (klinik fotoğraflarda yapay zekânın tanısal doğruluğu) veya AS2 (lökoplakide displazi derecesine göre dönüşüm).", "PROSPERO kaydı, iki bağımsız değerlendirici, QUADAS-2 / QUIPS, GRADE, PRISMA 2020 ve PRISMA-DTA.", "Zaman ve ikinci değerlendirici varsa, A’nın içinde bir bölüm olarak önerilir."],
    ["C. Küçük özgün çalışma", "Bölüm 11’deki önerilerden biri.", "Danışman onayı ve Klinik Araştırmalar Etik Kurulu onayı; veri toplamaya onaydan önce başlanmaz.", "Danışmanın kararına bağlı, isteğe bağlı."],
  ]),
  P("**Önerilen kombinasyon:** Seçenek A tezin ana gövdesini oluşturur; danışman uygun görürse Seçenek B, “Bulgular / Literatür Sentezi” bölümünde tek bir odaklı soru için uygulanır. Seçenek C ancak etik kurul onayı alınabilecek süre varsa planlanır."));

// 7 search
const hits = [
  ["S1", "OPMD bloğu (tüm yıllar)", "#OPMD", "18.905"],
  ["S2", "S1, 2020–2026", "#OPMD AND 2020:2026[dp]", "5.656"],
  ["S3", "S2 içinde SR / meta-analiz", "#OPMD AND (systematic review[pt] OR meta-analysis[pt]) AND 2020:2026[dp]", "382"],
  ["S4", "Malign dönüşüm SR / MA (2020–2026)", "#OPMD AND \"malignant transformation\"[tiab] AND (systematic review[pt] OR meta-analysis[pt]) AND 2020:2026[dp]", "90"],
  ["S5", "Yapay zekâ + klinik görüntü", "(#OPMD OR #CA) AND #AI AND #IMG", "150"],
  ["S6", "S5, 2023–2026", "S5 AND 2023:2026[dp]", "121"],
  ["S7", "S5 + tanısal doğruluk terimleri", "S5 AND (sensitivity[tiab] OR specificity[tiab] OR accuracy[tiab] OR AUC[tiab])", "112"],
  ["S8", "Tükürük biyobelirteçleri (2020–2026)", "#OPMD AND saliva*[tiab] AND biomarker*[tiab] AND 2020:2026[dp]", "241"],
  ["S9", "p53 / Ki-67 ve malign dönüşüm", "#OPMD AND (p53[tiab] OR Ki-67[tiab] OR Ki67[tiab]) AND \"malignant transformation\"[tiab]", "158"],
  ["S10", "Yardımcı yöntemler + doğruluk", "#OPMD AND (autofluorescence OR \"toluidine blue\" OR \"brush biopsy\" OR cytology)[tiab] AND (sensitivity OR specificity)[tiab]", "234"],
];
C.push(H1("7. Arama Stratejisi"),
  H2("7.1. Veri tabanları ve durum"),
  B("**PubMed / MEDLINE:** Ön aramalar 24.12.2026 tarihinde çalıştırılmıştır; sonuç sayıları Tablo 7.2’dedir."),
  B("**Scopus ve Web of Science:** Bu belgenin hazırlandığı ortamdan erişilemedi; bu nedenle henüz arama yapılmamıştır ve sonuç bildirilmemektedir. Aramalar, Muaz Alhomsi tarafından BAİBÜ kütüphanesi kurumsal erişimi üzerinden aynı mantıkla uyarlanarak çalıştırılacak; tarih ve sonuç sayıları arama kayıt formuna (Ek B) işlenecektir."),
  B("**Kılavuzlar ve kitaplar:** DSÖ Baş-Boyun Tümörleri Sınıflandırması (5. baskı), ADA 2026 kılavuz serisi, Neville’s Oral and Maxillofacial Pathology. Kitap bölümleri, basılı/elektronik baskı bilgisiyle kütüphaneden doğrulanacaktır."),
  B("**Ek kaynaklar:** Dahil edilen derlemelerin kaynakça taraması ve ileri atıf taraması; Cochrane Library."),
  H2("7.2. Arama blokları"),
  P("Aramalar, birbirine AND ile bağlanan kavram bloklarından oluşur. Bloklar MeSH terimleri ile başlık/özet ([tiab]) serbest metin terimlerini birleştirir. Bloklar ayrıca makine tarafından okunabilir biçimde arama_bloklari.json dosyasında saklanmaktadır."),
  CAP("**Tablo 7.1.** PubMed arama blokları"),
  table([1500, 8138], [["Blok", "PubMed sözdizimi"], ["#OPMD", Q.opmd], ["#CA", Q.ca], ["#AI", Q.ai], ["#IMG", Q.img]], { size: 16, mono: true }),
  CAP("**Tablo 7.2.** PubMed ön arama sonuçları (24.12.2026)"),
  table([700, 2600, 5138, 1200], [["No", "Amaç", "Sorgu", "Kayıt"], ...hits], { size: 17 }),
  NOTE("Sayılar, PubMed E-utilities ile aynı gün elde edilmiştir ve PubMed’in güncellenmesiyle değişebilir. Kesin arama, protokol onaylandıktan sonra yeniden çalıştırılacak ve PRISMA akış diyagramında yalnızca o aramanın sayıları raporlanacaktır."));

// 8
C.push(H1("8. Uygunluk Ölçütleri"),
  CAP("**Tablo 8.1.** Dahil etme ve hariç tutma ölçütleri"),
  table([2400, 3619, 3619], [
    ["Ölçüt", "Dahil etme", "Hariç tutma"],
    ["Çalışma türü", "SR ve meta-analizler (öncelik 2020–2026), kılavuzlar, uzlaşı raporları, prospektif / retrospektif kohortlar, tanısal doğruluk çalışmaları", "Görüş yazıları (kavramsal bölümler dışında), tek olgu sunumları (görsel örnek dışında), konferans özetleri"],
    ["Popülasyon", "DSÖ tanımına uyan OPMD tanılı insanlar; klinik lezyonu olan hastalar", "Yalnızca hayvan veya hücre kültürü çalışmaları (moleküler bölüm dışında)"],
    ["Referans standart", "Histopatolojik tanı", "Referans standardı olmayan tanısal çalışmalar"],
    ["Dil ve tarih", "İngilizce ve Türkçe; temel konularda tarih sınırı yok, yeni yöntemlerde 2015–2026", "Tam metnine ulaşılamayan çalışmalar (gerekçesiyle kaydedilir)"],
  ]));

// 9
C.push(H1("9. Seçim Süreci ve Veri Çıkarma"),
  B("Kayıtlar bir kaynakça yöneticisine (Zotero) aktarılır, yinelenenler ayıklanır."),
  B("Başlık-özet ve tam metin taraması iki aşamalıdır. Seçenek B uygulanırsa tarama, Muaz Alhomsi ve ikinci bir değerlendirici tarafından bağımsız yapılır; anlaşmazlıklar danışmanla çözülür ve uyum Cohen kappa ile raporlanır."),
  B("Veri çıkarma formu: yazar, yıl, ülke, tasarım, örneklem, OPMD tipi, tanı ölçütü, takip süresi, sonuç (dönüşüm oranı; duyarlılık, özgüllük, AUC), yanlılık değerlendirmesi."),
  B("Her sayısal veri, kaynak makalenin özet veya tam metnindeki yeriyle (tablo/şekil numarası) birlikte kaydedilir; okuma kartında doğrulama işareti bulunmayan hiçbir sayı teze girmez."));

// 10
C.push(H1("10. Yanlılık Riski, Kanıt Kesinliği ve Sentez"),
  CAP("**Tablo 10.1.** Değerlendirme araçları"),
  table([3000, 3300, 3338], [
    ["Çalışma türü", "Araç", "Not"],
    ["Tanısal doğruluk", "QUADAS-2 " + cite(QUADAS), "Hasta seçimi, indeks test, referans standart, akış-zamanlama"],
    ["Prognoz / dönüşüm kohortları", "QUIPS", "Takip kaybı ve karıştırıcı etkenler"],
    ["Prevalans çalışmaları", "JBI kontrol listesi", "Örneklem çerçevesi"],
    ["Sistematik derlemeler", "AMSTAR-2", "Derleme kalitesi; “kritik düzeyde düşük” bulgular ayrıca belirtilir"],
    ["Yapay zekâ çalışmaları", "QUADAS-2 (+ yapay zekâya özgü maddeler), PROBAST", "Dış doğrulama, veri sızıntısı, hasta düzeyinde bölme"],
    ["Kanıt kesinliği", "GRADE", "Yüksek, orta, düşük, çok düşük"],
  ]),
  P("Seçenek B’de meta-analiz uygulanırsa tanısal doğruluk için iki değişkenli rastgele etkiler modeli, oranlar için rastgele etkiler modeli kullanılacak; heterojenlik I² ile, yayın yanlılığı uygun durumlarda huni grafiği ile incelenecektir. İstatistiksel analiz danışman ve gerekirse biyoistatistik desteğiyle yapılacaktır. Seçenek A’da sentez, kanıt tabloları ve GRADE düzeyleriyle anlatı biçiminde sunulacaktır."));

// 11
C.push(H1("11. Etik Kurul Onayı Gerektiren Özgün Çalışma Önerileri"),
  P("Aşağıdaki öneriler yalnızca taslak fikirlerdir. Hiçbiri için veri toplanmamıştır; danışman onayı ve Klinik Araştırmalar Etik Kurulu onayı alınmadan hiçbir veri toplanmayacak ve hasta kaydına erişilmeyecektir."),
  CAP("**Tablo 11.1.** Özgün çalışma önerileri"),
  table([2200, 3700, 3738], [
    ["Öneri", "Tasarım ve sonuç ölçütü", "Gereksinim ve uygulanabilirlik"],
    ["C1. Retrospektif biyopsi arşivi çalışması", "Fakülte ağız patolojisi arşivinde belirli yıllar arasında OPMD tanılı biyopsilerin klinik tip, yerleşim, displazi derecesi ve dağılımının tanımlayıcı analizi", "Etik kurul onayı, kurum izni, anonimleştirme; patoloji arşivine erişim. Bitirme tezi süresine en uygun özgün çalışma."],
    ["C2. Bilgi-tutum anketi", "Diş hekimliği öğrencileri ve hekimlerde OPMD terminolojisi, biyopsi ve sevk bilgisi; doğrulanmış veya önceden test edilmiş anket", "Etik kurul onayı, bilgilendirilmiş onam, güç analizi."],
    ["C3. Gözlemciler arası uyum", "Anonimleştirilmiş histopatoloji görüntülerinde DSÖ üç basamaklı ve ikili displazi derecelendirmesinin uyumu (kappa)", "Patolog katılımı, etik kurul onayı; zaman gereksinimi yüksek."],
  ]));

// 12
C.push(H1("12. Görsel Planı ve Lisans Politikası"),
  B("**Gerçek klinik ve histopatoloji görselleri:** Yalnızca CC BY 4.0 (veya daha serbest) lisanslı açık erişimli yayınlardan, kaynak ve lisans bilgisiyle alınacaktır. CC BY-NC-ND lisanslı görseller yeniden üretilmeyecek, yalnızca kaynak olarak gösterilecektir. Bu aşamada PMC açık erişim veri kümesinden üç lisanslı görsel 300 ppi çözünürlükte alınmış ve örnek sayfalarda kullanılmıştır: Zhang ve ark. 2024, PVL klinik ve histopatoloji görüntüleri " + cite(ZHA24) + "; Mahmood ve ark. 2026, displazi özelliklerinin H&E görüntüleri " + cite("41450095") + " (her ikisi CC BY 4.0)."),
  B("**Özgün 3B eğitim modelleri:** Normal epitelden hafif, orta ve ağır displaziye, karsinoma in situ ve invaziv karsinoma uzanan seri; Blender ile özgün olarak üretilecek ve her şekilde “Eğitim modeli – gerçek doku değildir” etiketi bulunacaktır."),
  B("**Özgün şemalar ve grafikler:** Lezyon yerleşim haritaları, klinik-histoloji karşılaştırma panoları, ayırıcı tanı tabloları, kaynaklı malign dönüşüm grafikleri, erken tanı / biyopsi / sevk algoritmaları. Grafiklerdeki her sayı kaynak gösterilerek kullanılacaktır."),
  B("**Lisans kaydı:** Her görsel için kaynak, DOI, lisans, değişiklikler ve izin durumu bir lisans tablosunda (Ek C) tutulacaktır."),
  B("**Hasta fotoğrafları:** Fakülte arşivinden görsel kullanılırsa yalnızca etik kurul onayı ve yazılı hasta onamı ile, kimliği belirlenemeyecek biçimde kullanılacaktır."));

// 13 TOC plan
const toc = [
  ["Ön bölümler", "Kapak · İç kapak · Onay sayfası · Etik beyan · Teşekkür · Türkçe özet ve anahtar kelimeler · İngilizce abstract ve keywords · İçindekiler · Kısaltmalar · Şekiller ve tablolar listesi"],
  ["1. Giriş ve Amaç", "Sorunun tanımı, epidemiyoloji, tezin amacı ve araştırma soruları"],
  ["2. Genel Bilgiler", "2.1 Prekanseröz lezyondan OPMD’ye terminoloji · 2.2 DSÖ 2020 konsensüsü ve 2022 sınıflandırması · 2.3 Normal oral mukoza histolojisi · 2.4 Hücresel ve moleküler karsinogenez (alan kanserleşmesi, TP53, p16, LOH) · 2.5 Oral epitelyal displazi ve derecelendirme · 2.6 Lökoplaki · 2.7 Eritroplaki ve eritrolökoplaki · 2.8 Proliferatif verrüköz lökoplaki · 2.9 Oral liken planus ve oral likenoid lezyonlar · 2.10 Oral submüköz fibrozis · 2.11 Aktinik keilit · 2.12 Diğer OPMD’ler (ters sigara içiciler, lupus, diskeratozis konjenita, kronik GVHD, epidermolizis bülloza) · 2.13 Malign dönüşüm risk etkenleri · 2.14 OSCC’ye ilerleme"],
  ["3. Gereç ve Yöntem", "Derleme türü, arama stratejisi, uygunluk ölçütleri, seçim, veri çıkarma, yanlılık riski, GRADE; Seçenek B/C uygulanırsa ilgili yöntem"],
  ["4. Bulgular / Literatür Sentezi", "4.1 Klinik muayene ve erken tanı · 4.2 Ayırıcı tanı · 4.3 Biyopsi endikasyonları ve tekniği · 4.4 Histopatolojik değerlendirme · 4.5 Yardımcı tanı yöntemleri (vital boyama, sitoloji, otofloresans) · 4.6 Tükürük biyobelirteçleri · 4.7 p53, Ki-67 ve diğer belirteçler · 4.8 Yapay zekâ ve derin öğrenme · 4.9 Dijital patoloji · 4.10 Risk tahmin modelleri · 4.11 Takip ve tedavi"],
  ["5. Tartışma", "Bulguların eleştirel değerlendirmesi; klinik olarak doğrulanmış ve araştırma aşamasındaki yöntemlerin ayrımı; sınırlılıklar"],
  ["6. Sonuç ve Öneriler", "Birinci basamak için öneriler, karar algoritması, gelecekteki araştırma gereksinimleri"],
  ["Kaynaklar", "Fakülte kılavuzunun istediği biçimde (taslakta Vancouver)"],
  ["Ekler", "Ek A: Arama stratejileri · Ek B: Arama kayıt formu · Ek C: Görsel lisans tablosu · Ek D: Veri çıkarma formu · Ek E: Etik kurul belgeleri (varsa)"],
];
C.push(H1("13. Ayrıntılı İçindekiler Planı"),
  P("Plan, fakültenin bitirme tezi usul ve esaslarında belirtilen bölüm sırasına göre hazırlanmış olup resmî kılavuz incelendikten sonra numaralandırma ve biçim buna göre uyarlanacaktır."),
  table([2400, 7238], [["Bölüm", "İçerik"], ...toc]));

// 14 timeline
C.push(H1("14. Çalışma Takvimi"),
  table([1600, 4600, 3438], [
    ["Hafta", "İş paketi", "Çıktı"],
    ["1–2", "Danışman görüşmesi, tasarım seçimi, BAİBÜ kılavuzunun incelenmesi", "Onaylı protokol"],
    ["3–4", "Scopus / WoS aramaları, kesin PubMed araması, tarama", "Arama kayıt formu, PRISMA akışı"],
    ["5–8", "Bölüm 2 (Genel Bilgiler) yazımı, okuma kartları", "Bölüm 2 taslağı"],
    ["9–12", "Bölüm 4 sentezi, kanıt tabloları, GRADE", "Bölüm 4 taslağı"],
    ["13–14", "Görseller, 3B modeller, algoritmalar", "Şekil seti ve lisans tablosu"],
    ["15–16", "Giriş, Tartışma, Sonuç, Özet / Abstract", "Tam taslak"],
    ["17–18", "Danışman düzeltmeleri, biçim kontrolü", "Son Word ve PDF"],
    ["19–20", "Savunma sunumu ve jüri soruları provası", "PowerPoint, soru-cevap seti"],
  ]),
  NOTE("Takvim, danışmanın belirleyeceği teslim tarihine göre güncellenecektir. Seçenek C seçilirse etik kurul süreci için en az 4–8 hafta ek süre öngörülmelidir."));

// 15 working system
C.push(H1("15. Çalışma Sistemi ve Muaz Alhomsi’nin Rolü"),
  P("Tez, Muaz Alhomsi’nin araştırmanın her aşamasında etkin olarak yer aldığı bir sistemle yürütülecektir. Yazım desteği, öğrencinin okuma, yorumlama ve doğrulama sorumluluğunun yerine geçmez."),
  B("**Okuma kartları:** Her temel kaynak için tek sayfalık kart: soru, tasarım, örneklem, ana sonuç (sayfa/tablo numarasıyla), sınırlılık, teze katkısı."),
  B("**Kaynak doğrulama:** Her kaynağın DOI ve PMID’si PubMed ve yayıncı sayfasından kontrol edilir; doğrulama tarihi kaynak arşivine işlenir."),
  B("**Haftalık görevler:** Her hafta bir okuma listesi, iki okuma kartı ve bir bölüm alt başlığının taslağı; haftalık kısa danışman raporu."),
  B("**Sayı kontrolü:** Teze giren her yüzde, oran ve güven aralığı, Muaz tarafından kaynak metinle karşılaştırılarak işaretlenir."),
  B("**Savunma hazırlığı:** Her bölüm için olası jüri soruları ve yanıtları birlikte hazırlanır."),
  B("**Bilimsel katkı:** Dt. Sidi Mohamed Taleb Bouhemadi; kaynak doğrulama, görsel lisans kontrolü ve bilimsel içerik desteği. Tezin yazarı ve sorumlusu Muaz Alhomsi’dir; katkı, Teşekkür bölümünde ve fakülte kurallarının izin verdiği biçimde belirtilecektir."));

// 16 limits
C.push(H1("16. Sınırlılıklar ve Açık Konular"),
  B("**BAİBÜ resmî kılavuzları:** Bitirme Tezi Usul ve Esasları ile Tez Yazım Kılavuzu bu ortamdan indirilemedi. Kapak, kenar boşlukları, yazı tipi, kaynak gösterim biçimi ve bölüm numaralandırması kılavuzun PDF’i sağlandıktan sonra kesinleştirilecektir."),
  B("**Danışman ve anabilim dalı:** Belirlenince kapak ve onay sayfasına işlenecektir."),
  B("**Scopus / WoS:** Bölüm 7.1’de açıklandığı gibi henüz aranmamıştır."),
  B("**Lisanslı görseller:** İlk üç CC BY 4.0 görsel alındı (Bölüm 12). Lökoplaki, eritroplaki, OSF, OLP ve aktinik keilit için ek görseller bölüm yazımı sırasında aynı yolla bulunacaktır."),
  B("**Neville’s ve DSÖ kitabı:** Baskı ve sayfa bilgisi kütüphane kopyasından doğrulanacaktır."));

// 17 reference archive
const rrows = REFS.map((r, i) => [String(i + 1), `${r.authors[0]}${r.authors.length > 1 ? " ve ark." : ""} (${r.year}). ${r.title.replace(/\.$/, "")}. ${r.journal}`, r.doi || "–", r.pmid]);
C.push(H1("17. Doğrulanmış Kaynak Arşivi"),
  P(`Aşağıdaki ${REFS.length} kaynak, 24.12.2026 tarihinde PubMed kayıtları üzerinden doğrulanmıştır; özetleri okunmuş ve bu belgede kullanılan her sayı özet metniyle karşılaştırılmıştır. Arşiv, makine tarafından okunabilir biçimde kaynaklar.json dosyasında da tutulmaktadır.`),
  table([500, 5638, 2300, 1200], [["No", "Kaynak", "DOI", "PMID"], ...rrows], { size: 16 }));

// references cited
C.push(BR(), H1("Kaynaklar"));
used.forEach((p, i) => {
  const r = byPmid[p];
  const au = r.authors.slice(0, 6).join(", ") + (r.authors.length > 6 ? ", et al" : "");
  C.push(new Paragraph({
    children: [new TextRun({ text: `${i + 1}. ${au}. ${r.title.replace(/\.$/, "")}. ${r.journal}. ${r.year};${r.volume}${r.issue ? "(" + r.issue + ")" : ""}${r.pages ? ":" + r.pages : ""}.${r.doi ? " doi:" + r.doi : ""} PMID: ${p}.`, font: F, size: 21 })],
    spacing: { after: 80, line: 276 }, indent: { left: 400, hanging: 400 },
  }));
});

// approval
C.push(BR(), H1("Danışman Onayı"),
  P("Bu tez önerisi ve araştırma protokolü tarafımca incelenmiştir. Seçilen tasarım ve ek notlar aşağıda belirtilmiştir."),
  table([3200, 6438], [["Alan", "Danışman notu"], ["Onaylanan tasarım", "☐ A   ☐ A + B   ☐ A + C   ☐ Diğer: ……"], ["Değişiklik istekleri", " \n \n "], ["Danışman (Unvan, Ad Soyad)", " "], ["Tarih / İmza", " "]], { size: 22 }));

const doc = new Document({
  creator: "Muaz Alhomsi", title: "Prekanseröz Lezyonlar – Tez Önerisi ve Araştırma Protokolü",
  styles: {
    default: { document: { run: { font: F, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 28, bold: true, font: F }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 24, bold: true, font: F }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 24, bold: true, italics: true, font: F }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1418, bottom: 1418, left: 1701, right: 1418 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Prekanseröz Lezyonlar · Tez Önerisi ve Araştırma Protokolü", font: F, size: 17, color: "7A848E" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: F, size: 20 })] })] }) },
    children: C,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("docx", out, "cited", used.length); });
