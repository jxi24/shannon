"""Helpers shared by the step scripts of this workflow (written by an agent).

Every step runs with the study directory as its working directory and gets
SHANNON_PARAMS (its step configuration, key "parameters"), SHANNON_OUT and
SHANNON_SEED from the step runner. The ChiEFT repository files the steps use are
copied, unchanged, under chieft/ (AchillesGen/ChiEFT at commit
867c853c7b4a8ce9932a8677c3184e4385b74049), so the repository's own path logic
(chieft/paper/chieft/__init__.py: REPO = two levels up) finds chieft/ChiEFT_UFO.
"""
import hashlib
import json
import os
import sys

REPO = os.path.abspath("chieft")
PAPER = os.path.join(REPO, "paper")
UFO = os.path.join(REPO, "ChiEFT_UFO")
SHIPPED_CARD = os.path.join(REPO, "param_card.dat")
# The card every physics step uses: derived from the manifest's parameter table.
CARD = os.path.abspath(os.path.join("results", "steps", "param_card", "param_card.dat"))

# Values that mark a parameter the paper and the repository leave open.
UNSET_PREFIXES = ("NOT SET", "NOT STATED")


def params():
    """The parameters this step was given, refusing any that are still unset."""
    with open(os.environ["SHANNON_PARAMS"]) as fh:
        p = json.load(fh)["parameters"]
    unset = sorted(k for k, v in p.items()
                   if isinstance(v, str) and v.upper().startswith(UNSET_PREFIXES))
    if unset:
        raise SystemExit(f"parameters {unset} are not set; set them in spec.yaml before "
                         "running (this is a gap in the paper, not a value to guess)")
    return p


def out(*parts):
    d = os.environ["SHANNON_OUT"]
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, *parts)


def seed():
    return int(os.environ["SHANNON_SEED"])


def write_json(name, obj):
    with open(out(name), "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.write("\n")


def write_check(passed, observed, criterion):
    """check.json as the step runner expects it: passed, observed (and the criterion
    the script applied, so a reader can compare it with the spec's `expect:`)."""
    write_json("check.json", {"passed": bool(passed), "observed": observed,
                              "criterion_applied": criterion})


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def use_repo_paper_code(*subdirs):
    """Put chieft/paper (package `chieft`) and the given subdirectories on sys.path."""
    for d in (PAPER,) + tuple(os.path.join(PAPER, s) for s in subdirs):
        if d not in sys.path:
            sys.path.insert(0, d)


def rel_diff(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-300)
