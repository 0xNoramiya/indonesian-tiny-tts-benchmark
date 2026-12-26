"""Prints the results as Markdown. Brackets hold the 95% bootstrap interval over sentences.

    python table.py engines/bench/arbo_tts_bench/text_metrics.py

Words and characters are scored by ARBO-TTS-Bench-ID's own code, which accepts "12" for "dua belas" and the listed spellings of acronyms.
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SYSTEMS = ("tiny-voca-id", "tiny-voca-id-light", "tutur", "piper", "arbotts-nano", "arbotts-nina", "arbotts-mcu", "human-1", "human-2")
VOICES = ("PR1", "LK1", "AP1", "AL1")       # tiny-voca-id takes its four voices in turn

spec = importlib.util.spec_from_file_location("text_metrics", sys.argv[1])
metrics = sys.modules["text_metrics"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metrics)
random = np.random.default_rng(2026)


def rows(name):
    return [json.loads(x) for x in (ROOT / name).read_text(encoding="utf-8").splitlines()]


def scores(name):
    out = defaultdict(dict)
    for r in rows(f"results/{name}.jsonl"):
        out[r["system"]][r["id"]] = r["value"]
    return out


def interval(values, digits=1):
    if not len(values):
        return ""
    v = np.asarray(values, float)
    low, high = np.percentile(v[random.integers(0, len(v), (2000, len(v)))].mean(1), [2.5, 97.5])
    return f"{v.mean():.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]"


def difference(a, b):
    a, b = a.split(), b.split()
    return metrics._levenshtein(b, a) / len(b)


def table(head, body):
    print("\n| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for line in body:
        print("| " + " | ".join(line) + " |")


def main():
    sentences = {s["id"]: s for s in rows("sentences.jsonl")}
    voice_of = {k: VOICES[i % 4] for i, k in enumerate(sentences)}
    heard, natural, phonemes, voices = map(scores, ("text", "naturalness", "phonemes", "voice"))

    body, wrong = [], {}
    for s in SYSTEMS:
        text = {k: metrics.score_text(sentences[k]["text"], v, sentences[k].get("hint")) for k, v in heard[s].items()}
        wrong[s] = {k: 100 * t.wer_best for k, t in text.items()}
        cells = [interval([100 * getattr(t, m) for k, t in text.items() if sentences[k]["set"] == part])
                 for part in ("arbo", "fleurs") for m in ("wer_best", "cer_best")]
        humans = [h for h in ("human-1", "human-2") if h != s]
        unlike = [100 * np.mean([difference(v, phonemes[h][k]) for h in humans]) for k, v in phonemes[s].items() if k in phonemes["human-1"]]
        body.append([s, *cells, interval(list(natural[s].values()), 2), interval(unlike)])
    table(["system", "WER % arbo", "CER % arbo", "WER % fleurs", "CER % fleurs", "UTMOS", "phonemes unlike human %"], body)

    body = [[s, *(interval([v - wrong[SYSTEMS[0]][k] for k, v in wrong[s].items() if sentences[k]["set"] == part]) for part in ("arbo", "fleurs"))]
            for s in SYSTEMS[1:7]]
    table(["WER points above tiny-voca-id, same sentences", "arbo", "fleurs"], body)

    body = []
    for s in SYSTEMS[:2]:
        groups = defaultdict(list)
        for k, v in voices[s].items():
            groups[voice_of[k]].append(np.array(v) / np.linalg.norm(v))
        centres = {v: np.mean(g, 0) / np.linalg.norm(np.mean(g, 0)) for v, g in groups.items()}
        apart = [1 - float(centres[a] @ centres[b]) for i, a in enumerate(VOICES) for b in VOICES[i + 1:]]
        body.append([s, *(f"{np.mean([x for k, x in natural[s].items() if voice_of[k] == v]):.2f}" for v in VOICES), f"{np.mean(apart):.2f}", f"{min(apart):.2f}"])
    table(["system", *(f"UTMOS {v}" for v in VOICES), "mean distance between voices", "closest two voices"], body)

    speed = defaultdict(dict)
    for r in rows("results/speed.jsonl"):
        speed[r["system"]][r["threads"]] = r
    table(["system", "times real time, 1 thread", "4 threads", "peak MB"],
          [[s, *(str(r[t]["times_real_time"]) if t in r else "" for t in (1, 4)), str(r[1].get("peak_mb", ""))] for s, r in speed.items()])


if __name__ == "__main__":
    main()
