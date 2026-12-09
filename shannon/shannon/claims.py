# SPDX-License-Identifier: GPL-3.0-or-later
"""Tie every number and figure in a paper to the workflow output it came from.

paper/claims.yaml, written alongside the paper::

    paper: "Constraining FSI with Achilles (arXiv:XXXX.XXXXX)"
    claims:
      - id: fsi-dpt
        where: "Sec. 4.2"
        text: "Without FSI the MINERvA dpT chi2/ndof rises from 1.96 to 5.39"
        values:
          - quoted: "1.96"        # exactly as printed in the paper, as a string
            source: results/summary.json#measurements[measurement=MINERvA_CC0pinp_STV_XSec_1Ddpt_nu]/variants/nominal/chi2_ndof
          - quoted: "5.39"
            source: results/summary.json#measurements[measurement=MINERvA_CC0pinp_STV_XSec_1Ddpt_nu]/variants/no_fsi/chi2_ndof
    figures:
      - id: fig3
        where: "Figure 3"
        file: results/plots/MINERvA_CC0pinp_STV_XSec_1Ddpt_nu.png

The manuscript itself is checked too, so that the claims file cannot describe a different
paper than the one submitted. Name it in claims.yaml (`manuscript: paper/manuscript.tex`,
a text file inside the study) and/or give the referee's copy to `shannon verify --paper`.
Every decimal or scientific-notation number printed in the manuscript must then be one of

    a quoted claim value                       (so it is tied to a workflow output)
    a number in the study's spec.yaml          (an input, not a result)
    listed under `other_numbers:` with a reason, e.g.
        other_numbers:
          - {value: "91.2", why: "centre-of-mass energy in GeV"}

and every quoted claim value must appear in the manuscript. Plain integers (event counts,
bin counts, years, section numbers) are not checked. verify lists `other_numbers` so a
referee can see what was exempted and why.

A quoted value passes when the workflow's number rounds to it: "1.96" allows +-0.005,
"7.1e-09" allows +-0.05e-09. Quote values as strings so their precision is known; give
`tolerance:` to override. A number in the paper that no workflow output supports, or a
figure the workflow did not make, fails -- which is the point: an AI (or a person) cannot
put a result in the paper that the reproducible workflow did not produce.
"""

from __future__ import annotations

import json
import os
import re
from decimal import Decimal, InvalidOperation

import yaml

_SEG = re.compile(r"^(?P<key>[^\[\]]*)(?P<sels>(?:\[[^\]]+\])*)$")


class ClaimError(ValueError):
    pass


def _inside(root: str, rel: str) -> str:
    """``root/rel``, refusing anything that escapes ``root``."""
    base = os.path.abspath(root)
    path = os.path.abspath(os.path.join(base, rel))
    if os.path.commonpath([base, path]) != base:
        raise ClaimError(f"'{rel}' is outside the study")
    return path


def resolve(source: str, root: str):
    """``file#a/b[k=v]/c[0]`` -> the value, reading ``file`` relative to ``root``."""
    if "#" not in source:
        raise ClaimError(f"source '{source}' has no '#path' into the file")
    rel, pointer = source.split("#", 1)
    path = _inside(root, rel)
    if not os.path.exists(path):
        raise ClaimError(f"source file '{rel}' does not exist")
    with open(path) as fh:
        node = json.load(fh) if path.endswith(".json") else yaml.safe_load(fh)
    for seg in [s for s in pointer.split("/") if s]:
        m = _SEG.match(seg)
        if not m:
            raise ClaimError(f"bad path segment '{seg}'")
        key = m.group("key")
        if key:
            if not isinstance(node, dict) or key not in node:
                raise ClaimError(f"'{key}' not found while resolving '{source}'")
            node = node[key]
        for sel in re.findall(r"\[([^\]]+)\]", m.group("sels")):  # a[1][2]: chained
            if not isinstance(node, list):
                raise ClaimError(f"'[{sel}]' applied to a non-list in '{source}'")
            if "=" in sel:
                k, v = sel.split("=", 1)
                hits = [x for x in node if isinstance(x, dict) and str(x.get(k)) == v]
                if len(hits) != 1:
                    raise ClaimError(f"'[{sel}]' matched {len(hits)} entries in '{source}'")
                node = hits[0]
            else:
                node = node[int(sel)]
    return node


