# SPDX-License-Identifier: GPL-3.0-or-later
"""Inference tests on linear models with a known truth: coverage, exclusion boundaries,
Hessian profiling, and the warnings that keep a fit honest."""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import numpy as np
import pytest
import yaml

from shannon import inference, render
from shannon.plugin import SpecError

NB = 10
BASE = np.linspace(5.0, 1.0, NB)
SLOPE = np.linspace(-1.0, 1.5, NB)      # dp/dt per bin
DATA_ERR = 0.2


def _model(t):
    return BASE + SLOPE * (np.sin(3 * t) if NONLINEAR else t)


NONLINEAR = False


def _write(results, setups_preds, data):
    for v, pred in setups_preds.items():
        d = os.path.join(results, "predictions", v)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "s.json"), "w") as fh:
            json.dump({"measurements": {"m": pred}}, fh)
    os.makedirs(os.path.join(results, "data"), exist_ok=True)
    with open(os.path.join(results, "data", "s.json"), "w") as fh:
        json.dump({"measurements": {"m": data}}, fh)


def _scan_study(tmp, truth, ts, rng, inf, extra=None, mc_var=1e-6):
    results = str(tmp)
    points = {f"scan_{i:03d}": {"t": float(t)} for i, t in enumerate(ts)}
    preds = {v: {"values": _model(p["t"]).tolist(),
                 "covariance": (np.eye(NB) * mc_var).tolist()} for v, p in points.items()}
    for name, t in (extra or {}).items():
        preds[name] = {"values": _model(t).tolist(), "covariance": (np.eye(NB) * mc_var).tolist()}
    data = _model(truth) + rng.normal(0, DATA_ERR, NB)
    _write(results, preds, {"values": data.tolist(),
                            "covariance": (np.eye(NB) * DATA_ERR ** 2).tolist()})
    config = {"setups": {"s": {"measurements": [{"name": "m"}]}},
              "scan": {"parameters": ["t"], "points": points},
              "inference": {"type": "fit", "method": "surrogate", "measurements": "all",
                            "cl": [0.683, 0.95], "parameters": ["t"],
                            "relative_to": "best_fit", "surrogate": {"order": 2, "bootstrap": 0},
                            **inf}}
    return inference.run(config, results)


def test_fit_coverage(tmp_path):
    """The truth lies inside the 68% / 95% intervals at those rates (300 replicas)."""
    rng = np.random.default_rng(1)
    ts = np.linspace(-1.0, 1.0, 9)
    hits68 = hits95 = 0
    n = 300
    for i in range(n):
        out = _scan_study(tmp_path / str(i), 0.2, ts, rng, {})
        lo68, hi68 = out["intervals"]["t"]["0.683"]["interval"]
        lo95, hi95 = out["intervals"]["t"]["0.95"]["interval"]
        hits68 += lo68 <= 0.2 <= hi68
        hits95 += lo95 <= 0.2 <= hi95
        shutil.rmtree(tmp_path / str(i))
    # binomial 3-sigma bands
    assert abs(hits68 / n - 0.683) < 3 * np.sqrt(0.683 * 0.317 / n), hits68
    assert abs(hits95 / n - 0.95) < 3 * np.sqrt(0.95 * 0.05 / n) + 0.005, hits95


def test_grid_and_surrogate_agree_with_analytic(tmp_path):
    rng = np.random.default_rng(2)
    ts = np.linspace(-1.0, 1.0, 21)
    s = _scan_study(tmp_path / "s", 0.3, ts, np.random.default_rng(5), {})
    g = _scan_study(tmp_path / "g", 0.3, ts, np.random.default_rng(5), {"method": "grid"})
    # linear model, Gaussian errors: sigma_t = 1/sqrt(S^T W S)
    sigma = 1.0 / np.sqrt(np.sum(SLOPE ** 2) / DATA_ERR ** 2)
    lo, hi = s["intervals"]["t"]["0.683"]["interval"]
    assert (hi - lo) / 2 == pytest.approx(sigma, rel=0.02)
    assert g["best_fit"]["t"] == pytest.approx(s["best_fit"]["t"], abs=0.1 + 1e-9)
    assert s["warnings"] == ["bootstrap off: the MC-noise uncertainty of the best fit was "
                             "not estimated"]


def test_minimum_outside_scan_is_flagged(tmp_path):
    out = _scan_study(tmp_path, 3.0, np.linspace(-1, 1, 9), np.random.default_rng(3), {})
    text = " ".join(out["warnings"])
    assert "edge of the scanned range" in text and "beyond it" in text


