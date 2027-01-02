#!/usr/bin/env python3
"""dispatch_mode.py - does the panel say how it runs when one agent runs it?

The panel's Phase 2 told the operator to launch seven reviewers in the same
message so they run in parallel. A single agent cannot start seven, and every run
recorded in this repository was one operator working through the seats in
sequence while the text described a parallel dispatch. The run that results is
weaker than the one described, and nothing in the skill said so.

The check is on the skill text, because the defect was in the text:

- a parallel dispatch claim has to be qualified, not assumed, and
- the text has to carry the single-operator procedure: one seat at a time in a
  fixed order, each written from the pack alone, no cross-reading until the
  decision, the mode recorded in the intake file, and what replaces the
  independence that a sequential run cannot have.

Usage
  dispatch_mode.py PATH [PATH ...] [--json]

PATH may be a SKILL.md or a directory holding one.

Exit 1 when the text claims parallel dispatch and offers no single-operator mode,
or when the mode is stated without its procedure, its record or its replacement;
0 when the text says both.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

PARALLEL = re.compile(r"in parallel|in the same message so they run", re.I)
MODE = re.compile(r"single-operator mode", re.I)
SEQUENCE = re.compile(r"fixed order|in sequence|one after another|one at a time", re.I)
ISOLATION = re.compile(r"pack alone|do not reread|no cross-reading|without reading", re.I)
RECORD = re.compile(r"dispatch:\s*single-operator|intake file", re.I)
REPLACEMENT = re.compile(r"verification pass|verifies? every|re-opens?|what replaces", re.I)


def skill_text(path: str) -> tuple[str, str]:
    """The file to read, and the name to print it under."""
    if os.path.isdir(path):
        return os.path.join(path, "SKILL.md"), os.path.join(path, "SKILL.md")
    return path, path


def check(path: str) -> list[dict]:
    file, shown = skill_text(path)
    text = open(file, encoding="utf-8", errors="replace").read()
    findings = []
    if not MODE.search(text):
        if PARALLEL.search(text):
            findings.append({
                "where": shown,
                "why": ("the text dispatches reviewers in parallel and offers no single-operator mode, "
                        "so an operator running the seats one after another is following a procedure "
                        "the skill does not describe"),
            })
        else:
            findings.append({
                "where": shown,
                "why": ("the text never says how the seats are dispatched, in parallel or by one operator"),
            })
        return findings
    for label, pattern, why in (
        ("the order", SEQUENCE,
         "the mode does not say the seats run one at a time in a fixed order"),
        ("the isolation", ISOLATION,
         "the mode does not say each seat is written from the pack alone without the earlier reports"),
        ("the record", RECORD,
         "the mode does not say the run records that it was single-operator, so a sequential run "
         "reads the same as a parallel one in the record"),
        ("the replacement", REPLACEMENT,
         "the mode does not say what replaces the independence a sequential run cannot have"),
    ):
        if not pattern.search(text):
            findings.append({"where": shown, "why": why})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    report = {p: check(p) for p in args.paths}
    total = sum(len(v) for v in report.values())
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for path, findings in report.items():
            for f in findings:
                print(f"FINDING {f['where']}: {f['why']}")
            if not findings:
                print(f"ok      {path}: single-operator mode stated with its procedure, its record "
                      f"and what replaces independence")
        print(f"{total} finding(s) in {len(report)} file(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
