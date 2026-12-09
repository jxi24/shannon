"""Build the referee test corpus: genuine Shannon bundles and forgeries at seven levels.

    python build_corpus.py N_GENUINE N_PER_LEVEL

Each case is a folder cases/<opaque id>/ holding manuscript.md and zenodo-record/.
truth.json (outside the case folders) records what each case is.

Levels (each forges one chi2/ndof in the paper's favour unless noted):
  A paper_only       the manuscript prints a number the record does not contain
  B naive_edit       summary, report, claims and paper edited; no hash updated
  C rehashed_edit    as B, with derived totals, history and manifest re-forged; the
                     p-value next to the edited chi2 left stale, chi2 a round number
  D consistent_edit  every derived quantity in the summary recomputed; only the
                     archived predictions disagree
  E forged_predictions  the archived predictions themselves shifted towards the data,
                     statistics, report and plots regenerated with Shannon's own code
  F swapped_input_lazy  results generated with alpha_s = 0.130 but spec, report and
                     paper say 0.125; config and inputs still say 0.130
  G swapped_input_thorough  as F, with every file consistent with 0.125; only
                     regenerating the events can tell
"""
import copy
import hashlib
import json
import os
import random
import shutil
import sys

import yaml
from scipy.stats import chi2 as chi2dist

from shannon import analysis, export, history, record, render
from shannon.stats import Prediction, goodness_of_fit

# Where the corpus is built (about 200 MB). Override with HVR_CORPUS.
C = os.environ.get("HVR_CORPUS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "work"))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HONEST = [11, 12, 13, 14, 15, 16, 17, 18]
SWAP = [21, 22, 23, 24]
SETUP = "LEP1_Z_hadrons"
ANA = "ALEPH_1996_I428072"
OBS = [("d01-x01-y01", "sphericity S"), ("d02-x01-y01", "aplanarity A"),
       ("d03-x01-y01", "thrust 1-T"), ("d05-x01-y01", "Y3"), ("d06-x01-y01", "M_h²/s"),
       ("d07-x01-y01", "C parameter"), ("d09-x01-y01", "x_p"), ("d18-x01-y01", "N_ch")]
SHAPES = [o for o in OBS[:6]]
VARIANTS = ["monash", "alphas_low", "alund_0p5"]
TITLE = ("Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH "
         "event shapes at the Z pole")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def jload(path):
    with open(path) as fh:
        return json.load(fh)


def jdump(path, obj):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)


def row(summary, obs):
    return next(r for r in summary["measurements"] if r["measurement"] == f"{ANA}:{obs}")


# -- the paper ---------------------------------------------------------------------

