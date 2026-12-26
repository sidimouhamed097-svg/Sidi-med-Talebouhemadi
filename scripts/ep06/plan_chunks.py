"""Plan the plate matrix for ep06-blender.yml: cost-balanced chunks instead of a fixed frame count.

python scripts/ep06/plan_chunks.py <shots.json> <from> <to> <chunk> [cost_profile.json]

- Held frames (state identical to the previous frame) cost nothing: render.py copies them. A chunk
  boundary never falls inside a hold, so every copy finds its source in the same job.
- With a cost profile (measured render seconds per frame, from an earlier full run) chunks are cut at
  about the cost of `chunk` average frames, so no job is a 75-minute straggler next to 1-minute ones.
  Without one every frame weighs 1, i.e. the old fixed chunking (minus holds).
Prints the matrix JSON (list of "a:b" ranges, as render.py --frames takes them).
"""
import json
import sys

shots = json.load(open(sys.argv[1]))
a, b, chunk = int(sys.argv[2]), min(int(sys.argv[3]), len(shots)), int(sys.argv[4])
prof = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else None
key = [json.dumps({k: v for k, v in s.items() if k != "name"}, sort_keys=True) if s else None for s in shots]
hold = [i > 0 and key[i] is not None and key[i] == key[i - 1] for i in range(len(shots))]
w = [0.0 if hold[i] else float(prof["sec"][i]) if prof and i < len(prof["sec"]) else 1.0 for i in range(len(shots))]
live = [w[i] for i in range(a, b) if not hold[i]]
target = chunk * (sum(live) / max(1, len(live)))
out, start, acc = [], a, 0.0
for i in range(a, b):
    if i > start and not hold[i] and acc + w[i] > target:
        out.append(f"{start}:{i}")
        start, acc = i, 0.0
    acc += w[i]
out.append(f"{start}:{b}")
print(json.dumps(out))
