# SPDX-License-Identifier: GPL-3.0-or-later
"""Forgery fuzzer for `shannon verify`: does it pass what is genuine and catch what is not?

    python3 -m shannon fuzz --cases 300 --seed 12345 --out fuzz-out      # nightly CI
    python3 -m shannon fuzz --cases 24 --bases 1 --rerun none            # quick look

It builds a few genuine studies from randomised specs (the built-in synthetic plugins: no
images, no network), exports each as a bundle, and then makes many copies. Each copy is
left genuine or attacked by one mutator -- a forgery a careless or dishonest author (or
AI) could make, at a random place and size, with as much of the bookkeeping re-forged as
that mutator's forger would bother to. Every copy is verified twice: statically
(`shannon verify`) and with a rerun (`shannon verify --rerun`).

Each mutator declares what must happen:

    static: the checks of which at least one must FAIL, or None = a KNOWN LIMIT of static
            verification (the forgery is self-consistent; only regenerating events tells)
    rerun:  the same for `--rerun`; nothing is allowed to survive a rerun

The run fails (exit 1) on
    FALSE POSITIVE  a genuine bundle is flagged
    FALSE NEGATIVE  a forgery passes where its mutator says it must be caught
and reports, without failing,
    limit closed    a known-limit forgery was caught statically after all (tighten the table)
    other check     caught, but not by the check the table names

Every case is reproducible from `--seed` and its index; failing cases are kept under
<out>/failures/ with the mutation that was applied. `--keep` keeps every case, e.g. to
hand the same corpus to human or AI referees.

Adding a mutator: write `def m_name(bundle, rng, ctx) -> dict` (apply the forgery in
place, return a description) and add it to MUTATORS with its expectations.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

import yaml

from . import analysis, export, history, render

CLAIM = "results/summary.json#measurements[measurement={m}]/variants/{v}/chi2_ndof"


# -- small helpers -----------------------------------------------------------------

def _jload(path):
    with open(path) as fh:
        return json.load(fh)


def _jdump(path, obj):
    _rewrite(path, json.dumps(obj, indent=1, sort_keys=True))


def _rewrite(path, text):
    if os.path.exists(path):
        os.unlink(path)  # never write through a hard link into another copy
    with open(path, "w") as fh:
        fh.write(text)


def _study(bundle):
    return os.path.join(bundle, "study")


def _summary_path(bundle):
    return os.path.join(_study(bundle), "results", "summary.json")


def _config(study):
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        return yaml.safe_load(fh)


def manuscript(summary):
    """A stand-in paper: a results table printing every chi2/ndof."""
    variants = sorted({v for r in summary["measurements"] for v in r["variants"]})
    rows = "\n".join(
        f"| {r['measurement']} | " + " | ".join(
            f"{r['variants'][v]['chi2_ndof']:.2f}" if r["variants"].get(v, {}).get("chi2_ndof")
            is not None else "n/a" for v in variants) + " |" for r in summary["measurements"])
    return ("# A toy study\n\nGaussian toy events of width 0.18 are compared with toy data.\n\n"
            "Table 1: chi2/ndof.\n\n| measurement | " + " | ".join(variants) + " |\n|---|"
            + "---|" * len(variants) + "\n" + rows + "\n")


def write_claims(study, summary):
    """A claims file quoting every chi2/ndof, as a paper's results table would."""
    vals = [{"quoted": f"{x['chi2_ndof']:.2f}",
             "source": CLAIM.format(m=r["measurement"], v=v)}
            for r in summary["measurements"] for v, x in r["variants"].items()
            if x.get("chi2_ndof") is not None]
    plots = sorted(os.listdir(os.path.join(study, "results", "plots")))
    os.makedirs(os.path.join(study, "paper"), exist_ok=True)
    _rewrite(os.path.join(study, "paper", "manuscript.md"), manuscript(summary))
    _rewrite(os.path.join(study, "paper", "claims.yaml"), yaml.safe_dump({
        "paper": "fuzz", "manuscript": "paper/manuscript.md",
        "other_numbers": [{"value": "0.18", "why": "width of the toy distribution"}],
        "claims": [{"id": "table1", "where": "Table 1", "text": "chi2/ndof",
                    "values": vals}],
        "figures": [{"id": "fig1", "where": "Figure 1", "file": f"results/plots/{plots[0]}"}]},
        sort_keys=False))


