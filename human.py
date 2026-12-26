"""Takes the human readings of the test sentences out of the FLEURS archive: audio/human-1 and audio/human-2.

    python human.py fleurs/test.tar.gz
"""
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
wanted = {name: ROOT / "audio" / f"human-{i}" / f"{s['id']}.wav"
          for s in map(json.loads, (ROOT / "sentences.jsonl").read_text(encoding="utf-8").splitlines())
          for i, name in enumerate(s.get("human", ()), 1)}
with tarfile.open(sys.argv[1]) as archive:
    for member in archive:
        target = wanted.pop(Path(member.name).name, None)
        if target and member.isfile():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.extractfile(member).read())
if wanted:
    sys.exit(f"{len(wanted)} recordings are missing from the archive")
