#!/usr/bin/env python3
"""Mirror mjmj.info CompRules archive files via the Wayback Machine.

Why Wayback: mjmj.info blocks this VM's egress IP outright
("Your request was blocked."), and fetching from web.archive.org puts
zero load on mjmj's own server -- which the user explicitly asked to
spare. Downloads are strictly sequential with a 2.5s pause; on HTTP 429
the run stops and reports partial progress instead of retrying around
the limit.

Input: data-private/cr-ja-mjmj/worklist.json
  {filename: [capture_timestamp, original_url]}  (latest 200 capture)
Output: the files plus manifest.json in the same folder.
Order: plain texts first, then plain HTML, other, diff files,
annotated (.je/.rb) variants last.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data-private" / "cr-ja-mjmj"
WORKLIST = OUT / "worklist.json"


def tier(name: str) -> int:
    if ".diff." in name:
        return 3
    if ".je." in name or ".rb." in name:
        return 4
    if name.endswith(".txt"):
        return 0
    if name.endswith(".html"):
        return 1
    return 2


def main() -> int:
    work = json.loads(WORKLIST.read_text(encoding="utf-8"))
    items = sorted(work.items(), key=lambda kv: (tier(kv[0]), kv[0]))
    manifest_path = OUT / "manifest.json"
    manifest = []
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))["files"]
    done = {e["file"] for e in manifest}
    failures = []
    print(f"targets: {len(items)}, already done: {len(done)}", flush=True)
    for i, (name, (ts, orig)) in enumerate(items, 1):
        dest = OUT / name
        if name in done and dest.exists() and dest.stat().st_size > 0:
            continue
        url = f"https://web.archive.org/web/{ts}id_/{orig}"
        rc = None
        for attempt in range(3):
            p = subprocess.run(
                ["curl", "-sSL", "-m", "180", "-A", "mtg-cr-history-collector/0.1",
                 "-o", str(dest), "-w", "%{http_code}", url],
                capture_output=True, text=True,
            )
            code = p.stdout.strip()
            if code == "200" and dest.exists() and dest.stat().st_size > 0:
                rc = 200
                break
            if code == "429":
                print("RATE LIMITED (429) -- stopping run", flush=True)
                manifest_path.write_text(json.dumps(
                    {"files": manifest, "failures": failures, "stopped": "rate_limited"},
                    ensure_ascii=False, indent=1), encoding="utf-8")
                return 2
            print(f"[{i}/{len(items)}] {name}: HTTP {code}, retry {attempt+1}", flush=True)
            if dest.exists():
                dest.unlink()
            time.sleep(20 * (attempt + 1))
        if rc != 200:
            failures.append({"file": name, "capture": ts, "original": orig})
            print(f"[{i}/{len(items)}] FAIL {name}", flush=True)
        else:
            data = dest.read_bytes()
            manifest.append({
                "file": name, "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "capture": ts, "original": orig,
            })
            done.add(name)
            print(f"[{i}/{len(items)}] ok {name} {len(data)}", flush=True)
            if i % 25 == 0:
                manifest_path.write_text(json.dumps(
                    {"files": manifest, "failures": failures},
                    ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(2.5)
    manifest_path.write_text(json.dumps(
        {"files": manifest, "failures": failures}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"done: {len(manifest)} ok, {len(failures)} failed")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