def tolerance_of(quoted: str) -> Decimal:
    """Half a unit in the last printed digit: '1.96' -> 0.005, '7.1e-09' -> 5e-11."""
    try:
        d = Decimal(quoted.strip())
    except InvalidOperation as err:
        raise ClaimError(f"quoted value '{quoted}' is not a number") from err
    return Decimal(5) * Decimal(10) ** (d.as_tuple().exponent - 1)


def check_value(entry: dict, root: str) -> dict:
    quoted = entry.get("quoted")
    if isinstance(quoted, (int, float)) and "tolerance" not in entry:
        raise ClaimError(f"quote {quoted!r} as a string (e.g. \"{quoted}\") so its precision "
                         "is known, or give an explicit tolerance")
    actual = resolve(entry["source"], root)
    if not isinstance(actual, (int, float)) or isinstance(actual, bool):
        raise ClaimError(f"{entry['source']} is {actual!r}, not a number")
    tol = Decimal(str(entry["tolerance"])) if "tolerance" in entry else tolerance_of(str(quoted))
    diff = abs(Decimal(repr(float(actual))) - Decimal(str(quoted)))
    return {"quoted": str(quoted), "actual": actual, "tolerance": float(tol),
            "source": entry["source"], "ok": diff <= tol}


def check(claims_path: str, root: str) -> dict:
    """Check every claim and figure against the outputs under ``root``."""
    with open(claims_path) as fh:
        doc = yaml.safe_load(fh) or {}
    out = {"paper": doc.get("paper", ""), "claims": [], "figures": []}
    for c in doc.get("claims") or []:
        row = {"id": c.get("id"), "where": c.get("where", ""), "text": c.get("text", ""),
               "values": [], "ok": True}
        if not c.get("values"):
            row.update(ok=False, error="claim has no values tied to an output")
        for v in c.get("values") or []:
            try:
                r = check_value(v, root)
            except (ClaimError, KeyError, IndexError, ValueError) as err:
                r = {"quoted": str(v.get("quoted")), "source": v.get("source"), "ok": False,
                     "error": str(err)}
            row["values"].append(r)
            row["ok"] &= r["ok"]
        out["claims"].append(row)
    for f in doc.get("figures") or []:
        rel = f.get("file", "")
        try:
            ok = rel.startswith("results/") and os.path.isfile(_inside(root, rel))
        except ClaimError:
            ok = False
        out["figures"].append({"id": f.get("id"), "where": f.get("where", ""), "file": rel,
                               "ok": ok, **({} if ok else {"error":
                               "not a file the workflow wrote under results/"})})
    out["ok"] = all(c["ok"] for c in out["claims"]) and all(f["ok"] for f in out["figures"])
    return out


# ---------------------------------------------------------------------------
# The manuscript against the claims
# ---------------------------------------------------------------------------

_NUM = re.compile(r"(?<![\w.])[-+\u2212]?(?:\d+\.\d+(?:[eE][-+\u2212]?\d+)?|\d+[eE][-+\u2212]?\d+)"
                  r"(?![\w]|\.\d)")


# Words by which a paper claims a check was made (HVR control P10).
_VERIFIED = re.compile(r"\b(?:verif(?:y|ied|ies|ication)|validat(?:e|ed|es|ion)|"
                       r"cross-?check(?:s|ed)?|double-?check(?:s|ed)?|confirm(?:s|ed)|"
                       r"benchmark(?:ed)?)\b", re.IGNORECASE)


def _norm(token: str) -> str:
    return token.replace("\u2212", "-").lstrip("+").lower()


def _dec(token: str):
    try:
        return Decimal(_norm(token))
    except InvalidOperation:
        return None


def paper_numbers(text: str) -> list:
    """Decimal and scientific-notation numbers printed in a manuscript, in order."""
    return [_norm(m.group(0)) for m in _NUM.finditer(text)]


