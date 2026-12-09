# SPDX-License-Identifier: GPL-3.0-or-later
"""The core's own steps: compare (statistics), provenance, report. Tool-agnostic."""

from __future__ import annotations

import glob
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import re
import sys

import numpy as np

from .stats import Prediction, benjamini_hochberg, compatibility, goodness_of_fit



def _read(path):
    with open(path) as fh:
        return json.load(fh)


def _num(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else x


# ---------------------------------------------------------------------------
# compare
# ---------------------------------------------------------------------------

def compare(config: dict, results: str) -> dict:
    variants, ref = list(config["variants"]), config["reference"]
    rows, empty = [], []
    for setup, s in config["setups"].items():
        data = _read(os.path.join(results, "data", f"{setup}.json"))["measurements"]
        preds = {v: _read(os.path.join(results, "predictions", v, f"{setup}.json"))
                 ["measurements"] for v in variants}
        for m in s["measurements"]:
            name = m["name"]
            dv = np.asarray(data[name]["values"])
            dc = np.asarray(data[name]["covariance"])
            row = {"measurement": name, "setup": setup, "nbins": int(dv.size), "variants": {}}
            for v in variants:
                pr = preds[v].get(name, {"empty": True})
                if pr.get("empty"):
                    empty.append({"measurement": name, "variant": v,
                                  "reason": pr.get("may_be_empty", "")})
                    continue
                g = goodness_of_fit(Prediction.from_dict(pr), dv, dc)
                row["variants"][v] = {"chi2": g.chi2, "ndof": g.ndof,
                                      "chi2_ndof": _num(g.per_ndof), "p_data": _num(g.pvalue),
                                      "selected_events": pr.get("selected_events"),
                                      "conversion": pr.get("conversion"),
                                      "note": pr.get("note")}
            if ref in row["variants"]:
                rp = Prediction.from_dict(preds[ref][name])
                for v in variants:
                    if v != ref and v in row["variants"]:
                        c = compatibility(rp, Prediction.from_dict(preds[v][name]))
                        row["variants"][v]["delta_chi2"] = (row["variants"][v]["chi2"]
                                                            - row["variants"][ref]["chi2"])
                        row["variants"][v]["p_cmp"] = _num(c.pvalue)
            rows.append(row)
    for v in variants:
        if v == ref:
            continue
        idx = [i for i, r in enumerate(rows) if r["variants"].get(v, {}).get("p_cmp") is not None]
        for i, q in zip(idx, benjamini_hochberg([rows[i]["variants"][v]["p_cmp"] for i in idx])):
            rows[i]["variants"][v]["q_cmp"] = float(q)
    common = [r for r in rows if all(v in r["variants"] for v in variants)]
    totals = {}
    for v in variants:
        chi2 = sum(r["variants"][v]["chi2"] for r in common)
        totals[v] = {"chi2": chi2, "ndof": sum(r["variants"][v]["ndof"] for r in common),
                     "n_measurements": len(common),
                     "delta_chi2": chi2 - sum(r["variants"][ref]["chi2"] for r in common),
                     "n_better": None if v == ref else
                     sum(r["variants"][v]["chi2"] < r["variants"][ref]["chi2"] for r in common)}
    return {"study": config["study"], "generator": config["generator"]["plugin"],
            "analysis": config["analysis"]["plugin"], "reference": ref, "variants": variants,
            "ranking": sorted(variants, key=lambda v: totals[v]["chi2"]),
            "totals": totals, "measurements": rows, "empty": empty}


# ---------------------------------------------------------------------------
# provenance
# ---------------------------------------------------------------------------

def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _version(pkg):
    try:
        return importlib.metadata.version(pkg)
    except importlib.metadata.PackageNotFoundError:
        return None


def provenance(config: dict, study: str, snakemake_version=None) -> dict:
    lock = _read(os.path.join(study, "study.lock.json"))
    changed = [r for r, d in lock["files"].items()
               if os.path.exists(os.path.join(study, r)) and _sha(os.path.join(study, r)) != d]
    missing = [r for r in lock["files"] if not os.path.exists(os.path.join(study, r))]

    # Each role's image declares the commits it was built from (read by that role's
    # image_info step, inside that image); each must match what that role pins.
    images, mismatch, match = {}, [], True
    for role in ("generator", "analysis"):
        info_path = os.path.join(study, "results", "images", f"{role}.json")
        info = _read(info_path) if os.path.exists(info_path) else None
        images[role] = info
        pins = (config[role].get("sources") or {})
        if not pins:
            continue
        declared = (info or {}).get("sources")
        if declared is None:
            mismatch.append(f"{role} image declares no sources (/etc/shannon/sources.json); "
                            "cannot check which commits it holds")
            match = None if match is not False else False
            continue
        for name, src in pins.items():
            if declared.get(name) != src["commit"]:
                mismatch.append(f"{role} source {name}: spec {src['commit'][:12]} vs image "
                                f"{str(declared.get(name))[:12]}")
                match = False
    gens = {os.path.relpath(m, os.path.join(study, "results", "events")): _read(m)
            for m in sorted(glob.glob(os.path.join(study, "results", "events", "*",
                                                   "*.meta.json")))}
    return {"study": config["study"],
            "generator": {k: config["generator"].get(k) for k in ("plugin", "image")},
            "analysis": {k: config["analysis"].get(k) for k in ("plugin", "image")},
            "spec_sha256": lock.get("spec_sha256"), "framework": lock.get("framework"),
            "sources": lock.get("sources"),
            "inputs_match_lock": not changed and not missing,
            "inputs_changed": changed, "inputs_missing": missing,
            "images": images, "image_matches_sources": match,
            "image_source_mismatch": mismatch,
            "versions": {"core python": sys.version.split()[0], "platform": platform.platform(),
                         "snakemake (host)": snakemake_version,
                         **{p: _version(p) for p in ("numpy", "scipy", "pyyaml", "matplotlib")},
                         "generator": (images["generator"] or {}).get("versions"),
                         "analysis": (images["analysis"] or {}).get("versions")},
            "generations": gens}


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------

# Categorical slots in fixed order by variant position, plus a line style as second
# encoding (validated with the dataviz palette checker).
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6",
          "#e34948"]
