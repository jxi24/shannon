# SPDX-License-Identifier: GPL-3.0-or-later
"""Changes after results: what differs between a specification that produced results
and the one rendered after it (HEP Verifiable Record, controls P5 and P7).

An agent that adjusts a parameter until a plot matches, or drops an uncertainty
variation that looked bad, does it by rendering a new specification after seeing a
result. The history keeps every specification in full, so the differences can be listed:
what changed, from what to what, and that results existed when it changed.

Standard library only: the same code is used when the study is exported and when a
verifier recomputes the list from the history.
"""

from __future__ import annotations

import json


def _keyed(items):
    """A list of dicts with unique `name`s as a dict, so entries are matched by name."""
    if items and all(isinstance(x, dict) and "name" in x for x in items):
        names = [x["name"] for x in items]
        if len(set(names)) == len(names):
            return {str(x["name"]): x for x in items}
    return None


def diff(a, b, path=""):
    """[{path, from, to}] for every leaf that differs. A missing side is None."""
    if isinstance(a, list) and isinstance(b, list):
        ka, kb = _keyed(a), _keyed(b)
        if ka is not None and kb is not None:
            a, b = ka, kb
        elif a != b:
            return [{"path": path, "from": a, "to": b}]
        else:
            return []
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            sub = f"{path}/{k}" if path else str(k)
            if k not in b:
                out.append({"path": sub, "from": a[k], "to": None})
            elif k not in a:
                out.append({"path": sub, "from": None, "to": b[k]})
            else:
                out += diff(a[k], b[k], sub)
        return out
    return [] if a == b else [{"path": path, "from": a, "to": b}]


def after_results(history: list) -> list:
    """One entry per specification that replaced one which had produced results.

    `history` is the list of events of history.jsonl. Returns
    [{time, from_spec, to_spec, results_existed, changes, removed, detail}], where
    `detail` is False when the history predates full specifications and only the fact
    of a change is known.
    """
    out = []
    current, ran = None, None      # the latest render, and the status of a run of it
    for h in history:
        if h.get("event") == "run":
            if current is not None:
                ran = h.get("status") or "unknown"
        elif h.get("event") == "render":
            if current is not None and ran is not None \
                    and h.get("spec_sha256") != current.get("spec_sha256"):
                old, new = current.get("spec"), h.get("spec")
                changes = diff(old, new) if old is not None and new is not None else []
                out.append({
                    "time": h.get("time"), "from_spec": current.get("spec_sha256"),
                    "to_spec": h.get("spec_sha256"), "results_existed": ran,
                    "detail": old is not None and new is not None, "changes": changes,
                    "removed": [c["path"] for c in changes if c["to"] is None]})
            if current is None or h.get("spec_sha256") != current.get("spec_sha256"):
                ran = None
            current = h
    return out


def describe(change: dict, limit: int = 6) -> str:
    def short(v):
        s = json.dumps(v, sort_keys=True) if not isinstance(v, str) else v
        return s if len(s) <= 60 else s[:57] + "..."
    if not change["detail"]:
        return "the specification changed (this history predates full specifications)"
    parts = []
    for c in change["changes"][:limit]:
        if c["to"] is None:
            parts.append(f"REMOVED {c['path']} (was {short(c['from'])})")
        elif c["from"] is None:
            parts.append(f"added {c['path']} = {short(c['to'])}")
        else:
            parts.append(f"{c['path']}: {short(c['from'])} -> {short(c['to'])}")
    more = len(change["changes"]) - limit
    return "; ".join(parts) + (f"; and {more} more" if more > 0 else "")