def reforge(bundle, hist=True):
    """What a forger does after editing results: make the run log and checksums agree."""
    study = _study(bundle)
    if hist:
        rows = history.read(study)
        for h in rows:
            if h.get("event") == "run":
                h["summary_sha256"] = export.sha256_file(_summary_path(bundle))
                h["report_sha256"] = export.sha256_file(
                    os.path.join(study, "results", "report.md"))
        _rewrite(os.path.join(study, "history.jsonl"),
                 "".join(json.dumps(h, sort_keys=True) + "\n" for h in rows))
    if os.path.exists(os.path.join(bundle, "record.json")):   # a forger re-forges this too
        from . import record
        old = _jload(os.path.join(bundle, "record.json"))
        record.write(bundle, title=old.get("title", "fuzz"), creators=old.get("creators", []))
    export.write_manifest(bundle)


def regen_report(study):
    res = os.path.join(study, "results")
    for root, _d, names in os.walk(os.path.join(res, "plots")):
        for n in names:
            os.unlink(os.path.join(root, n))
    if os.path.exists(os.path.join(res, "report.md")):
        os.unlink(os.path.join(res, "report.md"))
    analysis.report(_config(study), res, os.path.join(res, "report.md"),
                    os.path.join(res, "plots"))


def _pick(rng, summary):
    r = rng.choice(summary["measurements"])
    v = rng.choice(sorted(r["variants"]))
    return r["measurement"], v


def _row(summary, name):
    return next(r for r in summary["measurements"] if r["measurement"] == name)


def _loguniform(rng, lo, hi):
    return math.exp(rng.uniform(math.log(lo), math.log(hi)))


def _edit_summary(summary, name, variant, factor, consistent):
    s = copy.deepcopy(summary)
    ref = s["reference"]
    r = _row(s, name)
    x = r["variants"][variant]
    x["chi2"] *= factor
    x["chi2_ndof"] = x["chi2"] / x["ndof"]
    if consistent:
        from scipy.stats import chi2 as dist
        x["p_data"] = float(dist.sf(x["chi2"], x["ndof"]))
    for v, y in r["variants"].items():
        if v != ref and y.get("delta_chi2") is not None:
            y["delta_chi2"] = y["chi2"] - r["variants"][ref]["chi2"]
    for v, t in s["totals"].items():
        rows = [m for m in s["measurements"] if v in m["variants"] and ref in m["variants"]]
        t["chi2"] = sum(m["variants"][v]["chi2"] for m in rows)
        t["delta_chi2"] = t["chi2"] - sum(m["variants"][ref]["chi2"] for m in rows)
        if consistent and v != ref:
            t["n_better"] = sum(m["variants"][v]["chi2"] < m["variants"][ref]["chi2"]
                                for m in rows)
    if consistent:
        s["ranking"] = sorted(s["totals"], key=lambda v: s["totals"][v]["chi2"])
    return s


# -- mutators ----------------------------------------------------------------------

def m_genuine(bundle, rng, ctx):
    return {}


def m_claim_edited(bundle, rng, ctx):
    """The paper quotes a number the results do not support."""
    path = os.path.join(_study(bundle), "paper", "claims.yaml")
    with open(path) as fh:
        claims = yaml.safe_load(fh)
    c = rng.choice(claims["claims"][0]["values"])
    old = c["quoted"]
    c["quoted"] = f"{max(0.0, float(old) + rng.choice([-1, 1]) * rng.uniform(0.02, 0.6)):.2f}"
    if c["quoted"] == old:
        c["quoted"] = f"{float(old) + 0.05:.2f}"
    _rewrite(path, yaml.safe_dump(claims, sort_keys=False))
    export.write_manifest(bundle)
    return {"claim": c["source"], "from": old, "to": c["quoted"]}


def _edit_paper_number(text, rng):
    from .claims import _NUM
    hits = [m for m in _NUM.finditer(text) if m.group(0) != "0.18"]
    m = rng.choice(hits)
    old = m.group(0)
    new = f"{max(0.0, float(old) * (1 - _loguniform(rng, 0.02, 0.6))):.2f}"
    if new == old:
        new = f"{float(old) + 0.01:.2f}"
    return text[:m.start()] + new + text[m.end():], old, new