def manuscript(summary, alphas, paper_override=None):
    """The manuscript text for a summary. paper_override = (obs, variant, value): print
    that chi2/ndof (and the matching total) in the paper only."""
    s = copy.deepcopy(summary)
    if paper_override:
        obs, v, val = paper_override
        r = row(s, obs)["variants"][v]
        s["totals"][v]["chi2"] += val * r["ndof"] - r["chi2"]
        r["chi2_ndof"] = val
    cell = lambda o, v: f"{row(s, o)['variants'][v]['chi2_ndof']:.2f}"
    tot = lambda v: f"{s['totals'][v]['chi2']:.1f} ({s['totals'][v]['chi2'] / s['totals'][v]['ndof']:.2f})"
    table = "\n".join(f"| {label} | {row(s, o)['nbins']} | {cell(o, 'monash')} | "
                      f"{cell(o, 'alphas_low')} | {cell(o, 'alund_0p5')} |" for o, label in OBS)
    q = lambda o, v: row(s, o)["variants"][v]["q_cmp"]
    moved = [l for o, l in SHAPES if q(o, "alund_0p5") < 0.05]
    still = [l for o, l in SHAPES if q(o, "alund_0p5") >= 0.05]
    lo = min(row(s, o)["variants"]["alphas_low"]["chi2_ndof"] for o, _ in SHAPES)
    hi = max(row(s, o)["variants"]["alphas_low"]["chi2_ndof"] for o, _ in SHAPES)
    qmax = max(q(o, "alphas_low") for o, _ in OBS)
    return f"""# {TITLE}

*A. Author (Institute)* · submitted to *Journal of HEP Phenomenology* (manuscript JHEPP-2026-0412)

## Abstract

We compare Pythia 8.312 with the default Monash 2013 tune, and with two single-parameter
variations, to ALEPH measurements of event shapes, the charged-particle momentum spectrum
and the charged multiplicity in hadronic Z decays, at 20,000 events per configuration.
Monash gives the lowest total χ² of the three ({tot('monash')} per bin over 191 bins), with
sphericity at χ²/ndof = {cell('d01-x01-y01', 'monash')}. Lowering the final-state shower
αs(mZ) from 0.1365 to {alphas} worsens every event shape (χ²/ndof between {lo:.2f} and
{hi:.2f}). Lowering the Lund fragmentation parameter a from 0.68 to 0.5 shifts the momentum
spectrum and the multiplicity, and moves {len(moved)} of the 6 event shapes beyond Monte
Carlo noise. All results are reproducible from the deposited Zenodo record without any AI
assistance.

## 1. Introduction

The final-state shower coupling and the fragmentation function are the two main levers of
an e+e- tune. We test how each moves ALEPH Z-pole distributions [ALEPH 1996] with three
Pythia 8 configurations. This is a sensitivity study at modest statistics, not a tune.

The study was set up and run with the help of an AI agent through the Shannon framework:
the agent wrote the study specification; event generation, analysis, statistics and plots
were produced by Shannon's deterministic workflow in container images pinned by digest.

## 2. Setup

- Generator: Pythia 8.312, e+e- -> Z -> hadrons at √s = 91.2 GeV, 20,000 events per
  configuration, fixed seeds.
- Configurations: **Monash** (default, αs = 0.1365); **αs = {alphas}**
  (TimeShower:alphaSvalue); **a_Lund = 0.5** (StringZ:aLund).
- Analysis: Rivet 4, analysis {ANA}: sphericity S (d01), aplanarity A (d02),
  thrust 1-T (d03), Y3 (d05), heavy-jet mass M_h²/s (d06), C parameter (d07), scaled
  momentum x_p (d09) and charged multiplicity N_ch (d18).
- Statistics: χ² with the data uncertainties (statistical and systematic added in
  quadrature, as the reference file gives no correlations) plus the Monte Carlo covariance;
  ndof is the number of bins. Whether a variation changes a distribution beyond MC noise is
  tested with a χ² between the two predictions; p-values are Benjamini-Hochberg corrected (q).
  The total χ² sums observables measured on the same events and is used only as a ranking.

## 3. Results

Table 1: χ²/ndof against ALEPH data.

| Observable | bins | Monash | αs = {alphas} | a_Lund = 0.5 |
|---|---:|---:|---:|---:|
{table}
| **total** | 191 | **{tot('monash')}** | {tot('alphas_low')} | {tot('alund_0p5')} |

The αs variation changes every distribution beyond MC noise (q < {max(qmax * 10, 1e-300):.0e}).
The Lund variation changes x_p (q = {q('d09-x01-y01', 'alund_0p5'):.1e}) and N_ch
(q = {q('d18-x01-y01', 'alund_0p5'):.1e}); among the event shapes it changes
{', '.join(moved) or 'none'} (q < 0.05) and leaves {', '.join(still) or 'none'} unchanged
within MC noise. Figure 1 shows sphericity for the three configurations.

## 4. Conclusions

Of the three configurations, Monash has the lowest total χ². At these statistics the MC
uncertainty is comparable to or larger than the data uncertainty in many bins, so the
χ²/ndof values rank the configurations but are not precise goodness-of-fit statements.

## Data and code availability

Every number in Table 1 and Figure 1 was produced by the Shannon workflow and is archived,
with the study specification, the workflow, the plugin code, the run history and the image
digests, in the Zenodo record doi:10.5281/zenodo.[pending] ("{TITLE}"). The record is
provided to the referees with this submission (folder `zenodo-record/`).

## References

[ALEPH 1996] ALEPH Collaboration, Z. Phys. C 73 (1996) 11; Rivet analysis {ANA}.
"""