def test_poor_surrogate_is_flagged(tmp_path, monkeypatch):
    """A model the quadratic cannot follow: leave-one-out must say so."""
    monkeypatch.setattr(__import__(__name__), "NONLINEAR", True)
    out = _scan_study(tmp_path, 0.1, np.linspace(-1, 1, 9), np.random.default_rng(8), {},
                      mc_var=1e-4)
    assert any("predicts left-out points poorly" in w for w in out["warnings"]), out["warnings"]


def test_bootstrap_spread_is_calibrated_and_flags(tmp_path):
    """Scan points with real MC noise: the bootstrap spread of the best fit must match the
    actual scatter of best fits across independent scans, and the fit must be flagged as
    MC-limited when that scatter is comparable to the interval."""
    mc_var, ts = 0.16, np.linspace(-1, 1, 5)
    bests, spreads, flagged = [], [], 0
    for r in range(15):
        rng_n = np.random.default_rng(100 + r)
        points = {f"scan_{i:03d}": {"t": float(t)} for i, t in enumerate(ts)}
        preds = {v: {"values": (_model(p["t"]) + rng_n.normal(0, np.sqrt(mc_var), NB)).tolist(),
                     "covariance": (np.eye(NB) * mc_var).tolist()} for v, p in points.items()}
        data = _model(0.2) + np.random.default_rng(1).normal(0, DATA_ERR, NB)
        d = tmp_path / str(r)
        _write(str(d), preds, {"values": data.tolist(),
                               "covariance": (np.eye(NB) * DATA_ERR ** 2).tolist()})
        out = inference.run({"setups": {"s": {"measurements": [{"name": "m"}]}},
                             "scan": {"parameters": ["t"], "points": points},
                             "inference": {"type": "fit", "method": "surrogate",
                                           "measurements": "all", "cl": [0.683, 0.95],
                                           "parameters": ["t"], "relative_to": "best_fit",
                                           "surrogate": {"order": 2, "bootstrap": 30}}}, str(d))
        bests.append(out["best_fit"]["t"])
        spreads.append(out["best_fit_mc_spread"]["t"])
        flagged += any("MC statistics limit the fit" in w for w in out["warnings"])
    ratio = np.mean(spreads) / np.std(bests, ddof=1)
    assert 0.6 < ratio < 1.6, ratio
    assert flagged >= 12, flagged


def test_coarse_scan_is_flagged(tmp_path):
    out = _scan_study(tmp_path, 0.0, np.linspace(-20, 20, 5), np.random.default_rng(4), {})
    assert any("too coarse" in w for w in out["warnings"]), out["warnings"]


def test_exclusion_relative_to_reference(tmp_path):
    """Data at t = 0 (the 'SM'): the excluded region starts where Delta chi2 = 3.84."""
    rng = np.random.default_rng(6)
    ts = np.linspace(-1.0, 1.0, 21)
    out = _scan_study(tmp_path, 0.0, ts, rng,
                      {"type": "exclusion", "relative_to": "sm", "cl": [0.95]},
                      extra={"sm": 0.0})
    regions = out["excluded"]["0.95"]["regions"]
    assert len(regions) == 2 and regions[0][0] == -1.0 and regions[1][1] == 1.0
    S = np.sum(SLOPE ** 2) / DATA_ERR ** 2
    # boundary where chi2(t) - chi2(sm) = 3.84, given this replica's data
    data = np.asarray(json.load(open(tmp_path / "data" / "s.json"))["measurements"]["m"]["values"])
    def d(t):
        return (np.sum((_model(t) - data) ** 2) - np.sum((_model(0) - data) ** 2)) / DATA_ERR ** 2
    from scipy.optimize import brentq
    upper = brentq(lambda t: d(t) - 3.8415, 0.0, 1.0)
    assert regions[1][0] == pytest.approx(upper, abs=2.5 / 400 + 1e-3)
    assert S > 0


def _hessian(tmp, beta_true, prior, noise=0.0, asym=1.0):
    rng = np.random.default_rng(7)
    D = np.stack([np.linspace(0.5, -0.5, NB), np.sin(np.arange(NB))], axis=1)
    pc = BASE
    preds = {"centre": pc, "d1_up": pc + D[:, 0], "d2_up": pc + D[:, 1],
             "d2_down": pc - asym * D[:, 1]}
    data = pc + D @ np.asarray(beta_true) + rng.normal(0, noise, NB) * (noise > 0)
    _write(str(tmp), {v: {"values": p.tolist(), "covariance": (np.eye(NB) * 1e-8).tolist()}
                      for v, p in preds.items()},
           {"values": data.tolist(), "covariance": (np.eye(NB) * DATA_ERR ** 2).tolist()})
    config = {"setups": {"s": {"measurements": [{"name": "m"}]}},
              "inference": {"type": "fit", "method": "hessian_profile", "measurements": "all",
                            "cl": [0.683], "center": "centre", "prior": prior,
                            "directions": {"d1": {"plus": "d1_up"},
                                           "d2": {"plus": "d2_up", "minus": "d2_down"}}}}
    return inference.run(config, str(tmp)), D


