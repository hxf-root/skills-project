"""Read UTF-8 CSV with audio,title,artist,style columns. One directory per recording."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from create import run

def render_manifest(manifest, destination):
    failures = []
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            audio = (manifest.parent / row["audio"]).resolve()
            identity = hashlib.sha256(str(audio).encode()).hexdigest()[:16]
            folder = destination / identity
            try:
                lyric = audio.with_suffix(".lrc")
                signature = [audio.stat().st_mtime_ns, lyric.stat().st_mtime_ns if lyric.exists() else None,
                             row["title"], row["artist"], row["style"]]
                stamp = folder / "inputs.json"
                if stamp.exists() and json.loads(stamp.read_text()) == signature and (folder / "final.mp4").is_file() and (folder / "quality.json").is_file():
                    continue
                run(audio, folder, row["title"], row["artist"], row["style"])
                stamp.write_text(json.dumps(signature))
            except Exception as error:
                failures.append((str(audio), str(error)))
    return failures

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    errors = render_manifest(args.manifest, args.destination)
    if errors:
        raise SystemExit(json.dumps(errors, ensure_ascii=False, indent=2))
