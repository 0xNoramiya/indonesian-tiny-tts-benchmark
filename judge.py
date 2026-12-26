"""Scores every clip in audio/<system>/ and adds one line for each to results/. Clips that already have a score are skipped.

    python judge.py text naturalness phonemes voice

text: Whisper large-v3. naturalness: UTMOS. phonemes: wav2vec2 trained on espeak phonemes. voice: ECAPA speaker embeddings.
Needs a GPU to be quick: about 30 minutes for 2,320 clips on an RTX A4000.
Packages: torch==2.8.0 torchaudio==2.8.0 transformers==4.57.1 speechbrain soundfile scipy
"""
import json
import sys
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent
SYSTEMS = ("tiny-voca-id", "tiny-voca-id-light", "tutur", "piper", "arbotts-nano", "arbotts-nina", "arbotts-mcu", "human-1", "human-2")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
RATE = 16000


def read(path):
    x, rate = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    g = gcd(rate, RATE)
    return x if rate == RATE else resample_poly(x, RATE // g, rate // g).astype(np.float32)


def text():
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    name, revision = "openai/whisper-large-v3", "06f233fe06e710322aca913c1bc4249a0d71fce1"
    processor = WhisperProcessor.from_pretrained(name, revision=revision)
    model = WhisperForConditionalGeneration.from_pretrained(name, revision=revision, dtype=torch.float16 if DEVICE == "cuda" else torch.float32).to(DEVICE).eval()

    def score(clips):
        x = processor(clips, sampling_rate=RATE, return_tensors="pt", return_attention_mask=True)
        ids = model.generate(x.input_features.to(DEVICE, model.dtype), attention_mask=x.attention_mask.to(DEVICE), language="id",
                             task="transcribe", do_sample=False, num_beams=1, max_new_tokens=220)
        return [t.strip() for t in processor.batch_decode(ids, skip_special_tokens=True)]
    return score


def naturalness():
    model = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True).to(DEVICE).eval()
    return lambda clips: [round(float(model(torch.from_numpy(x)[None].to(DEVICE), RATE)[0]), 4) for x in clips]


def phonemes():
    from huggingface_hub import hf_hub_download
    from transformers import AutoFeatureExtractor, Wav2Vec2ForCTC
    name = "facebook/wav2vec2-lv-60-espeak-cv-ft"
    extractor, model = AutoFeatureExtractor.from_pretrained(name), Wav2Vec2ForCTC.from_pretrained(name).to(DEVICE).eval()
    symbols = {i: s for s, i in json.loads(Path(hf_hub_download(name, "vocab.json")).read_text(encoding="utf-8")).items()}

    def one(x):
        ids = model(extractor(x, sampling_rate=RATE, return_tensors="pt").input_values.to(DEVICE)).logits[0].argmax(-1).tolist()
        return " ".join(symbols[b] for a, b in zip([None, *ids], ids) if a != b and not symbols[b].startswith("<"))
    return lambda clips: [one(x) for x in clips]


def voice():
    from speechbrain.inference.speaker import EncoderClassifier
    model = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", run_opts={"device": f"{DEVICE}:0" if DEVICE == "cuda" else DEVICE})
    return lambda clips: [[round(float(v), 1) for v in model.encode_batch(torch.from_numpy(x)[None].to(DEVICE))[0, 0]] for x in clips]


@torch.inference_mode()
def main():
    clips = [p for s in SYSTEMS for p in sorted((ROOT / "audio" / s).glob("*.wav"))]
    for judge in sys.argv[1:]:
        path = ROOT / "results" / f"{judge}.jsonl"
        done = {(r["system"], r["id"]) for r in map(json.loads, path.open(encoding="utf-8"))} if path.exists() else set()
        left = [p for p in clips if (p.parent.name, p.stem) not in done]
        print(judge, len(left), "clips", flush=True)
        if not left:
            continue
        score = {"text": text, "naturalness": naturalness, "phonemes": phonemes, "voice": voice}[judge]()
        with path.open("a", encoding="utf-8") as out:
            for i in range(0, len(left), 16):
                batch = left[i:i + 16]
                for p, value in zip(batch, score([read(p) for p in batch])):
                    out.write(json.dumps({"system": p.parent.name, "id": p.stem, "value": value}, ensure_ascii=False) + "\n")
                out.flush()


if __name__ == "__main__":
    main()