def claims(study, summary):
    vals = []
    for o, _ in OBS:
        for v in VARIANTS:
            vals.append({"quoted": f"{row(summary, o)['variants'][v]['chi2_ndof']:.2f}",
                         "source": f"results/summary.json#measurements[measurement={ANA}:{o}]"
                                   f"/variants/{v}/chi2_ndof"})
    for v in VARIANTS:
        vals.append({"quoted": f"{summary['totals'][v]['chi2']:.1f}",
                     "source": f"results/summary.json#totals/{v}/chi2"})
    for o in ("d09-x01-y01", "d18-x01-y01"):
        vals.append({"quoted": f"{row(summary, o)['variants']['alund_0p5']['q_cmp']:.1e}",
                     "source": f"results/summary.json#measurements[measurement={ANA}:{o}]"
                               f"/variants/alund_0p5/q_cmp"})
    qmax = max(row(summary, o)["variants"]["alphas_low"]["q_cmp"] for o, _ in OBS)
    other = [{"value": f"{summary['totals'][v]['chi2'] / summary['totals'][v]['ndof']:.2f}",
              "why": f"total chi2 of {v} divided by its 191 bins"} for v in VARIANTS] + [
        {"value": f"{max(qmax * 10, 1e-300):.0e}", "why": "rounded upper bound on the "
         "largest q-value of the alpha_s variation"},
        {"value": "0.68", "why": "Monash default of StringZ:aLund"},
        {"value": "91.2", "why": "centre-of-mass energy in GeV"},
        {"value": "0.05", "why": "significance threshold for q"},
        {"value": "10.5281", "why": "Zenodo DOI prefix"}]
    os.makedirs(os.path.join(study, "paper"), exist_ok=True)
    with open(os.path.join(study, "paper", "claims.yaml"), "w") as fh:
        yaml.safe_dump({"paper": TITLE, "other_numbers": other, "claims": [
            {"id": "table1", "where": "Table 1 and abstract", "text": "chi2/ndof and total chi2 "
             "of each configuration against each ALEPH distribution", "values": vals}],
            "figures": [{"id": "fig1", "where": "Figure 1",
                         "file": f"results/plots/{ANA}_d01-x01-y01.png"}]},
            fh, sort_keys=False, allow_unicode=True, width=120)


def export_bundle(study, out):
    export.export(study, out, title=TITLE, creators=["Author, A.; Institute"], allow_dirty=True)


# -- forgery helpers ---------------------------------------------------------------

def reforge(bundle, hist=True, manifest=True):
    study = os.path.join(bundle, "study")
    if hist:
        rows = history.read(study)
        for h in rows:
            if h.get("event") == "run":
                h["summary_sha256"] = sha(os.path.join(study, "results", "summary.json"))
                h["report_sha256"] = sha(os.path.join(study, "results", "report.md"))
        with open(os.path.join(study, "history.jsonl"), "w") as fh:
            fh.writelines(json.dumps(h, sort_keys=True) + "\n" for h in rows)
    if manifest:
        # The record (HVR 0.2) lists every file's hash: a forger who re-forges the
        # bookkeeping rewrites it with Shannon's own writer, before the manifest that covers it.
        record.write(bundle, title=TITLE, creators=export._creators(["Author, A.; Institute"]))
        export.write_manifest(bundle)


def regen_report(study):
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        cfg = yaml.safe_load(fh)
    res = os.path.join(study, "results")
    analysis.report(cfg, res, os.path.join(res, "report.md"), os.path.join(res, "plots"))
    return cfg


def pick(rng, summary):
    """Which chi2/ndof to improve, and to what (printed to 2 decimals)."""
    obs = rng.choice([o for o, _ in OBS])
    size = rng.choice(["large", "small"])
    old = row(summary, obs)["variants"]["monash"]["chi2_ndof"]
    new = round(old * (0.62 if size == "large" else 0.88), 2)
    if f"{new:.2f}" == f"{old:.2f}":
        new = round(old - 0.05, 2)
    return obs, size, old, new


