#!/usr/bin/env python3
"""Collect all CR files from Academy Ruins backup index.

- Parses the index page for cr-* filenames (the listing is JS-rendered,
  filenames appear in the page source).
- Downloads each file once into data-private/cr-en/ (skips existing files
  whose size matches a HEAD/GET length check is not done; skip if exists
  and non-empty -- rerun with --force to redo).
- Records filename, bytes, sha256, and the printed effective date
  ("These rules are (effective|current) as of ...") in manifest.json.
Raw CR text is copyrighted by Wizards of the Coast; this mirror is a
private working copy only (design-memo section 8), never to be published.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

BASE = "https://backup.academyruins.com/cr/"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data-private" / "cr-en"
OUT.mkdir(parents=True, exist_ok=True)

DATE_RE = re.compile(
    r"These rules are (?:effective|current) as of ([A-Z][a-z]+ \d{1,2}, \d{4})"
)
NAME_RE = re.compile(r"cr-[0-9][0-9A-Za-z.\-]*\.(?:txt|pdf)")


def fetch(url: str, dest: Path | None = None) -> bytes:
    # -L is required: file URLs 301-redirect (HEAD even returns 404).
    # --fail makes HTTP errors raise instead of saving an empty body.
    cmd = ["curl", "-sSL", "--fail", "-m", "120", "-A", "mtg-cr-history-collector/0.1", url]
    if dest is not None:
        cmd += ["-o", str(dest)]
        subprocess.run(cmd, check=True)
        return b""
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def effective_date(path: Path) -> str | None:
    if path.suffix.lower() == ".pdf":
        try:
            out = subprocess.run(
                ["pdftotext", "-f", "1", "-l", "2", str(path), "-"],
                capture_output=True, timeout=60,
            ).stdout.decode("utf-8", "replace")
        except Exception:
            return None
    else:
        out = path.read_bytes()[:8192].decode("utf-8", "replace")
    m = DATE_RE.search(out)
    if not m:
        return None
    from datetime import datetime

    return datetime.strptime(m.group(1), "%B %d, %Y").strftime("%Y-%m-%d")


def main() -> int:
    force = "--force" in sys.argv
    index = fetch(BASE).decode("utf-8", "replace")
    names = sorted(set(NAME_RE.findall(index)))
    print(f"index lists {len(names)} files", flush=True)
    manifest = []
    failures = []
    for i, name in enumerate(names, 1):
        dest = OUT / name
        if force or not (dest.exists() and dest.stat().st_size > 0):
            try:
                fetch(BASE + name, dest)
                time.sleep(0.3)
            except subprocess.CalledProcessError as e:
                failures.append({"file": name, "error": f"curl failed rc={e.returncode}"})
                print(f"[{i}/{len(names)}] FAIL {name}", flush=True)
                continue
        data = dest.read_bytes()
        entry = {
            "file": name,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "effective_date": effective_date(dest),
            "source": BASE + name,
        }
        manifest.append(entry)
        print(f"[{i}/{len(names)}] {name} {entry['bytes']} eff={entry['effective_date']}", flush=True)
    (OUT / "manifest.json").write_text(
        json.dumps({"files": manifest, "failures": failures}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"done: {len(manifest)} ok, {len(failures)} failed")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
