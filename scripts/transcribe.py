"""Transcribe a narration file with word-level timestamps (faster-whisper, free/open-source).

Usage: python scripts/transcribe.py <audio> <out.json>
Language: env TRANSCRIBE_LANG (default "ar"; e.g. "tr" for Turkish episodes).
"""
import json
import os
import subprocess
import sys

import numpy as np

from faster_whisper import WhisperModel

audio, out = sys.argv[1], sys.argv[2]
LANG = os.environ.get("TRANSCRIBE_LANG") or "ar"
# Decode with ffmpeg (read-only, 16 kHz mono float) to avoid PyAV API drift.
pcm = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
    check=True, capture_output=True,
).stdout
samples = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0

model = WhisperModel("large-v3", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    samples,
    language=LANG,
    word_timestamps=True,
    beam_size=5,
    vad_filter=False,
    condition_on_previous_text=False,
)
result = {"language": info.language, "duration": info.duration, "segments": []}
for s in segments:
    result["segments"].append(
        {
            "start": round(s.start, 3),
            "end": round(s.end, 3),
            "text": s.text.strip(),
            "words": [
                {"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)}
                for w in s.words
            ],
        }
    )
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print(json.dumps(result, ensure_ascii=False))

# Optional focused passes on short ranges the full pass may have skipped,
# e.g. EXTRA_CLIPS="37.8-39.9". Printed for manual review only.
import os

for rng in filter(None, os.environ.get("EXTRA_CLIPS", "").split(",")):
    a, b = (float(x) for x in rng.split("-"))
    clip = samples[int(a * 16000) : int(b * 16000)]
    segs, _ = model.transcribe(clip, language=LANG, word_timestamps=True, beam_size=5)
    words = [
        {"w": w.word.strip(), "start": round(a + w.start, 3), "end": round(a + w.end, 3), "p": round(w.probability, 3)}
        for s in segs
        for w in s.words
    ]
    print("CLIP", rng, json.dumps(words, ensure_ascii=False))