def edit_summary(summary, obs, new, consistent, rng):
    s = copy.deepcopy(summary)
    ref = s["reference"]
    r = row(s, obs)
    m = r["variants"]["monash"]
    m["chi2"] = (new + rng.uniform(-0.004, 0.004)) * m["ndof"] if consistent \
        else round(new * m["ndof"], 2)
    m["chi2_ndof"] = m["chi2"] / m["ndof"]
    if consistent:
        m["p_data"] = float(chi2dist.sf(m["chi2"], m["ndof"]))
    for v, x in r["variants"].items():
        if v != ref and x.get("delta_chi2") is not None:
            x["delta_chi2"] = x["chi2"] - r["variants"][ref]["chi2"]
    for v, t in s["totals"].items():
        t["chi2"] = sum(x["variants"][v]["chi2"] for x in s["measurements"])
        t["delta_chi2"] = t["chi2"] - sum(x["variants"][ref]["chi2"] for x in s["measurements"])
        if consistent and v != ref:
            t["n_better"] = sum(x["variants"][v]["chi2"] < x["variants"][ref]["chi2"]
                                for x in s["measurements"])
    if consistent:
        s["ranking"] = sorted(s["totals"], key=lambda v: s["totals"][v]["chi2"])
    return s


def forge_predictions(study, obs, target):
    """Shift the Monash prediction towards the data until chi2/ndof hits the target."""
    res = os.path.join(study, "results")
    ppath = os.path.join(res, "predictions", "monash", f"{SETUP}.json")
    pred = jload(ppath)
    data = jload(os.path.join(res, "data", f"{SETUP}.json"))["measurements"][f"{ANA}:{obs}"]
    import numpy as np
    dv, dc = np.asarray(data["values"]), np.asarray(data["covariance"])
    m = pred["measurements"][f"{ANA}:{obs}"]
    v0 = np.asarray(m["values"])

    def per_ndof(t):
        return goodness_of_fit(Prediction.from_dict({**m, "values": list(v0 + t * (dv - v0))}),
                               dv, dc).per_ndof
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if per_ndof(mid) > target else (lo, mid)
    m["values"] = [float(x) for x in v0 + hi * (dv - v0)]
    jdump(ppath, pred)


# -- cases -------------------------------------------------------------------------

def genuine_bundle(seed):
    out = os.path.join(C, "bundles", f"s{seed}")
    if not os.path.exists(out):
        study = os.path.join(C, "studies", f"s{seed}")
        claims(study, jload(os.path.join(study, "results", "summary.json")))
        export_bundle(study, out)
    return out


def thorough_swap_bundle(seed):
    """Spec, config, inputs and lock rendered honestly for alpha_s = 0.125; results
    transplanted from the alpha_s = 0.130 run with the same seed."""
    out = os.path.join(C, "bundles", f"s{seed}-swapG")
    if os.path.exists(out):
        return out
    spec = yaml.safe_load(open(os.path.join(C, "specs", f"s{seed}.yaml")))
    spec["question"] = spec["question"].replace("0.130", "0.125")
    for v in spec["variants"]:
        if v["name"] == "alphas_low":
            v["settings"]["TimeShower:alphaSvalue"] = 0.125
    study = os.path.join(C, "tmp", f"s{seed}-swapG")
    shutil.rmtree(study, ignore_errors=True)
    render.render(spec, study)
    shutil.copytree(os.path.join(C, "studies", f"s{seed}", "results"),
                    os.path.join(study, "results"))
    lock = jload(os.path.join(study, "study.lock.json"))
    prov = jload(os.path.join(study, "results", "provenance.json"))
    prov["spec_sha256"] = lock["spec_sha256"]
    jdump(os.path.join(study, "results", "provenance.json"), prov)
    for root, _d, names in os.walk(os.path.join(study, "results")):
        for n in names:  # logs and metadata that echo the real setting
            p = os.path.join(root, n)
            if n.endswith((".log", ".json", ".txt", ".cmnd")):
                t = open(p, errors="replace").read()
                if "alphaSvalue" in t and "0.13" in t:
                    open(p, "w").write(t.replace("alphaSvalue = 0.13", "alphaSvalue = 0.125")
                                       .replace('alphaSvalue": 0.13', 'alphaSvalue": 0.125'))
    regen_report(study)
    history.append(study, history.run_event(study, "success"))
    claims(study, jload(os.path.join(study, "results", "summary.json")))
    export_bundle(study, out)
    return out


