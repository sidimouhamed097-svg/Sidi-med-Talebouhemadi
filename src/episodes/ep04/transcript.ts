// Ep04 narration (Turkish): public/episodes/ep04/Voice_Clean_Fast.m4a (44.4 s, mono, unchanged).
// From transcript.raw.json (faster-whisper large-v3, language "tr"), reviewed by hand.
// Fixes: perkisyon→perküsyon, ipuçlar→ipuçları, hikayeyi→hikâyeyi (TDK). Words after a pause are snapped
// to the end of the silence (silencedetect -38 dB, d 0.15).
import type { Word } from "../../studio";

export const VOICE = "episodes/ep04/Voice_Clean_Fast.m4a";
/** «doğru tanıdır»: the branded outro enters on the final words. */
export const OUTRO_START = 43.06;

export const LINES: Word[][] = [
  [{ w: "Dişiniz", start: 0.23, end: 0.46 }, { w: "geceleri", start: 0.46, end: 1.06 }, { w: "uyutmayacak", start: 1.06, end: 1.56 }, { w: "kadar", start: 1.56, end: 1.76 }, { w: "ağrıyor", start: 1.76, end: 2.22, hl: true }],
  [{ w: "ama", start: 2.22, end: 2.62 }, { w: "röntgeninizde", start: 2.62, end: 3.26, hl: true }, { w: "hiçbir", start: 3.26, end: 3.52 }, { w: "problem", start: 3.52, end: 3.96 }, { w: "görünmüyor.", start: 3.96, end: 4.62, hl: true }],
  [{ w: "Peki", start: 4.96, end: 5.18 }, { w: "bu", start: 5.18, end: 5.38 }, { w: "nasıl", start: 5.38, end: 5.68 }, { w: "mümkün", start: 5.68, end: 6.06 }, { w: "olabilir?", start: 6.06, end: 6.6, hl: true }],
  [{ w: "Çünkü", start: 7.25, end: 7.45 }, { w: "her", start: 7.45, end: 7.56 }, { w: "diş", start: 7.56, end: 7.78 }, { w: "problemi", start: 7.78, end: 8.3 }],
  [{ w: "röntgende", start: 8.3, end: 8.78, hl: true }, { w: "görünmek", start: 8.78, end: 9.24 }, { w: "zorunda", start: 9.24, end: 9.54 }, { w: "değildir.", start: 9.54, end: 10.12, hl: true }],
  [{ w: "Örneğin,", start: 10.59, end: 10.92 }, { w: "dişin", start: 11.15, end: 11.34 }, { w: "içindeki", start: 11.34, end: 11.8 }, { w: "canlı", start: 11.8, end: 12.12, hl: true }, { w: "doku", start: 12.12, end: 12.4 }],
  [{ w: "yani", start: 12.4, end: 12.66 }, { w: "pulpa", start: 12.66, end: 13.2, hl: true }, { w: "ciddi", start: 13.2, end: 13.33 }, { w: "şekilde", start: 13.82, end: 14.04 }],
  [{ w: "iltihaplanmış", start: 14.04, end: 14.8, hl: true }, { w: "olabilir.", start: 14.8, end: 15.2 }],
  [{ w: "Buna", start: 15.26, end: 15.62 }, { w: "rağmen", start: 15.62, end: 16.02 }, { w: "röntgende", start: 16.02, end: 16.52, hl: true }, { w: "henüz", start: 16.52, end: 16.86 }],
  [{ w: "belirgin", start: 16.86, end: 17.24 }, { w: "bir", start: 17.24, end: 17.36 }, { w: "değişiklik", start: 17.36, end: 17.74 }, { w: "görülmeyebilir.", start: 17.74, end: 18.45, hl: true }],
  [{ w: "Benzer", start: 18.81, end: 19.26 }, { w: "şekilde,", start: 19.26, end: 19.52 }, { w: "dişteki", start: 19.52, end: 20.16 }, { w: "ince", start: 20.16, end: 20.56 }, { w: "bir", start: 20.56, end: 20.68 }, { w: "çatlak", start: 20.68, end: 21.1, hl: true }],
  [{ w: "da", start: 21.1, end: 21.24 }, { w: "şiddetli", start: 21.24, end: 22.02 }, { w: "ağrıya", start: 22.02, end: 22.32, hl: true }, { w: "neden", start: 22.32, end: 22.48 }, { w: "olabilir.", start: 22.48, end: 23.19 }],
  [{ w: "İşte", start: 23.46, end: 23.6 }, { w: "bu", start: 23.6, end: 23.74 }, { w: "noktada", start: 23.74, end: 24.12 }],
  [{ w: "klinik", start: 24.12, end: 24.76, hl: true }, { w: "muayene", start: 24.76, end: 25.06, hl: true }, { w: "devreye", start: 25.06, end: 25.46 }, { w: "girer.", start: 25.46, end: 25.9 }],
  [{ w: "Ağrının", start: 26.79, end: 27.04 }, { w: "süresi,", start: 27.04, end: 27.6, hl: true }],
  [{ w: "sıcak", start: 27.6, end: 28.06, hl: true }, { w: "ve", start: 28.06, end: 28.2 }, { w: "soğuğa", start: 28.2, end: 28.6, hl: true }, { w: "verilen", start: 28.6, end: 28.96 }, { w: "tepki,", start: 28.96, end: 29.42 }],
  [{ w: "perküsyon", start: 29.42, end: 30.06, hl: true }, { w: "ve", start: 30.06, end: 30.12 }, { w: "ısırma", start: 30.12, end: 30.46, hl: true }, { w: "testleri", start: 30.46, end: 30.88 }],
  [{ w: "bize", start: 30.88, end: 31.3 }, { w: "önemli", start: 31.3, end: 31.74 }, { w: "ipuçları", start: 31.74, end: 32.26, hl: true }, { w: "verir.", start: 32.26, end: 32.64 }],
  [{ w: "Çünkü", start: 33.11, end: 33.36 }, { w: "röntgen", start: 33.36, end: 33.64, hl: true }, { w: "bize", start: 33.64, end: 33.9 }],
  [{ w: "dişin", start: 34.16, end: 34.54 }, { w: "görüntüsünü", start: 34.54, end: 35.12, hl: true }, { w: "sunar,", start: 35.12, end: 35.76 }],
  [{ w: "ancak", start: 36.0, end: 36.22 }, { w: "tek", start: 36.22, end: 36.42 }, { w: "başına", start: 36.42, end: 36.84, hl: true }],
  [{ w: "tüm", start: 36.84, end: 37.34 }, { w: "hikâyeyi", start: 37.34, end: 37.92, hl: true }, { w: "anlatmaz.", start: 37.92, end: 38.82 }],
  [{ w: "Unutmayın,", start: 39.7, end: 40.37 }],
  [{ w: "diş", start: 40.53, end: 40.7 }, { w: "hekimliğinde", start: 40.7, end: 41.12 }, { w: "başarılı", start: 41.12, end: 41.62, hl: true }, { w: "bir", start: 41.62, end: 41.8 }, { w: "tedavinin", start: 41.8, end: 42.24 }],
  [{ w: "ilk", start: 42.24, end: 42.68 }, { w: "adımı", start: 42.68, end: 43.06 }, { w: "doğru", start: 43.06, end: 43.56, hl: true }, { w: "tanıdır.", start: 43.56, end: 44.23, hl: true }],
];

/** Story beats (narration seconds). */
export const B = {
  hurts: 1.76,
  xray: 2.62,
  notSeen: 3.96,
  how: 4.96,
  because: 7.25,
  onXray: 8.3,
  notMust: 9.54,
  example: 10.59,
  living: 11.8,
  pulp: 12.66,
  inflamed: 14.04,
  despite: 15.26,
  xray2: 16.02,
  notVisible: 17.74,
  similarly: 18.81,
  crack: 20.68,
  severe: 21.24,
  pain: 22.02,
  here: 23.46,
  clinical: 24.12,
  duration: 26.79,
  hot: 27.6,
  cold: 28.2,
  percussion: 29.42,
  bite: 30.12,
  clues: 31.74,
  because2: 33.11,
  image: 34.54,
  but: 36.0,
  alone: 36.22,
  story: 36.84,
  remember: 39.7,
  dentistry: 40.53,
  successful: 41.12,
  treatment: 41.8,
  firstStep: 42.24,
  correct: 43.06,
} as const;
