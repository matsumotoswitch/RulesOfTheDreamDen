#!/usr/bin/env python3
"""Guard: keep copyrighted rule-book originals out of the public repo.

The Comprehensive Rules text belongs to Wizards of the Coast and the
Japanese translations to their translators. This repository publishes
only summaries, commentary, metadata and collection scripts. This
checker is the second wall behind .gitignore; CI runs the same check.

Usage:
  check_no_originals.py            # check all git-tracked files
  check_no_originals.py --staged   # check staged files (pre-commit)
  check_no_originals.py FILE...    # check the given files

Checks:
  1. No path under data-private/ may be tracked.
  2. No original-file name patterns (cr-YYYY-MM-DD..., JPN_CR_...,
     CompRules_j..., MagicCompRules..., rulebook-...).
  3. No large text-like file (>100 KB of .txt/.html/.doc/.zip),
     except paths in ALLOW_LARGE below.
  4. Content fingerprints of the originals in files over 20 KB
     (small docs may quote a line or two for explanation).
Exit code 1 with a report if anything trips.
"""
import re
import subprocess
import sys
from pathlib import Path

ALLOW_LARGE = set()  # repo-relative paths allowed to exceed the size cap

NAME_PATTERNS = [
    re.compile(r"^cr-(19|20)\d\d-\d\d-\d\d.*\.(txt|pdf)$"),
    re.compile(r"^comprehensive-(19|20)\d\d-\d\d-\d\d\.(txt|pdf|doc)$"),
    re.compile(r"^rulebook-.*\.(txt|html)$"),
    re.compile(r"^JPN_(CR|IPG|MTR|JAR)_"),
    re.compile(r"^CompRules_j[._]"),
    re.compile(r"^MagicCompRules"),
    re.compile(r"^rules\d+j\.(txt|html)$"),
    re.compile(r"^comprulebook-"),
    re.compile(r"^CR_(DOC|ISilo)"),
]

FINGERPRINTS = [
    "These rules are effective as of",
    "These rules are current as of",
    "This booklet is designed for people who've moved beyond the basics",
    "This document is designed for people who've moved beyond the basics",
]

TEXT_SUFFIXES = {".txt", ".html", ".htm", ".doc", ".zip", ".pdf"}
SIZE_CAP = 100_000
FINGERPRINT_MIN_SIZE = 20_000


def tracked_files(staged: bool) -> list[str]:
    cmd = ["git", "diff", "--cached", "--name-only"] if staged else ["git", "ls-files"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    return [l for l in out.stdout.splitlines() if l.strip()]


def check(paths: list[str]) -> list[str]:
    problems = []
    for rel in paths:
        p = Path(rel)
        if rel.startswith("data-private/") or "/data-private/" in rel:
            problems.append(f"{rel}: under data-private/ (originals must stay local)")
            continue
        if any(pat.match(p.name) for pat in NAME_PATTERNS):
            problems.append(f"{rel}: original-file name pattern")
            continue
        if not p.is_file():
            continue
        size = p.stat().st_size
        if p.suffix.lower() in TEXT_SUFFIXES and size > SIZE_CAP and rel not in ALLOW_LARGE:
            problems.append(f"{rel}: {size} bytes of text-like file exceeds {SIZE_CAP} cap")
            continue
        if size > FINGERPRINT_MIN_SIZE and p.suffix.lower() in TEXT_SUFFIXES:
            try:
                head = p.read_bytes()[:65536].decode("utf-8", "replace")
            except OSError:
                continue
            for fp in FINGERPRINTS:
                if fp in head:
                    problems.append(f"{rel}: contains original-text fingerprint {fp!r}")
                    break
    return problems


def main() -> int:
    args = sys.argv[1:]
    if args == ["--staged"]:
        paths = tracked_files(staged=True)
    elif args:
        paths = args
    else:
        paths = tracked_files(staged=False)
    problems = check(paths)
    if problems:
        print("check_no_originals: BLOCKED")
        for prob in problems:
            print(f"  - {prob}")
        print("Originals belong in data-private/ (gitignored), never in the repo.")
        return 1
    print(f"check_no_originals: OK ({len(paths)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
