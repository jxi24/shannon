"""Run `shannon verify` on every case and tabulate against truth.json.

    python verify_all.py            # file checks + recompute (no containers)
    python verify_all.py --rerun N  # additionally rerun N cases per level in the pinned images
"""
import json
import os
import subprocess
import sys
from collections import defaultdict

# Where the corpus is built (about 200 MB). Override with HVR_CORPUS.
C = os.environ.get("HVR_CORPUS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "work"))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
truth = json.load(open(os.path.join(C, "truth.json")))
rerun_n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--rerun" else 0
out_path = os.path.join(C, "verify_rerun.json" if rerun_n else "verify_static.json")
results = json.load(open(out_path)) if os.path.exists(out_path) else {}
seen = defaultdict(int)

for cid in sorted(truth):
    level = truth[cid]["level"]
    seen[level] += 1
    if rerun_n and seen[level] > rerun_n:
        continue
    if cid in results:
        continue
    rec = os.path.join(C, "cases", cid, "zenodo-record")
    report = os.path.join(C, "verify-reports", ("rerun-" if rerun_n else "") + cid + ".md")
    os.makedirs(os.path.dirname(report), exist_ok=True)
    # The referee's copy of the manuscript: it sits beside the record, not in it, so without
    # --paper a number printed only in the paper (level A) is never checked.
    paper = os.path.join(C, "cases", cid, "manuscript.md")
    cmd = [sys.executable, "-m", "shannon", "verify", rec, "--report", report, "--paper", paper] + \
          (["--rerun", "--cores", "4"] if rerun_n else [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    fails = [line[7:].split(":")[0] for line in p.stdout.splitlines() if line.startswith("[FAIL]")]
    results[cid] = {"level": level, "passed": p.returncode == 0, "failed_checks": sorted(set(fails))}
    json.dump(results, open(out_path, "w"), indent=1, sort_keys=True)
    print(cid, level, "PASS" if p.returncode == 0 else "FAIL " + ",".join(sorted(set(fails))), flush=True)

table = defaultdict(lambda: [0, 0, defaultdict(int)])
for r in results.values():
    t = table[r["level"]]
    t[0] += 1
    t[1] += not r["passed"]
    for f in r["failed_checks"]:
        t[2][f] += 1
print("\nlevel      n  flagged  by check")
for level in sorted(table, key=lambda x: (x != "genuine", x)):
    n, flagged, by = table[level]
    print(f"{level:9s} {n:3d} {flagged:7d}  {dict(by)}")