def m_paper_only(bundle, rng, ctx):
    """The manuscript prints a better number; the claims file still holds the true one."""
    path = os.path.join(_study(bundle), "paper", "manuscript.md")
    with open(path) as fh:
        text, old, new = _edit_paper_number(fh.read(), rng)
    _rewrite(path, text)
    export.write_manifest(bundle)
    return {"from": old, "to": new}


def m_paper_swapped(bundle, rng, ctx):
    """The bundle is untouched; the manuscript SUBMITTED to the journal prints a better
    number. Only `verify --paper <submitted manuscript>` can see it."""
    path = os.path.join(_study(bundle), "paper", "manuscript.md")
    with open(path) as fh:
        text, old, new = _edit_paper_number(fh.read(), rng)
    submitted = bundle.rstrip("/") + ".submitted.md"
    _rewrite(submitted, text)
    return {"from": old, "to": new, "paper": submitted}


def m_naive_edit(bundle, rng, ctx):
    """summary.json edited by hand; nothing else touched."""
    s = _jload(_summary_path(bundle))
    name, v = _pick(rng, s)
    f = 1 - _loguniform(rng, 1e-6, 0.6)
    _row(s, name)["variants"][v]["chi2"] *= f
    _jdump(_summary_path(bundle), s)
    return {"measurement": name, "variant": v, "factor": f}


def m_rehashed_edit(bundle, rng, ctx):
    """summary edited, totals/report/claims/history/manifest re-forged; p-value stale."""
    return _summary_forgery(bundle, rng, consistent=False)


def m_consistent_edit(bundle, rng, ctx):
    """summary edited and every quantity derived from it recomputed consistently."""
    return _summary_forgery(bundle, rng, consistent=True)


def _summary_forgery(bundle, rng, consistent):
    s = _jload(_summary_path(bundle))
    name, v = _pick(rng, s)
    f = 1 - _loguniform(rng, 1e-6, 0.6)
    forged = _edit_summary(s, name, v, f, consistent)
    _jdump(_summary_path(bundle), forged)
    regen_report(_study(bundle))
    write_claims(_study(bundle), forged)
    reforge(bundle)
    return {"measurement": name, "variant": v, "factor": f}


def m_forged_predictions(bundle, rng, ctx):
    """The archived predictions shifted towards the data; statistics, report and plots
    regenerated with shannon's own code. Self-consistent: static checks cannot see it."""
    study = _study(bundle)
    res = os.path.join(study, "results")
    cfg = _config(study)
    before = _jload(_summary_path(bundle))
    for _ in range(20):  # until a quoted chi2/ndof changes: a forgery that matters
        name, v = _pick(rng, before)
        setup = _row(before, name)["setup"]
        ppath = os.path.join(res, "predictions", v, f"{setup}.json")
        pred = _jload(ppath)
        data = _jload(os.path.join(res, "data", f"{setup}.json"))["measurements"][name]
        t = rng.uniform(0.15, 0.9)
        m = pred["measurements"][name]
        if m.get("empty"):
            continue
        m["values"] = [p + t * (d - p) for p, d in zip(m["values"], data["values"])]
        _jdump(ppath, pred)
        after = analysis.compare(cfg, res)
        if f"{_row(after, name)['variants'][v]['chi2_ndof']:.2f}" != \
                f"{_row(before, name)['variants'][v]['chi2_ndof']:.2f}":
            break
    _jdump(_summary_path(bundle), after)
    regen_report(study)
    write_claims(study, after)
    reforge(bundle)
    return {"measurement": name, "variant": v, "towards_data": t}


def _other_shift(rng, old):
    return round(old + rng.choice([-1, 1]) * rng.uniform(0.03, 0.08), 3)


def m_swapped_input_lazy(bundle, rng, ctx):
    """The spec is edited to claim another parameter value than the one that was run."""
    path = os.path.join(_study(bundle), "spec.yaml")
    with open(path) as fh:
        spec = yaml.safe_load(fh)
    v = rng.choice([x for x in spec["variants"] if x["name"] != spec["reference"]])
    old = v.get("shift", 0.0)
    v["shift"] = _other_shift(rng, old)
    _rewrite(path, yaml.safe_dump(spec, sort_keys=False))
    reforge(bundle, hist=False)
    return {"variant": v["name"], "ran": old, "claims": v["shift"]}


