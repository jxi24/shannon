# SPDX-License-Identifier: GPL-3.0-or-later
"""Append-only record of everything done to a study: every render and every run.

A referee reading history.jsonl sees what was tried, not only what was reported: each
spec that was rendered (by hash, with its variants), and each workflow run with the hash
of the results it produced, including failed runs. Nothing personal is recorded unless
given explicitly (approved_by).
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os

FILE = "history.jsonl"


def _sha(path: str):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def append(study_dir: str, event: dict) -> dict:
    record = {"time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              **event}
    with open(os.path.join(study_dir, FILE), "a") as fh:
        fh.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def read(study_dir: str) -> list:
    path = os.path.join(study_dir, FILE)
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def run_event(study_dir: str, status: str) -> dict:
    """What a finished workflow run produced, by hash."""
    res = os.path.join(study_dir, "results")
    lock = os.path.join(study_dir, "study.lock.json")
    spec_sha = None
    if os.path.exists(lock):
        with open(lock) as fh:
            spec_sha = json.load(fh).get("spec_sha256")
    return {"event": "run", "status": status, "spec_sha256": spec_sha,
            "summary_sha256": _sha(os.path.join(res, "summary.json")),
            "report_sha256": _sha(os.path.join(res, "report.md"))}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--study", default=".")
    p.add_argument("--run", choices=["success", "error"], required=True)
    a = p.parse_args(argv)
    append(a.study, run_event(a.study, a.run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
