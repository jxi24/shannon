#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""An independent validator for HEP Verifiable Records (spec/hep-verifiable-record-0.2.md).

    python3 hvr_validate.py RECORD_DIR [--paper manuscript.txt]

It reads only `record.json` and the files it lists, uses only the Python standard
library, shares no code with Shannon, and never executes anything from the record. It
checks producer conformance (P1 to P6) and the level 1 checks V1 to V3 (V4 with --paper,
for a plain-text manuscript). It cannot re-derive tool files or re-execute steps: those
are levels 2 and 3, for a full implementation.

Exit status: 0 if every check passes, 1 otherwise.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation

ORIGINS = {"agent", "human", "external", "restricted", "tool", "derived"}
KINDS = {"generate", "shower", "simulate", "reconstruct", "select", "calculate", "compare",
         "fit", "unfold", "derive", "plot", "check", "other"}
REQUIRED = ["hvr", "title", "creators", "intent", "artifacts", "steps", "environments",
            "pins", "attempts", "claims", "level"]
UNLISTED_OK = {"record.json", "MANIFEST.sha256"}
NUMBER = re.compile(r"(?<![\w.])[-+−]?(?:\d+\.\d+(?:[eE][-+−]?\d+)?|\d+[eE][-+−]?\d+)"
                    r"(?![\w]|\.\d)")