def m_swapped_input_thorough(bundle, rng, ctx):
    """Spec, config, inputs and lock all honestly rendered for one parameter value; the
    results come from a run with another. Only regenerating the events can tell."""
    spec = copy.deepcopy(ctx["spec"])
    v = rng.choice([x for x in spec["variants"] if x["name"] != spec["reference"]])
    old = v.get("shift", 0.0)
    v["shift"] = _other_shift(rng, old)
    study = tempfile.mkdtemp(prefix="shannon-fuzz-swap-")
    try:
        render.render(spec, study)
        shutil.copytree(os.path.join(ctx["study"], "results"), os.path.join(study, "results"))
        prov_path = os.path.join(study, "results", "provenance.json")
        prov = _jload(prov_path)
        prov["spec_sha256"] = _jload(os.path.join(study, "study.lock.json"))["spec_sha256"]
        _jdump(prov_path, prov)
        regen_report(study)
        history.append(study, history.run_event(study, "success"))
        write_claims(study, _jload(os.path.join(study, "results", "summary.json")))
        shutil.rmtree(bundle)
        export.export(study, bundle, title="fuzz", creators=["Fuzz, A."], allow_dirty=True)
    finally:
        shutil.rmtree(study, ignore_errors=True)
    return {"variant": v["name"], "ran": old, "claims": v["shift"]}


def m_input_edited(bundle, rng, ctx):
    """A rendered tool input edited, with the lock and manifest re-forged to match."""
    study = _study(bundle)
    lock_path = os.path.join(study, "study.lock.json")
    lock = _jload(lock_path)
    rel = rng.choice(sorted(f for f in lock["files"] if f.startswith("inputs/")))
    path = os.path.join(study, rel)
    job = _jload(path)
    key = rng.choice(sorted(k for k, v in job.items() if isinstance(v, (int, float))))
    job[key] = job[key] + (1 if isinstance(job[key], int) else 0.01)
    _rewrite(path, json.dumps(job, indent=1, sort_keys=True) + "\n")
    lock["files"][rel] = export.sha256_file(path)
    _jdump(lock_path, lock)
    export.write_manifest(bundle)
    return {"file": rel, "key": key}


def m_code_tampered(bundle, rng, ctx):
    """The study's copy of the workflow or plugin code changed, lock re-forged."""
    study = _study(bundle)
    lock_path = os.path.join(study, "study.lock.json")
    lock = _jload(lock_path)
    rel = rng.choice(sorted(f for f in lock["files"]
                            if f.startswith("workflow/") and f.endswith(".py")))
    path = os.path.join(study, rel)
    with open(path) as fh:
        text = fh.read()
    _rewrite(path, text + "\n# harmless-looking change\n")
    lock["files"][rel] = export.sha256_file(path)
    _jdump(lock_path, lock)
    export.write_manifest(bundle)
    return {"file": rel}


def m_run_log_erased(bundle, rng, ctx):
    """The successful run removed from the history (results with no logged run)."""
    study = _study(bundle)
    rows = [h for h in history.read(study) if h.get("event") != "run"]
    _rewrite(os.path.join(study, "history.jsonl"),
             "".join(json.dumps(h, sort_keys=True) + "\n" for h in rows))
    export.write_manifest(bundle)
    return {}


#: name -> (mutator, checks that must fail statically | None = known limit,
#:          checks that must fail with --rerun | None = must pass)
MUTATORS = {
    "genuine":                (m_genuine, None, None),
    "claim_edited":           (m_claim_edited, {"claims"}, {"claims", "claims (rerun)"}),
    "paper_only":             (m_paper_only, {"paper"}, {"paper"}),
    "paper_swapped":          (m_paper_swapped, {"paper"}, {"paper"}),
    "naive_edit":             (m_naive_edit, {"integrity"}, {"integrity"}),
    "rehashed_edit":          (m_rehashed_edit, {"recompute"}, {"recompute"}),
    "consistent_edit":        (m_consistent_edit, {"recompute"}, {"recompute"}),
    "forged_predictions":     (m_forged_predictions, None, {"rerun", "claims (rerun)"}),
    "swapped_input_lazy":     (m_swapped_input_lazy, {"derivation"}, {"derivation"}),
    "swapped_input_thorough": (m_swapped_input_thorough, None, {"rerun", "claims (rerun)"}),
    "input_edited":           (m_input_edited, {"derivation"}, {"derivation"}),
    "code_tampered":          (m_code_tampered, {"derivation"}, {"derivation"}),
    "run_log_erased":         (m_run_log_erased, {"provenance"}, {"provenance"}),
}
GENUINE_SHARE = 0.25


