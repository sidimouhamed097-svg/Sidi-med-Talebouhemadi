// Ep07 narration: public/episodes/ep07/voice_ep07.m4a (36.07 s, mono 48 kHz AAC, Levantine Arabic).
// From transcript.raw.json (faster-whisper large-v3) plus focused clip passes, reviewed by hand.
// Fixes: تحزب→تحسّ, «وبدأ»→«وبدء», مدليل→«مو دليل» (clip pass), «والأشياء»→«والأشعة» (context: periodic
// exam and radiographs when needed), «يساعدون»→«يساعدونا», «مجرد علاجة»→«بمجرد علاجها».
// Line starts after a pause are snapped to silencedetect (-38 dB, 0.45 s). The longest pause is 0.64 s,
// so nothing is cut: the voice plays whole and unchanged.
import type { Word } from "../../studio";

export const VOICE = "episodes/ep07/voice_ep07.m4a";
export const VOICE_SECONDS = 36.07;
/** «علاجها»: the branded outro enters on the last word. */
export const OUTRO_START = 35.1;

const w = (s: string, start: number, end: number, hl = false): Word => ({ w: s, start, end, ...(hl ? { hl: true } : {}) });

export const LINES: Word[][] = [
  [w("حشوتك", 0.57, 1.12), w("ممكن", 1.12, 1.48), w("تبيّن", 1.48, 1.82), w("سليمة", 1.82, 2.2, true)],
  [w("تماماً", 2.2, 2.76), w("من", 2.76, 2.86), w("برّه", 2.86, 3.18)],
  [w("بينما", 3.18, 3.94), w("تحتها", 3.94, 4.44, true), w("التسوّس", 4.44, 4.96, true), w("يتطوّر", 4.96, 5.4)],
  [w("من", 5.4, 5.52), w("دون", 5.52, 5.7), w("ما", 5.7, 5.8), w("تحسّ", 5.8, 6.19, true)],
  [w("بس", 6.71, 6.8), w("كيف", 6.8, 6.94, true), w("ممكن", 6.94, 7.14), w("هذا", 7.14, 7.32), w("الشي؟", 7.32, 7.66)],
  [w("مع", 8.3, 8.54), w("مرور", 8.54, 8.88), w("الوقت", 8.88, 9.28, true)],
  [w("ممكن", 9.28, 9.96), w("تتكوّن", 9.96, 10.32), w("فراغات", 10.32, 10.78, true), w("دقيقة", 10.78, 11.2, true)],
  [w("عند", 11.2, 11.32), w("حواف", 11.32, 11.66, true), w("الحشوة", 11.66, 12.1)],
  [w("تسمح", 12.1, 12.64), w("للبكتيريا", 12.64, 13.18, true), w("بالتراكم", 13.18, 13.66)],
  [w("وبدء", 13.66, 14.1), w("تسوّس", 14.1, 14.46, true), w("جديد", 14.46, 14.92, true)],
  [w("والمفاجأة", 14.92, 15.98, true), w("أنّ", 15.98, 16.1), w("التسوّس", 16.1, 16.54)],
  [w("ممكن", 16.54, 16.86), w("يمتدّ", 16.86, 17.18, true), w("داخل", 17.18, 17.56), w("السن", 17.56, 17.8)],
  [w("من", 17.8, 17.9), w("دون", 17.9, 18.14), w("ما", 18.14, 18.2), w("يسبّب", 18.2, 18.54), w("أي", 18.54, 18.72), w("ألم", 18.72, 18.98, true), w("بالبداية", 18.98, 19.54)],
  [w("لهيك", 19.54, 20.46), w("عدم", 20.46, 20.68, true), w("وجود", 20.68, 20.94), w("الألم", 20.94, 21.32, true)],
  [w("مو", 21.32, 21.78, true), w("دليل", 21.78, 22.06, true), w("كافي", 22.06, 22.42), w("على", 22.42, 22.74), w("سلامة", 22.74, 23.18), w("السن", 23.18, 23.52)],
  [w("ووجود", 23.52, 24.3), w("حشوة", 24.3, 24.6, true), w("ما", 24.6, 24.72), w("يعني", 24.72, 24.98)],
  [w("أنّ", 24.98, 25.06), w("السن", 25.06, 25.38), w("صار", 25.38, 25.6), w("محمي", 25.6, 25.92, true)],
  [w("من", 25.92, 25.98), w("التسوّس", 25.98, 26.44), w("للأبد", 26.44, 26.9, true)],
  [w("الفحص", 27.47, 27.66, true), w("الدوري", 27.66, 28.06, true), w("والأشعة", 28.06, 28.5, true), w("عند", 28.5, 28.68), w("الحاجة", 28.68, 29.12)],
  [w("يساعدونا", 29.12, 29.8), w("نكتشف", 29.8, 30.4, true), w("المشكلة", 30.4, 30.88)],
  [w("قبل", 30.88, 31.14), w("ما", 31.14, 31.26), w("تتفاقم", 31.26, 31.8, true)],
  [w("تذكّر:", 31.8, 32.68, true), w("المحافظة", 32.68, 33.54, true), w("على", 33.54, 33.6), w("أسنانك", 33.6, 34.08)],
  [w("ما", 34.08, 34.3, true), w("تنتهي", 34.3, 34.7, true), w("بمجرد", 34.7, 35.1), w("علاجها", 35.1, 35.42, true)],
];

/** story beats (s), each on its trigger word */
export const B = {
  filling: 0.57, // «حشوتك»: the restored molar, outside view
  intact: 1.82, // «سليمة»: polished highlight sweeps the filling
  under: 3.94, // «تحتها»: the outside view turns into the section
  caries: 4.44, // «التسوّس»: the hidden lesion appears under the filling
  noFeel: 5.4, // «من دون ما تحسّ»: the calm pulp
  how: 6.71, // «بس كيف»
  time: 8.3, // «مع مرور الوقت»: zoom to the gingival margin, time passes
  gaps: 10.32, // «فراغات دقيقة»: the marginal gap opens
  edges: 11.32, // «حواف الحشوة»
  bacteria: 12.64, // «للبكتيريا»
  pile: 13.18, // «بالتراكم»: biofilm in the gap
  newCaries: 14.1, // «تسوّس جديد»: demineralisation starts at the margin
  surprise: 14.92, // «والمفاجأة»
  spread: 16.86, // «يمتدّ داخل السن»: the lesion spreads in dentin
  noPain: 18.2, // «ما يسبّب أي ألم»
  notProof: 19.54, // «لهيك عدم وجود الألم مو دليل»
  filled: 23.52, // «ووجود حشوة»
  forever: 26.44, // «للأبد»
  exam: 27.47, // «الفحص الدوري»
  xray: 28.06, // «والأشعة»
  detect: 29.8, // «نكتشف»
  worse: 31.26, // «قبل ما تتفاقم»
  remember: 31.8, // «تذكّر»
  final: 34.08, // «ما تنتهي»
} as const;