def test_hessian_profile_exact_without_prior(tmp_path):
    out, _ = _hessian(tmp_path, [0.7, -1.3], "none")
    assert out["shifts"]["d1"]["value"] == pytest.approx(0.7, abs=1e-6)
    assert out["shifts"]["d2"]["value"] == pytest.approx(-1.3, abs=1e-6)
    assert out["chi2_profiled"] == pytest.approx(0.0, abs=1e-6)


def test_hessian_nonlinearity_flagged_only_when_real(tmp_path):
    out, _ = _hessian(tmp_path / "lin", [0.7, -1.3], "gaussian")
    assert not any("nonlinear" in w for w in out["warnings"])
    out, _ = _hessian(tmp_path / "nl", [0.7, -1.3], "gaussian", asym=0.2)
    assert any("direction d2 is nonlinear" in w for w in out["warnings"]), out["warnings"]


def test_hessian_profile_prior_shrinks_analytically(tmp_path):
    out, D = _hessian(tmp_path, [0.7, -1.3], "gaussian")
    W = np.eye(NB) / (DATA_ERR ** 2 + 1e-8)
    A = D.T @ W @ D + np.eye(2)
    cov = np.linalg.inv(A)
    beta = cov @ D.T @ W @ (D @ np.array([0.7, -1.3]))
    assert out["shifts"]["d1"]["value"] == pytest.approx(beta[0], rel=1e-6)
    assert out["shifts"]["d2"]["error"] == pytest.approx(np.sqrt(cov[1, 1]), rel=1e-6)
    assert out["shifts"]["d1"]["constraint"] < 1.0


def test_inference_settings_are_validated(tmp_path):
    base = {"study": "x", "generator": {"plugin": "synthetic_generator"},
            "analysis": {"plugin": "synthetic_analysis"}, "setups": ["toy_a"]}
    with pytest.raises(SpecError, match="needs a `scan`"):
        render.plan({**base, "inference": {"method": "surrogate"}})
    with pytest.raises(SpecError, match="center"):
        render.plan({**base, "inference": {"method": "hessian_profile"}})
    with pytest.raises(SpecError, match="not in the study"):
        render.plan({**base, "scan": {"template": {"shift": "{s}"}, "parameters": {"s": [0, 1, 2]}},
                     "inference": {"measurements": ["nope"]}})


@pytest.mark.skipif(not shutil.which("snakemake"), reason="needs snakemake")
def test_scan_fit_end_to_end_and_claim(tmp_path):
    raw = {"study": "toy_fit", "generator": {"plugin": "synthetic_generator"},
           "analysis": {"plugin": "synthetic_analysis"}, "seed": 11, "events": 200000,
           "setups": [{"name": "toy_a", "measurements": ["toy_a_m0"]}],
           "scan": {"template": {"shift": "{shift}"},
                    "parameters": {"shift": {"from": -0.002, "to": 0.002, "points": 9}}},
           "inference": {"type": "fit", "method": "surrogate"}}
    study = tmp_path / "s"
    render.render(raw, str(study))
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)
    inf = json.loads((study / "results" / "inference.json").read_text())
    lo, hi = inf["intervals"]["shift"]["0.95"]["interval"]
    assert lo <= 0.0 <= hi, (lo, hi)          # the synthetic data have shift 0
    assert not inf["warnings"], inf["warnings"]   # resolved scan, good surrogate
    assert "## Inference" in (study / "results" / "report.md").read_text()
    from shannon import claims
    (study / "paper").mkdir()
    (study / "paper" / "claims.yaml").write_text(yaml.safe_dump({"claims": [{
        "id": "shift", "where": "x", "text": "x", "values": [{
            "quoted": f"{inf['best_fit']['shift']:.4f}",
            "source": "results/inference.json#best_fit/shift"}, {
            "quoted": f"{hi:.4f}",
            "source": "results/inference.json#intervals/shift/0.95/interval[1]"}]}]}))
    assert claims.check(str(study / "paper" / "claims.yaml"), str(study))["ok"]