def _scalars(node):
    if isinstance(node, dict):
        for v in node.values():
            yield from _scalars(v)
    elif isinstance(node, list):
        for v in node:
            yield from _scalars(v)
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        yield Decimal(repr(node))
    elif isinstance(node, str):
        for tok in paper_numbers(node):
            d = _dec(tok)
            if d is not None:
                yield d


_TEX_COMMENT = re.compile(r"(?<!\\)%.*")
_TEX_MACRO = re.compile(r"\\shn\s*\{([^{}]*)\}")
_TEX_LAYOUT = re.compile(
    r"\\includegraphics\s*\[[^\]]*\]"                       # [width=0.8\linewidth]
    r"|\d+(?:\.\d+)?\s*\\(?:text|line|column|paper)(?:width|height)"
    r"|\\(?:input|include|includegraphics|label|ref|eqref|cite\w*|bibliography\w*|url|"
    r"usepackage|documentclass)\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}")


def strip_tex_comments(text: str) -> str:
    return _TEX_COMMENT.sub("", text)


def expand_tex(text: str, macros: dict):
    """A .tex manuscript as the reader sees its numbers: comments and layout lengths
    dropped, \\shn{key} replaced by its value. Returns (text, unknown keys)."""
    text = strip_tex_comments(text)
    unknown = []

    def value(m):
        key = m.group(1).strip()
        if key in macros:
            return macros[key]
        if key not in unknown:
            unknown.append(key)
        return ""
    text = _TEX_MACRO.sub(value, text)
    return _TEX_LAYOUT.sub(" ", text), unknown


def read_paper(path: str) -> str:
    if path.lower().endswith(".pdf"):
        import shutil
        import subprocess
        if not shutil.which("pdftotext"):
            raise ClaimError("a PDF manuscript needs pdftotext; give the .tex/.md source instead")
        return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True,
                              text=True, check=True).stdout
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def check_paper(paper_path: str, claims_path: str, root: str) -> dict:
    """Is every number in the manuscript accounted for, and is every claim in it?"""
    with open(claims_path) as fh:
        doc = yaml.safe_load(fh) or {}
    quoted = [str(v.get("quoted")) for c in doc.get("claims") or [] for v in c.get("values") or []]
    other = doc.get("other_numbers") or []
    spec_path = os.path.join(root, "spec.yaml")
    inputs = set()
    if os.path.exists(spec_path):
        with open(spec_path) as fh:
            inputs = set(_scalars(yaml.safe_load(fh)))
    exempt = {_dec(str(o.get("value"))) for o in other if isinstance(o, dict)}
    claimed = {_norm(q) for q in quoted}
    text = read_paper(paper_path)
    unknown = []
    if paper_path.lower().endswith(".tex"):
        macros = {str(v["macro"]): str(v.get("quoted")) for c in doc.get("claims") or []
                  for v in c.get("values") or [] if v.get("macro")}
        text, unknown = expand_tex(text, macros)
    verified = [m.group(0).lower() for m in _VERIFIED.finditer(text)]
    printed = paper_numbers(text)
    unsupported = ["\\shn{" + k + "}" for k in unknown]
    for tok in printed:
        d = _dec(tok)
        if tok in claimed or d in inputs or d in exempt:
            continue
        if tok not in unsupported:
            unsupported.append(tok)
    printed_set = set(printed)
    # integers are not extracted above (too many are not results); a claimed integer
    # only has to appear as a whole number somewhere in the text
    whole = set(re.findall(r"(?<![\w.])[-+\u2212]?\d+(?![\w]|\.\d)", text))
    whole = {_norm(w) for w in whole}
    absent = sorted({q for q in claimed if q not in printed_set and q not in whole})
    no_reason = [str(o.get("value")) for o in other
                 if not (isinstance(o, dict) and str(o.get("why") or "").strip())]
    return {"paper": paper_path, "n_numbers": len(printed), "unsupported": unsupported,
            "claims_absent": absent, "other_numbers": other, "other_without_reason": no_reason,
            "verified_words": verified,
            "ok": not unsupported and not absent and not no_reason}


def manuscript_of(claims_path: str, root: str):
    """The manuscript claims.yaml names (a file inside the study), or None."""
    with open(claims_path) as fh:
        rel = (yaml.safe_load(fh) or {}).get("manuscript")
    return _inside(root, rel) if rel else None
