"""Makes sentences.jsonl: the 120 sentences of ARBO-TTS-Bench-ID and 100 from the FLEURS test set, drawn with a fixed seed.

    python sentences.py id_tts_bench_v1.jsonl fleurs/test.tsv

From FLEURS only sentences with 6 to 24 words, no digits and at least two readers are drawn. The first two readers are the human reference.
"""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

readings = defaultdict(list)
for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
    row = line.split("\t")
    readings[row[0]].append(row)
usable = sorted(k for k, r in readings.items() if len(r) >= 2 and r[0][2].isascii() and not re.search(r"\d", r[0][2]) and 6 <= len(r[0][3].split()) <= 24)
rows = []
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    b = json.loads(line)
    rows.append({"id": b["id"], "set": "arbo", "text": b["text"], "hint": b.get("itn_hint")})
for k in sorted(random.Random(2026).sample(usable, 100)):
    rows.append({"id": f"fl_{k}", "set": "fleurs", "text": readings[k][0][2], "human": [r[1] for r in readings[k][:2]]})
Path("sentences.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