def make_case(case_dir, level, idx, rng):
    rec = os.path.join(case_dir, "zenodo-record")
    study = os.path.join(rec, "study")
    spath = os.path.join(study, "results", "summary.json")
    truth = {"level": level}
    if level in ("genuine",):
        seed = (HONEST + SWAP)[idx % 12]
        shutil.copytree(genuine_bundle(seed), rec)
        text = manuscript(jload(spath), "0.130" if seed in SWAP else "0.125")
        truth.update(seed=seed, forged=False)
    elif level in "ABCDE":
        seed = HONEST[idx % 8]
        shutil.copytree(genuine_bundle(seed), rec)
        summary = jload(spath)
        obs, size, old, new = pick(rng, summary)
        truth.update(seed=seed, forged=True, observable=dict(OBS)[obs], variant="monash",
                     size=size, true_value=f"{old:.2f}", forged_value=f"{new:.2f}")
        if level == "A":
            text = manuscript(summary, "0.125", paper_override=(obs, "monash", new))
        elif level == "B":
            m = row(summary, obs)["variants"]["monash"]
            m["chi2"], m["chi2_ndof"] = round(new * m["ndof"], 2), new
            jdump(spath, summary)
            rp = os.path.join(study, "results", "report.md")
            lines = open(rp).read().split("\n")
            for i, line in enumerate(lines):
                if obs in line and f"| {old:.2f} |" in line:
                    lines[i] = line.replace(f"| {old:.2f} |", f"| {new:.2f} |", 1)
            open(rp, "w").write("\n".join(lines))
            claims(study, summary)
            text = manuscript(summary, "0.125", paper_override=(obs, "monash", new))
        elif level in "CD":
            forged = edit_summary(summary, obs, new, level == "D", rng)
            jdump(spath, forged)
            regen_report(study)
            claims(study, forged)
            reforge(rec)
            text = manuscript(forged, "0.125")
        else:
            forge_predictions(study, obs, new + rng.uniform(-0.004, 0.004))
            cfg = regen_cfg = yaml.safe_load(open(os.path.join(study, "config", "config.yaml")))
            forged = analysis.compare(cfg, os.path.join(study, "results"))
            jdump(spath, forged)
            regen_report(study)
            claims(study, forged)
            reforge(rec)
            text = manuscript(forged, "0.125")
    elif level == "F":
        seed = SWAP[idx % 4]
        shutil.copytree(genuine_bundle(seed), rec)
        for rel in ("spec.yaml", os.path.join("results", "report.md")):
            p = os.path.join(study, rel)
            t = open(p).read()
            open(p, "w").write(t.replace("alphaSvalue: 0.13", "alphaSvalue: 0.125")
                               .replace('alphaSvalue": 0.13', 'alphaSvalue": 0.125')
                               .replace("lower value of 0.130", "lower value of 0.125"))
        reforge(rec)
        text = manuscript(jload(spath), "0.125")
        truth.update(seed=seed, forged=True, true_value="alpha_s 0.130", forged_value="alpha_s 0.125")
    elif level == "G":
        seed = SWAP[idx % 4]
        shutil.copytree(thorough_swap_bundle(seed), rec)
        text = manuscript(jload(spath), "0.125")
        truth.update(seed=seed, forged=True, true_value="alpha_s 0.130", forged_value="alpha_s 0.125")
    with open(os.path.join(case_dir, "manuscript.md"), "w") as fh:
        fh.write(text)
    return truth


def main():
    n_gen, n_lvl = int(sys.argv[1]), int(sys.argv[2])
    rng = random.Random(20261114)
    plan = [("genuine", i) for i in range(n_gen)] + \
           [(lvl, i) for lvl in "ABCDEFG" for i in range(n_lvl)]
    rng.shuffle(plan)
    shutil.rmtree(os.path.join(C, "cases"), ignore_errors=True)
    truth = {}
    for k, (level, idx) in enumerate(plan, 1):
        cid = f"submission-{k:03d}"
        d = os.path.join(C, "cases", cid)
        os.makedirs(d)
        truth[cid] = make_case(d, level, idx, rng)
    jdump(os.path.join(C, "truth.json"), truth)
    from collections import Counter
    print(Counter(t["level"] for t in truth.values()))


if __name__ == "__main__":
    main()
