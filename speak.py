"""One engine speaks the sentences in a process of its own, and its time and memory are noted.

    ./sandbox.sh env/tutur/bin/python speak.py tutur --out audio
    ./sandbox.sh env/tutur/bin/python speak.py tutur --threads 1 --every 4     (speed only, on fixed cores)
"""
import argparse
import json
import os
import resource
import sys
import time
import types
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENGINES = ROOT / "engines"
VOICES = ("PR1", "LK1", "AP1", "AL1")


def stub_torch():
    """arbotts imports torch for its voice cloning tier, which is not measured here."""
    class Stub(types.ModuleType):
        __path__ = []

        def __getattr__(self, name):
            if name.startswith("__"):
                raise AttributeError(name)
            return type(name, (), {})
    for name in ("torch", "torch.nn", "torch.nn.functional", "torch.nn.utils", "torch.nn.utils.parametrizations",
                 "torch.utils", "torch.utils.data", "torchaudio"):
        sys.modules[name] = Stub(name)


def load(engine, threads):
    """(sample rate, function from the sentence and its number to audio)"""
    import numpy as np
    if engine in ("tiny-voca-id", "tiny-voca-id-light"):
        from tiny_voca_id import Suara
        s = Suara(ENGINES / "tiny-voca-id" / ("light" if engine.endswith("light") else "standard"), utas=threads)
        return s.laju, lambda text, i: s.ucap(text, VOICES[i % 4])
    if engine == "tutur":
        sys.path.insert(0, str(ENGINES / "tutur"))
        from tutur_engine import IndoNanoSynthesizer
        s = IndoNanoSynthesizer(ENGINES / "tutur/tutur_fp16.npz", ENGINES / "tutur/config.json")
        return s.sample_rate, lambda text, i: s.synthesize(text).audio
    if engine == "piper":
        import onnxruntime
        options = onnxruntime.SessionOptions

        def limited():      # piper has no setting for the number of threads
            o = options()
            o.intra_op_num_threads = threads
            return o
        onnxruntime.SessionOptions = limited
        from piper import PiperVoice
        s = PiperVoice.load(ENGINES / "piper/id_ID-news_tts-medium.onnx")
        return s.config.sample_rate, lambda text, i: np.concatenate([c.audio_float_array for c in s.synthesize(text)])
    stub_torch()
    sys.path.insert(0, str(ENGINES / "arbotts/code"))
    if engine == "arbotts-nano":
        from arbotts.paradee_engine import ParadeeONNXSynthesizer
        s = ParadeeONNXSynthesizer(num_threads=threads)
        return s.sample_rate, lambda text, i: s.synthesize(text, lang="id")[0]
    from arbotts import ArboTTS
    model = ENGINES / "arbotts/arbotts_v3_nina_fp32.onnx"
    s = ArboTTS(model_path=model, config_path=model.with_suffix(".onnx.json"), tier="nina", num_threads=threads)
    return s.sampling_rate, lambda text, i: s.synthesize(text)[0]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("engine", choices=("tiny-voca-id", "tiny-voca-id-light", "tutur", "piper", "arbotts-nano", "arbotts-nina"))
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--every", type=int, default=1, help="take every n-th sentence")
    p.add_argument("--out", type=Path, help="folder for the WAV files; without it only speed and memory are measured")
    a = p.parse_args()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = str(a.threads)
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    if not a.out:
        os.sched_setaffinity(0, set(range(0, 2 * a.threads, 2)))        # one thread for each physical core
    import numpy as np
    sentences = [json.loads(x) for x in (ROOT / "sentences.jsonl").read_text(encoding="utf-8").splitlines()][::a.every]
    rate, speak = load(a.engine, a.threads)
    speak("Halo Indonesia.", 0)
    seconds = audio = 0
    for i, s in enumerate(sentences):
        start = time.perf_counter()
        y = np.asarray(speak(s["text"], i), dtype=np.float32).reshape(-1)
        seconds += time.perf_counter() - start
        audio += len(y) / rate
        if a.out:
            path = a.out / a.engine / f"{s['id']}.wav"
            path.parent.mkdir(parents=True, exist_ok=True)
            with wave.open(str(path), "wb") as w:
                w.setparams((1, 2, rate, 0, "NONE", ""))
                w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    print(json.dumps({"system": a.engine, "threads": a.threads, "times_real_time": round(audio / seconds, 1),
                      "peak_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), "sentences": len(sentences)}))


if __name__ == "__main__":
    main()
