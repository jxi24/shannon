# SPDX-License-Identifier: GPL-3.0-or-later
r"""Numbers for the paper, straight from the results: no copying, no typing.

    python3 -m shannon tex <study> --list                    # every value and its key
    python3 -m shannon tex <study> --paper paper/manuscript.tex

writes ``paper/shannon-numbers.tex``. In the manuscript:

    \input{shannon-numbers}
    ... Monash gives $\chi^2/\mathrm{ndof} = \shn{toy_a_m0/nominal/chi2_ndof}$ ...
    \includegraphics{../results/plots/toy_a_m0.png}

``\shn{key}`` expands to the value the workflow produced, formatted once and for all; an
unknown key is a LaTeX error. With ``--paper`` the same command also writes
``paper/claims.yaml`` from the macros and figures the manuscript uses, so the claims file
is generated, not hand-written, and then checks the manuscript: a result typed by hand
instead of through ``\shn`` is reported (see shannon/claims.py for ``other_numbers``, the
place for numbers that are not results: beam energies, thresholds, values from other
papers). Re-run it whenever the results or the manuscript change.

Keys
    <measurement>/<variant>/<quantity>     chi2, chi2_ndof, ndof, p_data, q_cmp, delta_chi2, ...
    <measurement>/nbins
    total/<variant>/<quantity>             chi2, ndof, delta_chi2, n_better
    fit/<path into results/inference.json>
    any name you define in paper/numbers.yaml

paper/numbers.yaml (optional)
    formats: {chi2_ndof: ".3f"}            # by quantity; Python format specs
    values:
      as_best: {source: "results/inference.json#best_fit/alphas", format: ".4f"}

Values are printed in plain notation (``2.4e-18``), so the same text can be checked in the
.tex source and in the PDF.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

import yaml

from . import claims as claims_mod

NUMBERS = "shannon-numbers.tex"
FORMATS = {"chi2_ndof": ".2f", "chi2": ".1f", "delta_chi2": ".1f", "ndof": "d", "nbins": "d",
           "n_better": "d", "n_measurements": "d", "selected_events": "d",
           "p_data": ".1e", "p_cmp": ".1e", "q_cmp": ".1e"}
DEFAULT_FORMAT = ".3g"
_KEY_OK = re.compile(r"[^A-Za-z0-9_:./=\-\[\]+]")
_USE = re.compile(r"\\shn\s*\{([^{}]*)\}")
_GRAPHICS = re.compile(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^{}]*)\}")


class TexError(ValueError):
    pass


def _key(text: str) -> str:
    return _KEY_OK.sub("-", text)


def _fmt(value, spec: str) -> str:
    if spec == "d":
        return str(int(round(value)))
    return format(float(value), spec)


def _leaf(path: str) -> str:
    return re.sub(r"\[.*?\]$", "", path.rsplit("/", 1)[-1])


def _flatten(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _flatten(v, f"{path}/{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _flatten(v, f"{path}[{i}]")
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        yield path, node


def _settings(study: str) -> dict:
    path = os.path.join(study, "paper", "numbers.yaml")
    if not os.path.exists(path):
        return {}
    with open(path) as fh:
        return yaml.safe_load(fh) or {}


def catalogue(study: str) -> dict:
    """{key: {"source", "value", "text"}} for every number the paper may quote."""
    settings = _settings(study)
    formats = {**FORMATS, **(settings.get("formats") or {})}
    out = {}

    def add(key, source, value, spec=None):
        if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
            return
        if value != value or value in (float("inf"), float("-inf")):
            return
        out[_key(key)] = {"source": source, "value": value,
                          "text": _fmt(value, spec or formats.get(_leaf(source), DEFAULT_FORMAT))}

    spath = os.path.join(study, "results", "summary.json")
    if not os.path.exists(spath):
        raise TexError(f"{spath} does not exist: run the study first")
    with open(spath) as fh:
        summary = json.load(fh)
    if summary.get("mode") == "pipeline":
        # every number in every JSON file a step wrote: <step>/<file>/<path inside it>
        for name, st in summary["steps"].items():
            for rel in st["outputs"]:
                if rel.endswith(".json") and os.path.isfile(os.path.join(study, rel)):
                    with open(os.path.join(study, rel)) as fh:
                        stem = os.path.splitext(os.path.basename(rel))[0]
                        for path, value in _flatten(json.load(fh)):
                            add(f"{name}/{stem}/{path}", f"{rel}#{path}", value)
        summary = {"measurements": []}
    for row in summary["measurements"]:
        name = row["measurement"]
        base = f"results/summary.json#measurements[measurement={name}]"
        add(f"{name}/nbins", f"{base}/nbins", row.get("nbins"))
        for v, x in row["variants"].items():
            for leaf, value in x.items():
                add(f"{name}/{v}/{leaf}", f"{base}/variants/{v}/{leaf}", value)
    for v, t in summary.get("totals", {}).items():
        for leaf, value in t.items():
            add(f"total/{v}/{leaf}", f"results/summary.json#totals/{v}/{leaf}", value)
    ipath = os.path.join(study, "results", "inference.json")
    if os.path.exists(ipath):
        with open(ipath) as fh:
            for path, value in _flatten(json.load(fh)):
                add(f"fit/{path}", f"results/inference.json#{path}", value)
    for name, v in (settings.get("values") or {}).items():
        try:
            value = claims_mod.resolve(v["source"], study)
        except (claims_mod.ClaimError, KeyError) as err:
            raise TexError(f"paper/numbers.yaml: value '{name}': {err}") from err
        add(name, v["source"], value, v.get("format"))
    return out


def numbers_tex(cat: dict) -> str:
    lines = [
        "% Generated by `shannon tex` from the study's results. Do not edit: re-run it.",
        "% Use \\shn{key} in the manuscript; an unknown key is an error.",
        "\\makeatletter",
        "\\providecommand{\\shn}[1]{\\@ifundefined{shn@\\detokenize{#1}}%",
        "  {\\PackageError{shannon}{No workflow value named '\\detokenize{#1}'}"
        "{Run: python3 -m shannon tex <study> --list}}%",
        "  {\\mbox{\\csname shn@\\detokenize{#1}\\endcsname}}}",
    ]
    lines += [f"\\expandafter\\gdef\\csname shn@\\detokenize{{{k}}}\\endcsname{{{v['text']}}}"
              for k, v in sorted(cat.items())]
    return "\n".join(lines + ["\\makeatother", ""])


def write_numbers(study: str) -> dict:
    cat = catalogue(study)
    os.makedirs(os.path.join(study, "paper"), exist_ok=True)
    with open(os.path.join(study, "paper", NUMBERS), "w") as fh:
        fh.write(numbers_tex(cat))
    return cat


def uses(text: str) -> list:
    """Keys of the \\shn{...} macros a manuscript uses, in order, without duplicates."""
    seen = []
    for m in _USE.finditer(claims_mod.strip_tex_comments(text)):
        k = m.group(1).strip()
        if k not in seen:
            seen.append(k)
    return seen


def sync(study: str, paper_rel: str) -> dict:
    """Write the numbers file and generate paper/claims.yaml from the manuscript."""
    cat = write_numbers(study)
    paper = os.path.join(study, paper_rel)
    if not os.path.isfile(paper):
        raise TexError(f"manuscript {paper} does not exist")
    with open(paper, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    used = uses(text)
    unknown = [k for k in used if k not in cat]
    if unknown:
        raise TexError("the manuscript uses \\shn keys the results do not have: "
                       + ", ".join(unknown) + " (python3 -m shannon tex <study> --list)")
    cpath = os.path.join(study, "paper", "claims.yaml")
    old = {}
    if os.path.exists(cpath):
        with open(cpath) as fh:
            old = yaml.safe_load(fh) or {}
    figures = []
    for m in _GRAPHICS.finditer(claims_mod.strip_tex_comments(text)):
        ref = m.group(1).replace("\\", "/")
        if "results/" in ref:
            rel = ref[ref.index("results/"):]
            if not os.path.splitext(rel)[1]:
                rel += ".png"
            if rel not in [f["file"] for f in figures]:
                figures.append({"id": f"shn-fig{len(figures) + 1}", "where": "figure",
                                "file": rel})
    doc = {
        "paper": old.get("paper") or os.path.basename(paper_rel),
        "manuscript": paper_rel,
        "other_numbers": old.get("other_numbers") or [],
        "claims": [c for c in old.get("claims") or [] if c.get("id") != "shn"] + ([{
            "id": "shn", "where": "generated from the \\shn macros in the manuscript",
            "text": "values the manuscript takes from the workflow",
            "values": [{"quoted": cat[k]["text"], "source": cat[k]["source"], "macro": k}
                       for k in used]}] if used else []),
        "figures": [f for f in old.get("figures") or []
                    if not str(f.get("id", "")).startswith("shn-fig")] + figures,
    }
    with open(cpath, "w") as fh:
        fh.write("# The `shn` claim and `shn-fig*` figures are generated by `shannon tex`; edit\n"
                 "# only other_numbers (numbers that are not results) and your own entries.\n")
        yaml.safe_dump(doc, fh, sort_keys=False, allow_unicode=True, width=110)
    check = claims_mod.check(cpath, study)
    pcheck = claims_mod.check_paper(paper, cpath, study)
    return {"values": len(cat), "used": len(used), "figures": len(figures),
            "claims_ok": check["ok"], "paper": pcheck}


def numbers_file_problem(study: str):
    """None if paper/shannon-numbers.tex is what the results generate, else why not."""
    path = os.path.join(study, "paper", NUMBERS)
    if not os.path.exists(path):
        return None
    try:
        want = numbers_tex(catalogue(study))
    except TexError as err:
        return str(err)
    with open(path) as fh:
        have = fh.read()
    if have == want:
        return None
    def defs(t):
        return dict(re.findall(r"detokenize\{([^{}]*)\}\\endcsname\{([^{}]*)\}", t))
    a, b = defs(have), defs(want)
    diff = [f"{k}: file says {a.get(k)}, results give {b.get(k)}"
            for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    return "; ".join(diff[:5]) or "the file differs from what `shannon tex` generates"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="shannon tex", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("study")
    p.add_argument("--paper", metavar="REL", help="manuscript inside the study, e.g. "
                   "paper/manuscript.tex: also generate claims.yaml and check it")
    p.add_argument("--list", action="store_true", help="print every key and value")
    a = p.parse_args(argv)
    study = os.path.abspath(a.study)
    try:
        if a.list:
            for k, v in sorted(catalogue(study).items()):
                print(f"{v['text']:>12s}  \\shn{{{k}}}")
            return 0
        if not a.paper:
            cat = write_numbers(study)
            print(f"wrote paper/{NUMBERS} with {len(cat)} values")
            return 0
        r = sync(study, a.paper)
    except TexError as err:
        print(f"shannon tex: {err}", file=sys.stderr)
        return 1
    pc = r["paper"]
    print(f"wrote paper/{NUMBERS} ({r['values']} values) and paper/claims.yaml "
          f"({r['used']} value(s), {r['figures']} figure(s) used by the manuscript)")
    if pc["unsupported"]:
        print("\nNumbers typed in the manuscript that are not \\shn values or spec inputs:\n  "
              + ", ".join(pc["unsupported"])
              + "\nUse \\shn{...} for results. For numbers that are not results, add to "
              "paper/claims.yaml:\n  other_numbers:\n"
              + "\n".join(f'    - {{value: "{n}", why: "..."}}' for n in pc["unsupported"][:6]))
    if pc["other_without_reason"]:
        print("\nother_numbers without a reason: " + ", ".join(pc["other_without_reason"]))
    if pc["claims_absent"]:
        print("\nClaimed values that do not appear in the manuscript: "
              + ", ".join(pc["claims_absent"]))
    if not r["claims_ok"]:
        print("\nA claim or figure is not supported by the results: "
              "python3 -m shannon claims <study>")
    ok = pc["ok"] and r["claims_ok"]
    print("\nmanuscript and claims agree" if ok else "\nNOT READY: fix the above and re-run")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