STYLES = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1)), (0, (1, 1)), (0, (8, 2))]


def _safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name.strip("/"))


def _fmt(x, nd=2):
    if x is None:
        return "–"
    if isinstance(x, float) and x != 0 and abs(x) < 1e-3:
        return f"{x:.1e}"
    return f"{x:.{nd}f}"


def _plot(path, name, data, preds, variants):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dv = np.asarray(data["values"])
    de = np.sqrt(np.clip(np.diag(np.asarray(data["covariance"])), 0, None))
    edges = np.asarray(data["edges"]) if data.get("edges") and len(data["edges"]) == dv.size + 1 \
        else np.arange(dv.size + 1, dtype=float)
    mid = 0.5 * (edges[1:] + edges[:-1])
    fig, (ax, rx) = plt.subplots(2, 1, figsize=(6.4, 5.2), sharex=True,
                                 gridspec_kw={"height_ratios": [3, 1], "hspace": 0.06})
    for i, v in enumerate(variants):
        pr = preds.get(v)
        if not pr or pr.get("empty"):
            continue
        pv = np.asarray(pr["values"])
        pe = np.sqrt(np.clip(np.diag(np.asarray(pr["covariance"])), 0, None))
        kw = dict(color=COLORS[i % 8], linestyle=STYLES[i % 8], linewidth=2)
        ax.stairs(pv, edges, label=v, **kw)
        ax.stairs(pv + pe, edges, baseline=pv - pe, fill=True, color=COLORS[i % 8], alpha=0.15,
                  linewidth=0)
        rx.stairs(np.divide(pv, dv, out=np.full_like(pv, np.nan), where=dv != 0), edges,
                  baseline=None, **kw)
    ax.errorbar(mid, dv, yerr=de, fmt="o", ms=4, color="#222222", elinewidth=1, label="data",
                zorder=5)
    rx.errorbar(mid, np.ones_like(dv), yerr=np.divide(de, dv, out=np.zeros_like(de),
                                                       where=dv != 0),
                fmt="o", ms=3, color="#222222", elinewidth=1, zorder=5)
    rx.axhline(1.0, color="#888888", linewidth=0.8)
    for a in (ax, rx):
        a.grid(True, color="#e6e6e6", linewidth=0.6)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    ax.set_title(name, fontsize=10, loc="left")
    ax.set_ylabel(data.get("ylabel") or "prediction (published units)")
    rx.set_ylabel("MC / data")
    rx.set_xlabel(data.get("xlabel") or ("observable" if data.get("edges") else "bin"))
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def report(config: dict, results: str, out_md: str, plots: str) -> None:
    s = _read(os.path.join(results, "summary.json"))
    prov = _read(os.path.join(results, "provenance.json"))
    variants, ref = s["variants"], s["reference"]
    scan = config.get("scan")
    if scan:  # tables and plots: explicit variants plus the best scan point
        pts = set(scan["points"])
        best = min((v for v in variants if v in pts), key=lambda v: s["totals"][v]["chi2"])
        variants = [v for v in variants if v not in pts or v == best]
        if ref not in variants:
            variants.insert(0, ref)
    os.makedirs(plots, exist_ok=True)
    L = [f"# Study: {config['study']}", "",
         f"Generator: **{config['generator']['plugin']}** in "
         f"`{config['generator'].get('image') or 'no image'}`  ",
         f"Analysis: **{config['analysis']['plugin']}** in "
         f"`{config['analysis'].get('image') or 'no image'}`", ""]
    if config["generator"]["plugin"].startswith("synthetic"):
        L += ["> **SYNTHETIC PLUGIN.** Events and data are Gaussian stand-ins that exercise "
              "the workflow; these numbers say nothing about physics.", ""]
    if not prov["inputs_match_lock"]:
        L += ["> **Inputs were edited after rendering** ("
              f"{', '.join(prov['inputs_changed'] + prov['inputs_missing'])}); these results "
              "no longer follow from `spec.yaml` alone.", ""]
    if prov.get("image_source_mismatch"):
        L += ["> **Image/source mismatch:** " + "; ".join(prov["image_source_mismatch"]), ""]
    if config.get("question"):
        L += ["## Question", "", config["question"], ""]
    L += ["## Variants", ""]
    if scan:
        L.append(f"- **scan**: {len(scan['points'])} points over "
                 f"{', '.join(scan['parameters'])}; best scan point `{best}` "
                 f"({config['variants'][best]['description']}). All points are in "
                 "`summary.json`.")
    for v, vc in config["variants"].items():
        if scan and v in scan["points"]:
            continue
        params = {k: x for k, x in vc.items() if k not in ("name", "description")}
        what = ", ".join(f"`{k}` = `{json.dumps(x)}`" for k, x in params.items())
        desc = f" — {vc['description']}" if vc.get("description") else ""
        L.append(f"- **{v}**{' (reference)' if v == ref else ''}{desc}"
                 f"{': ' + what if what else ('' if desc else ': as shipped')}")
    t = {v: x for v, x in s["totals"].items() if v in variants}
    L += ["", "## Summary", "",
          f"Totals over the {t[ref]['n_measurements']} measurement(s) every variant predicted, "
          "ranked by total χ² (lower is better).", "",
          "| rank | variant | Σχ² | Σndof | Σχ²/ndof | Δχ² vs ref | better in |",
          "|---:|---|---:|---:|---:|---:|---:|"]
    for i, v in enumerate([v for v in s["ranking"] if v in variants], 1):
        tv = t[v]
        L.append(f"| {i} | {v} | {_fmt(tv['chi2'], 1)} | {tv['ndof']} | "
                 f"{_fmt(tv['chi2'] / tv['ndof'] if tv['ndof'] else None)} | "
                 f"{'–' if v == ref else _fmt(tv['delta_chi2'], 1)} | "
                 f"{'–' if v == ref else str(tv['n_better']) + '/' + str(tv['n_measurements'])} |")
    L += ["", "Σχ² treats measurements as independent; samples from one data release are "
          "correlated, so read it as a ranking, not a goodness-of-fit test.", "",
          "## Measurements", "",
          "χ²/ndof to data (data ⊕ MC covariance). `q`: Benjamini–Hochberg-corrected p-value "
          "that the variant's prediction equals the reference's (q < 0.05: the variant changes "
          "this observable beyond MC noise).", "",
          "| measurement | nbins | " + " | ".join(variants) + " | "
          + " | ".join(f"q({v})" for v in variants if v != ref) + " |",
          "|" + "---|" * (2 + 2 * len(variants) - 1)]
    notes, cache = {}, {}
    for row in s["measurements"]:
        name, setup = row["measurement"], row["setup"]
        if setup not in cache:
            cache[setup] = (_read(os.path.join(results, "data", f"{setup}.json"))["measurements"],
                            {v: _read(os.path.join(results, "predictions", v, f"{setup}.json"))
                             ["measurements"] for v in variants})
        data, preds = cache[setup]
        marks = []
        for text in [data[name].get("note")] + [vr.get("note") for vr in row["variants"].values()]:
            if text:
                notes.setdefault(text, len(notes) + 1)
                marks.append(notes[text])
        mark = " " + ",".join(f"[{n}]" for n in sorted(set(marks))) if marks else ""
        fname = _safe(name) + ".png"
        cells = [_fmt(row["variants"][v]["chi2_ndof"]) if v in row["variants"] else "empty"
                 for v in variants]
        qs = [_fmt(row["variants"].get(v, {}).get("q_cmp"), 3) for v in variants if v != ref]
        L.append(f"| [{name}](plots/{fname}){mark} | {row['nbins']} | " + " | ".join(cells)
                 + " | " + " | ".join(qs) + " |")
        _plot(os.path.join(plots, fname), name, data[name],
              {v: preds[v].get(name) for v in variants}, variants)
    L.append("")
    if notes:
        L += ["### Notes", ""] + [f"[{n}] {text}" for text, n in notes.items()] + [""]
    if s["empty"]:
        L += ["### No events selected", ""] + [
            f"- {e['measurement']} ({e['variant']})"
            f"{': expected — ' + e['reason'] if e['reason'] else ''}" for e in s["empty"]] + [""]
    inf_path = os.path.join(results, "inference.json")
    if os.path.exists(inf_path):
        from . import inference
        inf = _read(inf_path)
        if inf.get("parameters"):
            inference.plot(inf, os.path.join(plots, "inference.png"))
        L += inference.markdown(inf)
    v = prov["versions"]
    fw = prov.get("framework") or {}
    L += ["## Provenance", "",
          f"- spec sha256: `{prov['spec_sha256']}`",
          f"- framework (shannon): `{fw.get('repo_sha')}`"
          f"{' (uncommitted changes)' if fw.get('dirty') else ''}",
          *[f"- source {k}: `{x['repo']}` @ `{x['commit']}`"
            f"{' (uncommitted changes)' if x.get('dirty') else ''}"
            for role in ("generator", "analysis")
            for k, x in ((prov.get("sources") or {}).get(role) or {}).items()],
          f"- images: generator `{config['generator'].get('image') or 'none'}`, analysis "
          f"`{config['analysis'].get('image') or 'none'}`"
          + ("" if prov.get("image_matches_sources") in (None, True)
             else " — **not built from the pinned sources**"),
          f"- inputs match `study.lock.json`: **{'yes' if prov['inputs_match_lock'] else 'NO'}**",
          f"- python {v['core python']}, numpy {v['numpy']}, scipy {v['scipy']}, snakemake "
          f"{v['snakemake (host)']}",
          f"- generator {json.dumps(v['generator'])}; analysis {json.dumps(v['analysis'])}", "",
          "## Reproduce", "", "From this directory, no AI involved:", "", "```bash",
          "snakemake --cores 4", "```", ""]
    with open(out_md, "w") as fh:
        fh.write("\n".join(L))