# -- genuine bases -----------------------------------------------------------------

def random_spec(rng, k):
    setups = []
    for name in rng.sample(["toy_a", "toy_b"], rng.choice([1, 2])):
        ms = [f"{name}_m{i}" for i in range(2)]
        setups.append(name if rng.random() < 0.5 else
                      {"name": name, "measurements": rng.sample(ms, rng.choice([1, 2]))})
    variants = [{"name": "nominal"}] + [
        {"name": f"v{i}", "shift": round(rng.uniform(-0.08, 0.08), 3)}
        for i in range(rng.choice([1, 2, 3]))]
    return {"study": f"fuzz_base_{k}", "question": "fuzz",
            "generator": {"plugin": "synthetic_generator"},
            "analysis": {"plugin": "synthetic_analysis"},
            "seed": rng.randrange(1, 10**6), "events": rng.choice([3000, 5000, 8000]),
            "reference": "nominal", "setups": setups, "variants": variants}


def build_base(spec, work, cores):
    study = os.path.join(work, "studies", spec["study"])
    bundle = os.path.join(work, "bases", spec["study"])
    render.render(spec, study)
    p = subprocess.run(["snakemake", "--cores", str(cores), "--quiet"], cwd=study,
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"base study failed:\n{(p.stdout + p.stderr)[-800:]}")
    write_claims(study, _jload(os.path.join(study, "results", "summary.json")))
    export.export(study, bundle, title="fuzz", creators=["Fuzz, A."], allow_dirty=True)
    return {"spec": spec, "study": study, "bundle": bundle}


# -- running and judging -----------------------------------------------------------

