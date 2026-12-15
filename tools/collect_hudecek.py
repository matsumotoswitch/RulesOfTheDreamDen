#!/usr/bin/env python3
"""Collect the Hudecek-hosted files that Academy Ruins does not have.

Scope (decided 2026-12-01 by comparing his CR date list against the
Academy manifest): pre-CR rulebooks (1993 Alpha HTML / 1993 Unlimited /
1994 Revised / 1994 rulings / 1996 CR changelog), the CR editions whose
dates are absent from the Academy set (2006-01-04, 2009-09-04,
2012-06-01, 2013-04-29, 2013-07-11), and the 1999-11-01 DOC as an
alternate format of an edition Academy holds only as TXT.
Sequential downloads with a 2s pause; his server is a personal site.
"""
import hashlib
import json
import subprocess
import time
from pathlib import Path

BASE = "https://hudecekpetr.cz/other/rulebooks/"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data-private" / "cr-en-hudecek"
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "rulebook-unlimited-1993-12-01.txt",
    "rulebook-revised-1994-04.txt",
    "rulings-1994-04-14.zip",
    "changelog-comprehensive-1996-07-04.txt",
    "comprehensive-1999-11-01.doc",
    "comprehensive-2006-01-04.txt",
    "comprehensive-2009-09-04.txt",
    "comprehensive-2012-06-01.txt",
    "comprehensive-2013-04-29.txt",
    "comprehensive-2013-07-11.txt",
]
EXTRA = [("rulebook-alpha-1993/index.html", "rulebook-alpha-1993-index.html")]


def fetch(url: str, dest: Path) -> bool:
    p = subprocess.run(
        ["curl", "-sSL", "--fail", "-m", "120", "-A", "mtg-cr-history-collector/0.1",
         "-o", str(dest), url],
        capture_output=True, text=True,
    )
    return p.returncode == 0 and dest.exists() and dest.stat().st_size > 0


def main() -> int:
    manifest, failures = [], []
    jobs = [(BASE + n, OUT / n) for n in FILES] + [(BASE + s, OUT / d) for s, d in EXTRA]
    for url, dest in jobs:
        if not (dest.exists() and dest.stat().st_size > 0):
            if not fetch(url, dest):
                failures.append({"file": dest.name, "source": url})
                print(f"FAIL {dest.name}", flush=True)
                time.sleep(2)
                continue
            time.sleep(2)
        data = dest.read_bytes()
        manifest.append({
            "file": dest.name, "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "source": url,
        })
        print(f"ok {dest.name} {len(data)}", flush=True)
    (OUT / "manifest.json").write_text(
        json.dumps({"files": manifest, "failures": failures}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"done: {len(manifest)} ok, {len(failures)} failed")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
