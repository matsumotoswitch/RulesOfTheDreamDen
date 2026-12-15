#!/usr/bin/env python3
"""Supplementary mjmj mirror: files captured under /data/docs/ that fill
gaps in the /data/obsolete/CompRules/ mirror (incl. the 2018-01-19 and
2023-11-17 editions). Same gentle policy as collect_mjmj_wayback.py:
sequential, 2.5s pause, stop on 429.
Input: data-private/cr-ja-mjmj/worklist-docs.json
Output: files in the same folder + manifest-docs.json
"""
import hashlib
import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data-private" / "cr-ja-mjmj"


def main() -> int:
    work = json.loads((OUT / "worklist-docs.json").read_text(encoding="utf-8"))
    items = sorted(work.items())
    manifest, failures = [], []
    for i, (name, (ts, orig)) in enumerate(items, 1):
        dest = OUT / name
        if dest.exists() and dest.stat().st_size > 0:
            continue
        url = f"https://web.archive.org/web/{ts}id_/{orig}"
        ok = False
        for attempt in range(3):
            p = subprocess.run(
                ["curl", "-sSL", "-m", "180", "-A", "mtg-cr-history-collector/0.1",
                 "-o", str(dest), "-w", "%{http_code}", url],
                capture_output=True, text=True)
            code = p.stdout.strip()
            if code == "200" and dest.exists() and dest.stat().st_size > 0:
                ok = True
                break
            if code == "429":
                print("RATE LIMITED (429) -- stopping", flush=True)
                (OUT / "manifest-docs.json").write_text(json.dumps(
                    {"files": manifest, "failures": failures, "stopped": "rate_limited"},
                    ensure_ascii=False, indent=1), encoding="utf-8")
                return 2
            if dest.exists():
                dest.unlink()
            time.sleep(20 * (attempt + 1))
        if not ok:
            failures.append({"file": name, "capture": ts, "original": orig})
            print(f"[{i}/{len(items)}] FAIL {name}", flush=True)
        else:
            data = dest.read_bytes()
            manifest.append({"file": name, "bytes": len(data),
                             "sha256": hashlib.sha256(data).hexdigest(),
                             "capture": ts, "original": orig})
            print(f"[{i}/{len(items)}] ok {name} {len(data)}", flush=True)
        time.sleep(2.5)
    (OUT / "manifest-docs.json").write_text(json.dumps(
        {"files": manifest, "failures": failures}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"done: {len(manifest)} ok, {len(failures)} failed")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