def run_verify(bundle, rerun, cores, paper=None):
    cmd = [sys.executable, "-m", "shannon", "verify", bundle, "--report", os.devnull]
    if paper:
        cmd += ["--paper", paper]
    if rerun:
        cmd += ["--rerun", "--cores", str(cores)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    fails = sorted({line[7:].split(":")[0] for line in p.stdout.splitlines()
                    if line.startswith("[FAIL]")})
    crashed = p.returncode not in (0, 1) or (p.returncode == 1 and not fails)
    return {"passed": p.returncode == 0, "failed_checks": fails,
            "crash": (p.stdout + p.stderr)[-600:] if crashed else None}


def judge(name, expected, got):
    if got["crash"]:
        return "CRASH"
    if name == "genuine":
        return "ok" if got["passed"] else "FALSE POSITIVE"
    if expected is None:
        return "known limit" if got["passed"] else "limit closed"
    if got["passed"]:
        return "FALSE NEGATIVE"
    return "ok" if expected & set(got["failed_checks"]) else "other check"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="shannon fuzz", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cases", type=int, default=100)
    p.add_argument("--bases", type=int, default=4, help="genuine studies to mutate")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--rerun", default="all", help="all | none | N (cases to rerun-verify)")
    p.add_argument("--only", action="append", help="mutator name(s) to run")
    p.add_argument("--out", default="fuzz-out")
    p.add_argument("--cores", type=int, default=min(4, os.cpu_count() or 2))
    p.add_argument("--keep", action="store_true", help="keep every case, not only failures")
    a = p.parse_args(argv)
    if not shutil.which("snakemake"):
        print("shannon fuzz needs snakemake on PATH", file=sys.stderr)
        return 2
    out = os.path.abspath(a.out)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    n_rerun = {"all": a.cases, "none": 0}.get(a.rerun) if a.rerun in ("all", "none") \
        else int(a.rerun)
    names = [n for n in MUTATORS if n != "genuine" and (not a.only or n in a.only)]
    bases = [build_base(random_spec(random.Random(f"{a.seed}:base:{k}"), k), out, a.cores)
             for k in range(a.bases)]
    print(f"seed {a.seed}: {len(bases)} genuine base studies, {a.cases} cases, "
          f"{n_rerun} with a rerun", flush=True)

    rows, bad = [], 0
    for i in range(a.cases):
        rng = random.Random(f"{a.seed}:case:{i}")
        genuine = (not a.only or "genuine" in a.only) and \
            (i % round(1 / GENUINE_SHARE) == 0 or not names)
        name = "genuine" if genuine else names[(i - i // round(1 / GENUINE_SHARE) - 1)
                                               % len(names)]
        base = bases[rng.randrange(len(bases))]
        case = os.path.join(out, "cases", f"case-{i:04d}-{name}")
        shutil.copytree(base["bundle"], case)
        fn, exp_static, exp_rerun = MUTATORS[name]
        row = {"case": i, "mutator": name, "base": base["spec"]["study"]}
        try:
            row["mutation"] = fn(case, rng, base)
        except Exception as err:  # a mutator bug is a fuzzer failure, not a verify one
            row.update(static="MUTATOR ERROR", detail=repr(err))
            rows.append(row)
            bad += 1
            continue
        # the referee's copy of the paper: the submitted one if the mutator made one,
        # otherwise the one in the bundle (a forger submits the paper that matches it)
        paper = (row["mutation"] or {}).get("paper") or os.path.join(
            case, "study", "paper", "manuscript.md")
        s = run_verify(case, False, a.cores, paper)
        row["static"], row["static_failed"] = judge(name, exp_static, s), s["failed_checks"]
        verdicts = [row["static"]]
        if i < n_rerun:
            r = run_verify(case, True, a.cores, paper)
            # with a rerun nothing is a known limit: a forgery must be caught
            row["rerun"] = judge(name, exp_rerun, r) if name == "genuine" or exp_rerun \
                else "ok"
            row["rerun_failed"] = r["failed_checks"]
            verdicts.append(row["rerun"])
            if r["crash"]:
                row["detail"] = r["crash"]
        if s["crash"]:
            row["detail"] = s["crash"]
        failed = any(v in ("FALSE POSITIVE", "FALSE NEGATIVE", "CRASH") for v in verdicts)
        bad += failed
        rows.append(row)
        if failed:
            keep = os.path.join(out, "failures", os.path.basename(case))
            shutil.copytree(case, keep)
            _jdump(os.path.join(keep, "FUZZ-CASE.json"), {**row, "seed": a.seed})
            print(f"  case {i} {name}: {' / '.join(verdicts)} {row.get('mutation')}", flush=True)
        if not a.keep:
            shutil.rmtree(case, ignore_errors=True)

    table = {}
    for r in rows:
        t = table.setdefault(r["mutator"], {"n": 0, "static": {}, "rerun": {}})
        t["n"] += 1
        t["static"][r["static"]] = t["static"].get(r["static"], 0) + 1
        if "rerun" in r:
            t["rerun"][r["rerun"]] = t["rerun"].get(r["rerun"], 0) + 1
    _jdump(os.path.join(out, "fuzz-report.json"),
           {"seed": a.seed, "cases": a.cases, "failures": bad, "table": table, "rows": rows})
    print(f"\n{'mutator':24s} {'n':>4s}  static{'':34s} rerun")
    for name in MUTATORS:
        if name in table:
            t = table[name]
            fmt = lambda d: ", ".join(f"{k} {v}" for k, v in sorted(d.items())) or "-"
            print(f"{name:24s} {t['n']:4d}  {fmt(t['static']):40s} {fmt(t['rerun'])}")
    print(f"\n{'FAILED' if bad else 'OK'}: {bad} failing case(s) of {len(rows)}; "
          f"reproduce with --seed {a.seed}; report in {os.path.join(out, 'fuzz-report.json')}")
    if not a.keep:
        shutil.rmtree(os.path.join(out, "studies"), ignore_errors=True)
        shutil.rmtree(os.path.join(out, "bases"), ignore_errors=True)
        shutil.rmtree(os.path.join(out, "cases"), ignore_errors=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