class Report:
    def __init__(self):
        self.failed = 0

    def add(self, check, ok, detail):
        self.failed += not ok
        print(f"[{'PASS' if ok else 'FAIL'}] {check}: {detail}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def inside(root, rel):
    path = os.path.realpath(os.path.join(root, rel))
    if not path.startswith(os.path.realpath(root) + os.sep):
        raise ValueError(f"'{rel}' is outside the record")
    return path


def resolve(node, pointer):
    """a/b[k=v]/c[0] into parsed JSON."""
    for seg in [s for s in pointer.split("/") if s]:
        m = re.match(r"^([^\[\]]*)((?:\[[^\]]+\])*)$", seg)
        if not m:
            raise KeyError(f"bad path segment '{seg}'")
        if m.group(1):
            node = node[m.group(1)]
        for sel in re.findall(r"\[([^\]]+)\]", m.group(2)):
            if "=" in sel:
                k, v = sel.split("=", 1)
                hits = [x for x in node if isinstance(x, dict) and str(x.get(k)) == v]
                if len(hits) != 1:
                    raise KeyError(f"[{sel}] matched {len(hits)} entries")
                node = hits[0]
            else:
                node = node[int(sel)]
    return node


def tolerance(printed):
    d = Decimal(printed.strip().replace("−", "-"))
    return Decimal(5) * Decimal(10) ** (d.as_tuple().exponent - 1)


def validate(root, paper=None):
    rep = Report()
    try:
        with open(os.path.join(root, "record.json")) as fh:
            rec = json.load(fh)
    except (OSError, ValueError) as err:
        rep.add("manifest", False, f"record.json cannot be read: {err}")
        return rep
    missing = [k for k in REQUIRED if k not in rec]
    rep.add("manifest", not missing, f"required members present (hvr {rec.get('hvr')})"
            if not missing else f"missing members: {missing}")
    if missing:
        return rep

    arts = {a.get("path"): a for a in rec["artifacts"]}
    bad_origin = sorted(p for p, a in arts.items() if a.get("origin") not in ORIGINS)
    rep.add("origin", not bad_origin and len(arts) == len(rec["artifacts"]),
            "every artifact has exactly one known origin" if not bad_origin
            else f"unknown origin: {bad_origin[:5]}")

    # P1: listed files are present with the listed hash (restricted inputs excepted)
    wrong = []
    for path, a in arts.items():
        if a.get("origin") == "restricted" or a.get("retained") is False:
            continue
        try:
            full = inside(root, path)
            if not os.path.isfile(full):
                wrong.append(f"{path} is missing")
            elif sha256(full) != a.get("sha256"):
                wrong.append(f"{path} does not have the listed hash")
        except ValueError as err:
            wrong.append(str(err))
    rep.add("P1/V1 integrity", not wrong, f"{len(arts)} listed files match their hashes"
            if not wrong else "; ".join(wrong[:5]))

    # P2: nothing unlisted
    present = set()
    for d, _dirs, names in os.walk(root):
        for n in names:
            present.add(os.path.relpath(os.path.join(d, n), root).replace(os.sep, "/"))
    unlisted = sorted(present - set(arts) - UNLISTED_OK)
    rep.add("P2 completeness", not unlisted, "no unlisted files" if not unlisted
            else f"files not in the manifest: {unlisted[:5]}")

    # P3: derived artifacts come from exactly one step; inputs precede their use
    steps = rec["steps"]
    made, problems = {}, []
    order = {s.get("id"): i for i, s in enumerate(steps)}
    for s in steps:
        if s.get("kind") not in KINDS:
            problems.append(f"step {s.get('id')}: unknown kind {s.get('kind')}")
        for o in s.get("outputs", []):
            if o in made:
                problems.append(f"{o} is written by {made[o]} and {s.get('id')}")
            made[o] = s.get("id")
    for path, a in arts.items():
        if a.get("origin") == "derived":
            if a.get("step") not in order:
                problems.append(f"{path}: derived by unknown step '{a.get('step')}'")
            elif made.get(path) != a.get("step"):
                problems.append(f"{path}: not an output of its step '{a.get('step')}'")
        elif path in made:
            problems.append(f"{path}: a step writes it but its origin is {a.get('origin')}")
    for s in steps:
        for i in s.get("inputs", []) + s.get("code", []):
            if i not in arts:
                problems.append(f"step {s.get('id')}: input {i} is not an artifact")
            elif i in made and order[made[i]] >= order[s.get("id")]:
                problems.append(f"step {s.get('id')}: input {i} is produced later")
    rep.add("P3 derivation graph", not problems,
            f"{sum(a.get('origin') == 'derived' for a in arts.values())} derived artifacts, "
            f"each the output of one of {len(steps)} steps" if not problems
            else "; ".join(problems[:5]))

    # P4: environments
    envs = rec["environments"]
    problems = [f"step {s.get('id')}: environment '{s.get('environment')}' is not defined"
                for s in steps if s.get("environment") not in envs]
    unpinned = sorted(n for n, e in envs.items()
                      if not re.search(r"@sha256:[0-9a-f]{64}$", str(e.get("image"))))
    online = sorted(s.get("id") for s in steps if s.get("network") != "none")
    if rec.get("level", 0) >= 2:
        if unpinned:
            problems.append(f"level {rec['level']} claimed but not pinned by digest: {unpinned}")
        if online:
            problems.append(f"level {rec['level']} claimed but steps had network or ran on "
                            f"a host: {online[:5]}")
    rep.add("P4 environments", not problems,
            (f"every step names an environment; {len(unpinned)} not pinned by digest"
             f"{' (' + ', '.join(unpinned) + ')' if unpinned else ''}") if not problems
            else "; ".join(problems[:5]))

    # P5 + V2 + V3: claims
    claims = rec["claims"]
    problems, n = [], 0
    cache = {}
    for v in claims.get("values", []):
        n += 1
        a = arts.get(v.get("artifact"))
        if not a or a.get("origin") != "derived":
            problems.append(f"{v.get('printed')}: {v.get('artifact')} is not a derived artifact")
            continue
        try:
            if v["artifact"] not in cache:
                with open(inside(root, v["artifact"])) as fh:
                    cache[v["artifact"]] = json.load(fh)
            actual = resolve(cache[v["artifact"]], v.get("pointer", ""))
            if isinstance(actual, bool) or not isinstance(actual, (int, float)):
                raise ValueError(f"{actual!r} is not a number")
            tol = Decimal(str(v["tolerance"])) if "tolerance" in v else tolerance(v["printed"])
            printed = Decimal(v["printed"].replace("−", "-"))
            if abs(Decimal(repr(float(actual))) - printed) > tol:
                problems.append(f"printed {v['printed']} but {v['artifact']}#{v.get('pointer')} "
                                f"holds {actual}")
        except (OSError, ValueError, KeyError, IndexError, TypeError, InvalidOperation) as err:
            problems.append(f"{v.get('printed')}: {err}")
    rep.add("P5/V2 claimed values", not problems,
            f"{n} printed values match derived artifacts at their printed precision"
            if not problems else "; ".join(problems[:5]))
    problems = [f"{f.get('id')}: {f.get('artifact')} is not a derived artifact"
                for f in claims.get("figures", [])
                if (arts.get(f.get("artifact")) or {}).get("origin") != "derived"]
    rep.add("V3 figures", not problems, f"{len(claims.get('figures', []))} figures are derived "
            "artifacts" if not problems else "; ".join(problems[:5]))
    no_reason = [str(o.get("value")) for o in claims.get("other_numbers", [])
                 if not str(o.get("why") or "").strip()]
    if no_reason:
        rep.add("claims", False, f"other_numbers without a reason: {no_reason}")

    # checks: a failed check blocks claims; "verified" needs a check that ran (P10, P11)
    checks = rec.get("checks", [])
    failed = [c.get("id") for c in checks if c.get("passed") is not True]
    purpose = rec.get("purpose", "exploratory")
    rep.add("P11 checks", not failed or purpose == "exploratory",
            f"{len(checks) - len(failed)} of {len(checks)} declared check(s) passed"
            + (f"; FAILED: {failed}" if failed else "")
            + ("" if checks else ": nothing in this record may be described as verified"))
    by_step = {s.get("id"): s for s in steps}
    orphan = [c.get("id") for c in checks if by_step.get(c.get("step"), {}).get("kind") != "check"]
    if orphan:
        rep.add("P8 checks", False, f"check(s) {orphan} are not the output of a step of kind "
                "`check`: a check is something that ran")

    # P6: a successful attempt produced the result in the record
    result = rec.get("result") or {}
    ok = any(a.get("event") == "run" and a.get("status") == "success"
             and a.get("result_sha256") == result.get("sha256") for a in rec["attempts"])
    ok = ok and (arts.get(result.get("artifact")) or {}).get("sha256") == result.get("sha256")
    runs = [a for a in rec["attempts"] if a.get("event") == "run"]
    rep.add("P6 attempts", ok, f"the result is the output of a logged successful run "
            f"({len(runs)} run(s), {sum(a.get('status') != 'success' for a in runs)} failed, "
            f"{len({a.get('spec_sha256') for a in rec['attempts']})} specification(s))"
            if ok else "no logged successful run produced the result in the record")

    # V4: a plain-text manuscript, when given
    if paper:
        with open(paper, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        printed = [m.group(0).replace("−", "-").lstrip("+").lower()
                   for m in NUMBER.finditer(text)]
        claimed = {v["printed"].replace("−", "-").lstrip("+").lower()
                   for v in claims.get("values", [])}
        exempt = set()
        for o in claims.get("other_numbers", []):
            try:
                exempt.add(Decimal(str(o.get("value"))))
            except InvalidOperation:
                pass
        loose = sorted({p for p in printed if p not in claimed and Decimal(p) not in exempt})
        whole = set(re.findall(r"(?<![\w.])\d+(?![\w]|\.\d)", text))
        absent = sorted(c for c in claimed if c not in printed and c not in whole)
        rep.add("V4 manuscript", not absent,
                f"every claimed value appears in the manuscript; {len(loose)} other decimal "
                f"number(s) are for a reader to judge (spec inputs are not known to this "
                f"validator): {loose[:8]}" if not absent
                else f"claimed values absent from the manuscript: {absent[:8]}")

    restricted = sorted(p for p, a in arts.items() if a.get("origin") == "restricted")
    agent = sum(a.get("origin") == "agent" for a in arts.values())
    print(f"[INFO] origins: {agent} agent-written, "
          f"{sum(a.get('origin') == 'human' for a in arts.values())} human-written, "
          f"{sum(a.get('origin') == 'external' for a in arts.values())} external, "
          f"{len(restricted)} restricted, "
          f"{sum(a.get('origin') == 'tool' for a in arts.values())} tool, "
          f"{sum(a.get('origin') == 'derived' for a in arts.values())} derived")
    if restricted:
        print(f"[INFO] results downstream of restricted inputs cannot be checked here: "
              f"{restricted[:5]}")
    after = rec.get("changes_after_results", [])
    print(f"[INFO] purpose: {purpose}. Changes after results existed: {len(after)}"
          + "".join(f"\n         - {len(c.get('changes', []))} difference(s), "
                    f"{len(c.get('removed', []))} removal(s), after a "
                    f"{c.get('results_existed')} run" for c in after))
    if purpose == "decision":
        missing = [k for k in ("reproductions", "responsibility") if not rec.get(k)]
        rep.add("purpose", not missing, "decision-grade record carries reproductions and "
                "signatures" if not missing else
                f"offered for DECISION but has no {' and no '.join(missing)}")
    print(f"[INFO] producer claims level {rec.get('level')}; this validator checks level 1 "
          "only (no re-derivation, no re-execution)")
    return rep


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("record")
    p.add_argument("--paper", help="a plain-text manuscript to check against the claims")
    a = p.parse_args(argv)
    rep = validate(os.path.abspath(a.record), a.paper)
    print(f"\n{'CONFORMS (level 1 checks)' if not rep.failed else 'DOES NOT CONFORM'}")
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
