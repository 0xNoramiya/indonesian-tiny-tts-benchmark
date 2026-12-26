"""Unpacks ArboTTS's MCU bundle and writes the phoneme ids of every sentence."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "engines/arbotts/code")]
from speak import stub_torch  # noqa: E402

stub_torch()
from arbotts.frontend import phonemizer  # noqa: E402

MODELS = ROOT / "engines/arbotts/code/arbotts/models"
OUT = ROOT / "audio/mcu"

bundle = (MODELS / "mcu_bilingual_arbo_kokoro_745k_q8.bin").read_bytes()
head = struct.unpack_from("<12I", bundle)
(OUT / "bundle").mkdir(parents=True, exist_ok=True)
for i, name in enumerate(("front_meta", "front_weights", "voice_meta", "voice_weights")):
    offset, size = head[4 + 2 * i:6 + 2 * i]
    (OUT / "bundle" / f"{name}.bin").write_bytes(bundle[offset:offset + size])

table = phonemizer.load_phoneme_table(MODELS / "phoneme_map.json")
(OUT / "ids").mkdir(exist_ok=True)
for s in map(json.loads, (ROOT / "sentences.jsonl").read_text(encoding="utf-8").splitlines()):
    # the published model has 141 symbols and refuses the id of a double quote, 150
    ids = phonemizer.text_to_phoneme_ids(s["text"].replace('"', ""), table, lang="id")
    np.array(ids, dtype=np.int32).tofile(OUT / "ids" / f"{s['id']}.bin")
