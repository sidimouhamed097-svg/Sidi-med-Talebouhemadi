/** Dt Sidi likeness palette (sampled from the owner's portrait, then balanced for animation). */
export const DTSIDI = {
  SKIN: "#bb7c5f",
  SKIN_HI: "#dca486",
  SKIN_LO: "#87523c",
  HAIR: "#15100e",
  HAIR_HI: "#3f312b",
  LIP_UP: "#a15e5a",
  LIP_LO: "#c27279",
} as const;

export const clamp01 = (v: number) => Math.min(1, Math.max(0, v));

const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
/** Mix two #rrggbb colours. */
export const mix = (a: string, b: string, t: number): string => {
  const A = hex(a);
  const B = hex(b);
  const k = clamp01(t);
  return `#${A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, "0")).join("")}`;
};

/** Deterministic PRNG (mulberry32) so textures never flicker between frames. */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/**
 * Natural blinking: a quick close/open (≈ 0.16 s) at irregular 2.4–4.6 s intervals.
 * Returns 0 (open) … 1 (closed). `seed` decorrelates different shots.
 */
export const blinkAt = (t: number, seed = 1): number => {
  const r = rng(seed);
  let at = 0.6 + r() * 1.5;
  while (at < t + 0.2) {
    const d = t - at;
    if (d >= 0 && d < 0.16) return Math.sin((d / 0.16) * Math.PI) ** 0.7;
    at += 2.4 + r() * 2.2;
  }
  return 0;
};
