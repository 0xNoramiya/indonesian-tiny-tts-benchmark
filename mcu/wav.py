"""Turns the raw floats of mcu/main.c into WAV files."""
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "audio"
(OUT / "arbotts-mcu").mkdir(exist_ok=True)
for raw in (OUT / "mcu/ids").glob("*.f32"):
    with wave.open(str(OUT / "arbotts-mcu" / f"{raw.name.split('.')[0]}.wav"), "wb") as w:
        w.setparams((1, 2, 22050, 0, "NONE", ""))
        w.writeframes((np.clip(np.fromfile(raw, dtype=np.float32), -1, 1) * 32767).astype("<i2").tobytes())
    raw.unlink()
