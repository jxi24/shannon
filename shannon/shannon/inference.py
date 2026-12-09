# SPDX-License-Identifier: GPL-3.0-or-later
"""Parameter inference on a finished study: fits, exclusions and Hessian profiling.

The settings come from the spec (`inference:`), so they are fixed before any result
exists. Every approximation is reported, never hidden:

  grid             chi2 at the scan points; intervals by linear interpolation in chi2
  surrogate        each bin's prediction as a polynomial in the parameters (fitted to the
                   scan points, weighted by MC variance), minimized continuously; checked
                   by leave-one-out prediction of each point
  hessian_profile  p(b) = p_centre + sum_d b_d Delta_d with a unit Gaussian prior per
                   direction (or none): linear least squares, exact for linear models --
                   the method of PDF profiling with Hessian eigenvector members

  type: fit        best fit and profile-likelihood intervals (Delta chi2 at each CL)
  type: exclusion  where Delta chi2 -- to the best fit, or to a named hypothesis
                   (relative_to: e.g. the SM variant) -- exceeds the CL threshold

Statistics are asymptotic (Wilks): Gaussian chi2, Delta chi2 thresholds from chi2
quantiles. Not CLs, and not corrected for a physical boundary; the output says so.
"""

from __future__ import annotations

import itertools
import json
import math
import os

import numpy as np
from scipy import optimize, stats


def _read(path):
    with open(path) as fh:
        return json.load(fh)


def threshold(cl: float, k: int) -> float:
    return float(stats.chi2.ppf(cl, k))


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def load(config: dict, results: str, variants: list):
    """[(name, data values, data cov, {variant: (values, mc cov)})] for the chosen
    measurements, leaving out (and naming) any empty for one of ``variants``."""
    inf = config["inference"]
    chosen = inf["measurements"]
    out, skipped = [], []
    for setup, s in config["setups"].items():
        data = _read(os.path.join(results, "data", f"{setup}.json"))["measurements"]
        preds = {v: _read(os.path.join(results, "predictions", v, f"{setup}.json"))
                 ["measurements"] for v in variants}
        for m in s["measurements"]:
            name = m["name"]
            if chosen != "all" and name not in chosen:
                continue
            if any(preds[v].get(name, {"empty": True}).get("empty") for v in variants):
                skipped.append(name)
                continue
            out.append((name, np.asarray(data[name]["values"], float),
                        np.asarray(data[name]["covariance"], float),
                        {v: (np.asarray(preds[v][name]["values"], float),
                             np.asarray(preds[v][name]["covariance"], float))
                         for v in variants}))
    return out, skipped


def chi2(pred_by_meas, meas) -> float:
    total = 0.0
    for (name, dv, dc, _), (pv, pc) in zip(meas, pred_by_meas):
        delta = pv - dv
        total += float(delta @ np.linalg.pinv(dc + pc) @ delta)
    return total


# ---------------------------------------------------------------------------
# Surrogate: per-bin polynomial in the (normalised) parameters
# ---------------------------------------------------------------------------

def _basis(x: np.ndarray, order: int) -> np.ndarray:
    """Monomials of total degree <= order; x shape (n, k) in [-1, 1]."""
    n, k = x.shape
    cols = [np.ones(n)]
    for deg in range(1, order + 1):
        for combo in itertools.combinations_with_replacement(range(k), deg):
            cols.append(np.prod(x[:, combo], axis=1))
    return np.column_stack(cols)


class Surrogate:
    def __init__(self, thetas, values, variances, lo, hi, order):
        self.lo, self.hi, self.order = lo, hi, order
        x = self._norm(thetas)
        B = _basis(x, order)
        if B.shape[1] >= len(thetas):
            raise ValueError(f"surrogate order {order} needs more than {B.shape[1]} scan "
                             f"points, have {len(thetas)}")
        self.coef = []   # per bin: value polynomial, variance polynomial (linear)
        self.coef_cov = []  # per bin: covariance of the value coefficients
        Bv = _basis(x, 1)
        for j in range(values.shape[1]):
            w = 1.0 / np.sqrt(np.maximum(variances[:, j], 1e-300))
            Bw = B * w[:, None]
            c, *_ = np.linalg.lstsq(Bw, values[:, j] * w, rcond=None)
            cv, *_ = np.linalg.lstsq(Bv, variances[:, j], rcond=None)
            self.coef.append((c, cv, variances[:, j].min()))
            self.coef_cov.append(np.linalg.pinv(Bw.T @ Bw))

    def _norm(self, t):
        t = np.atleast_2d(np.asarray(t, float))
        span = np.where(self.hi > self.lo, self.hi - self.lo, 1.0)
        return 2.0 * (t - self.lo) / span - 1.0

    def prediction_variance(self, theta) -> np.ndarray:
        """Per-bin variance of the surrogate's own prediction (from its fit)."""
        b = _basis(self._norm(theta), self.order)[0]
        return np.array([float(b @ cc @ b) for cc in self.coef_cov])

    def __call__(self, theta):
        x = self._norm(theta)
        B, Bv = _basis(x, self.order), _basis(x, 1)
        vals = np.array([float(B[0] @ c) for c, _cv, _m in self.coef])
        var = np.array([max(float(Bv[0] @ cv), vmin) for _c, cv, vmin in self.coef])
        return vals, np.diag(var)


# ---------------------------------------------------------------------------
# Intervals from a 1D Delta-chi2 curve
# ---------------------------------------------------------------------------

def _intervals(xs, dchi2, cls, k=1):
    """{cl: {"interval": [lo, hi] | None, "flags": [...]}} from a sampled curve."""
    out = {}
    imin = int(np.argmin(dchi2))
    for cl in cls:
        thr = threshold(cl, k)
        inside = dchi2 <= thr
        flags = []
        lo_i, hi_i = imin, imin
        while lo_i > 0 and inside[lo_i - 1]:
            lo_i -= 1
        while hi_i < len(xs) - 1 and inside[hi_i + 1]:
            hi_i += 1

        def cross(a, b):
            ya, yb = dchi2[a] - thr, dchi2[b] - thr
            return xs[a] + (xs[b] - xs[a]) * (ya / (ya - yb)) if ya != yb else xs[a]
        lo = cross(lo_i - 1, lo_i) if lo_i > 0 else xs[0]
        hi = cross(hi_i, hi_i + 1) if hi_i < len(xs) - 1 else xs[-1]
        if lo_i == 0:
            flags.append("lower edge is the scan boundary: the interval extends beyond it")
        if hi_i == len(xs) - 1:
            flags.append("upper edge is the scan boundary: the interval extends beyond it")
        if inside.sum() != hi_i - lo_i + 1:
            flags.append("the region is not connected: another minimum lies within the CL")
        out[f"{cl:g}"] = {"interval": [float(lo), float(hi)], "flags": flags}
    return out


def _segments(xs, mask):
    segs, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        if (not m or i == len(mask) - 1) and start is not None:
            end = i if m else i - 1
            segs.append([float(xs[start]), float(xs[end])])
            start = None
    return segs


# ---------------------------------------------------------------------------
# Methods
# ---------------------------------------------------------------------------

def _scan_inputs(config, results):
    inf = config["inference"]
    params = inf["parameters"]
    points = config["scan"]["points"]
    variants = sorted(points)
    extra = [inf["relative_to"]] if inf.get("relative_to", "best_fit") != "best_fit" else []
    meas, skipped = load(config, results, variants + [v for v in extra if v not in variants])
    thetas = np.array([[points[v][p] for p in params] for v in variants])
    return inf, params, variants, thetas, meas, skipped


def scan_inference(config: dict, results: str) -> dict:
    inf, params, variants, thetas, meas, skipped = _scan_inputs(config, results)
    if not meas:
        raise ValueError("inference: no measurement predicted at every scan point")
    nbins = sum(len(m[1]) for m in meas)
    k = len(params)
    lo, hi = thetas.min(axis=0), thetas.max(axis=0)
    pts_chi2 = np.array([chi2([m[3][v] for m in meas], meas) for v in variants])
    out = {"method": inf["method"], "type": inf["type"], "parameters": params,
           "measurements_used": [m[0] for m in meas], "measurements_skipped": skipped,
           "nbins": nbins, "n_points": len(variants), "cl": inf["cl"],
           "points": [{"variant": v, "point": dict(zip(params, map(float, t))),
                       "chi2": float(c)} for v, t, c in zip(variants, thetas, pts_chi2)],
           "warnings": [], "notes": [
               "asymptotic statistics (Wilks): Delta chi2 thresholds from chi2 quantiles; "
               "not CLs, no physical-boundary correction",
               "chi2 sums measurements as independent (no cross-measurement correlations)"]}

    if inf["method"] == "grid":
        f = None
        best_i = int(np.argmin(pts_chi2))
        best, chi2_min = thetas[best_i], float(pts_chi2[best_i])
    else:
        order = inf["surrogate"]["order"]
        f = []
        for m in meas:
            vals = np.array([m[3][v][0] for v in variants])
            var = np.array([np.diag(m[3][v][1]) for v in variants])
            f.append(Surrogate(thetas, vals, var, lo, hi, order))

        def model_chi2(t):
            return chi2([s(t) for s in f], meas)

        # Leave-one-out: how well does the surrogate predict a point it did not see?
        loo = []
        for j in range(len(variants)):
            keep = [i for i in range(len(variants)) if i != j]
            r2, nb = 0.0, 0
            try:
                for m in meas:
                    vals = np.array([m[3][variants[i]][0] for i in keep])
                    var = np.array([np.diag(m[3][variants[i]][1]) for i in keep])
                    s = Surrogate(thetas[keep], vals, var, lo, hi, order)
                    pv, _ = s(thetas[j])
                    actual, ac = m[3][variants[j]]
                    # the point's own MC noise plus the surrogate's prediction uncertainty
                    # (large when leaving out an end point turns it into an extrapolation)
                    var_j = np.maximum(np.diag(ac), 1e-300) + s.prediction_variance(thetas[j])
                    r2 += float(np.sum((pv - actual) ** 2 / var_j))
                    nb += len(pv)
                loo.append(r2 / nb)
            except ValueError:
                loo = None
                break
        out["surrogate"] = {"order": order,
                            "leave_one_out_chi2_per_bin": None if loo is None else
                            [float(x) for x in loo]}
        if loo is None:
            out["warnings"].append("too few scan points to check the surrogate by "
                                   "leave-one-out")
        elif max(loo) > 3.0:
            out["warnings"].append(f"surrogate predicts left-out points poorly (worst "
                                   f"chi2/bin {max(loo):.2f} vs MC noise and its own fit "
                                   "uncertainty): its minimum and "
                                   "intervals are unreliable; scan more finely or raise the order")
        # MC noise of the scan points -> uncertainty of the best fit. Each point is an
        # independent generation; resample its prediction within its MC errors, refit the
        # surrogate, re-minimise (parametric bootstrap). The interval below covers the data
        # uncertainty only; this is the separate MC (interpolation) component.
        rng = np.random.default_rng(12345)
        n_boot, nb_mesh = inf["surrogate"].get("bootstrap", 40), (401 if k == 1 else 41)
        boot_axes = [np.linspace(lo[i], hi[i], nb_mesh) for i in range(k)]
        boot_mesh = np.array(list(itertools.product(*boot_axes)))
        boots = []
        for _ in range(n_boot):
            fb = []
            for m in meas:
                vals = np.array([m[3][v][0] for v in variants])
                var = np.array([np.diag(m[3][v][1]) for v in variants])
                fb.append(Surrogate(thetas, vals + rng.normal(0, np.sqrt(np.maximum(var, 0))),
                                    var, lo, hi, order))
            cb = [chi2([s(t) for s in fb], meas) for t in boot_mesh]
            boots.append(boot_mesh[int(np.argmin(cb))])
        boots = np.array(boots)
        out["best_fit_mc_spread"] = dict(zip(params, map(float, boots.std(axis=0, ddof=1)))) \
            if n_boot >= 2 else None
        if n_boot < 2:
            out["warnings"].append("bootstrap off: the MC-noise uncertainty of the best fit "
                                   "was not estimated")
        # Does the answer depend on the surrogate's form? Refit one order lower.
        out["best_fit_lower_order"] = None
        if order > 1:
            fl = []
            for m in meas:
                vals = np.array([m[3][v][0] for v in variants])
                var = np.array([np.diag(m[3][v][1]) for v in variants])
                fl.append(Surrogate(thetas, vals, var, lo, hi, order - 1))
            cl_ = [chi2([s(t) for s in fl], meas) for t in boot_mesh]
            out["best_fit_lower_order"] = dict(zip(params, map(float,
                                                               boot_mesh[int(np.argmin(cl_))])))
        # Dense evaluation, then polish the best mesh point.
        n = 2001 if k == 1 else 121
        axes = [np.linspace(lo[i], hi[i], n) for i in range(k)]
        mesh = np.array(list(itertools.product(*axes)))
        vals = np.array([model_chi2(t) for t in mesh])
        start = mesh[int(np.argmin(vals))]
        res = optimize.minimize(model_chi2, start, method="L-BFGS-B",
                                bounds=list(zip(lo, hi)))
        best = res.x if res.fun <= vals.min() else start
        chi2_min = float(min(res.fun, vals.min()))
        out["mesh"] = {"axes": [a.tolist() for a in axes], "chi2": vals.tolist()} \
            if k == 2 else None

    ndof = nbins - k
    out.update(best_fit=dict(zip(params, map(float, best))), chi2_min=chi2_min, ndof=ndof,
               chi2_min_per_ndof=chi2_min / ndof if ndof > 0 else None)
    for i, p in enumerate(params):
        if np.isclose(best[i], lo[i]) or np.isclose(best[i], hi[i]):
            out["warnings"].append(f"best fit of {p} is at the edge of the scanned range: "
                                   "the true minimum may lie outside it")
    if inf["type"] == "fit":
        # Points whose parameter values lie in the region. For the surrogate, judge them by
        # the smooth model, not by their own chi2, which carries their MC noise.
        at_points = pts_chi2 if f is None else np.array([model_chi2(t) for t in thetas])
        inside = int(np.sum(at_points - chi2_min <= threshold(max(inf["cl"]), k)))
        need = 3 if inf["method"] == "surrogate" else 2
        if inside < need:
            out["warnings"].append(
                f"only {inside} scan point(s) lie inside the CL {max(inf['cl']):g} region: "
                "the scan is too coarse for how strongly the data constrain the parameters, "
                "so the best fit and intervals rest on the "
                + ("surrogate's shape, not on measured points" if inf["method"] == "surrogate"
                   else "grid spacing") + "; rescan more finely around the minimum")
    if ndof > 0 and chi2_min / ndof > 2:
        out["warnings"].append(
            f"chi2_min/ndof = {chi2_min / ndof:.2f}: the model does not describe these data "
            "well, so Delta-chi2 intervals understate the parameter uncertainty (intervals "
            "with errors scaled by sqrt(chi2/ndof) are given as `intervals_scaled`)")

    # Profile curves and intervals
    ref_chi2 = None
    if inf.get("relative_to", "best_fit") != "best_fit":
        rv = inf["relative_to"]
        ref_chi2 = float(chi2([m[3][rv] for m in meas], meas))
        out["reference"] = {"variant": rv, "chi2": ref_chi2}
    out["intervals"], out["intervals_scaled"], out["curves"] = {}, {}, {}
    scale = max(1.0, chi2_min / ndof) if ndof > 0 else 1.0
    for i, p in enumerate(params):
        if inf["method"] == "grid":
            xs = np.unique(thetas[:, i])
            prof = np.array([pts_chi2[thetas[:, i] == x].min() for x in xs])
        elif k == 1:
            xs = np.linspace(lo[i], hi[i], 401)
            prof = np.array([model_chi2([x]) for x in xs])
        else:  # profile = minimum of the dense mesh along the other parameter
            xs = np.asarray(out["mesh"]["axes"][i])
            grid = np.asarray(out["mesh"]["chi2"]).reshape(len(xs), -1) if i == 0 else \
                np.asarray(out["mesh"]["chi2"]).reshape(-1, len(xs)).T
            prof = grid.min(axis=1)
        d = prof - chi2_min
        out["curves"][p] = {"x": xs.tolist(), "dchi2": d.tolist()}
        if inf["type"] == "fit":
            out["intervals"][p] = _intervals(xs, d, inf["cl"], k=1)
            out["intervals_scaled"][p] = _intervals(xs, d / scale, inf["cl"], k=1)
            for cl, iv in out["intervals"][p].items():
                for flag in iv["flags"]:
                    out["warnings"].append(f"{p} at CL {cl}: {flag}")
            spread = (out.get("best_fit_mc_spread") or {}).get(p)
            iv68 = out["intervals"][p][f"{min(inf['cl']):g}"]["interval"]
            half = (iv68[1] - iv68[0]) / 2
            lower = (out.get("best_fit_lower_order") or {}).get(p)
            if lower is not None and half > 0 and abs(lower - out["best_fit"][p]) > half:
                out["warnings"].append(
                    f"the best fit of {p} depends on the surrogate's form: order "
                    f"{inf['surrogate']['order']} gives {out['best_fit'][p]:.5g}, order "
                    f"{inf['surrogate']['order'] - 1} gives {lower:.5g} (more than the "
                    "data-only half-width apart); the surrogate is fitting MC noise or the "
                    "range is too narrow/wide for it")
            if spread is not None and half > 0 and spread > 0.5 * half:
                out["warnings"].append(
                    f"the scan's MC statistics limit the fit of {p}: its best fit moves by "
                    f"±{spread:.3g} when the scan points are resampled within their MC "
                    f"errors, against a data-only half-width of {half:.3g}. The interval "
                    "understates the uncertainty; generate more events per point (or widen "
                    "the scan so the chi2 change between points exceeds their MC noise)")

    if inf["type"] == "exclusion":
        base = ref_chi2 if ref_chi2 is not None else chi2_min
        what = f"variant {inf['relative_to']}" if ref_chi2 is not None else "the best fit"
        out["excluded"] = {}
        for cl in inf["cl"]:
            thr = threshold(cl, k)
            entry = {"relative_to": what, "threshold_dchi2": thr,
                     "points": [pt["variant"] for pt in out["points"]
                                if pt["chi2"] - base > thr]}
            if k == 1:
                c = out["curves"][params[0]]
                xs = np.asarray(c["x"])
                dd = np.asarray(c["dchi2"]) + chi2_min - base
                entry["regions"] = _segments(xs, dd > thr)
            out["excluded"][f"{cl:g}"] = entry
        if ref_chi2 is not None and ref_chi2 - chi2_min > threshold(min(inf["cl"]), k):
            out["warnings"].append(f"the reference hypothesis ({inf['relative_to']}) is itself "
                                   f"disfavoured: chi2 {ref_chi2:.1f} vs best fit "
                                   f"{chi2_min:.1f}; an exclusion relative to it is not a "
                                   "standard limit")
    return out


def hessian_profile(config: dict, results: str) -> dict:
    inf = config["inference"]
    dirs = inf["directions"]
    names = list(dirs)
    needed = [inf["center"]] + [v for d in dirs.values() for v in d.values()]
    meas, skipped = load(config, results, sorted(set(needed)))
    if not meas:
        raise ValueError("inference: no measurement predicted for every variant used")
    dv = np.concatenate([m[1] for m in meas])
    blocks = [m[2] + m[3][inf["center"]][1] for m in meas]
    W = np.linalg.pinv(_block_diag(blocks))
    pc = np.concatenate([m[3][inf["center"]][0] for m in meas])
    deltas, nonlin = [], {}
    for d in names:
        plus = np.concatenate([m[3][dirs[d]["plus"]][0] for m in meas])
        if "minus" in dirs[d]:
            minus = np.concatenate([m[3][dirs[d]["minus"]][0] for m in meas])
            deltas.append((plus - minus) / 2.0)
            curv = (plus + minus - 2 * pc) / 2.0
            err = np.sqrt(np.maximum(np.concatenate([np.diag(m[2]) for m in meas]), 1e-300))
            # the curvature estimate carries the MC noise of three generations
            def mc_var(v):
                return np.concatenate([np.diag(m[3][v][1]) for m in meas])
            curv_noise = np.sqrt(np.maximum(mc_var(dirs[d]["plus"]) + mc_var(dirs[d]["minus"])
                                            + 4 * mc_var(inf["center"]), 1e-300)) / 2.0
            real = np.abs(curv) > 3.0 * curv_noise      # significant, not MC noise
            nonlin[d] = float(np.max(np.where(real, np.abs(curv) / err, 0.0)))
        else:
            deltas.append(plus - pc)
    D = np.column_stack(deltas)
    prior = np.eye(len(names)) if inf.get("prior", "gaussian") == "gaussian" else 0.0
    A = D.T @ W @ D + prior
    cov = np.linalg.pinv(A)
    beta = cov @ D.T @ W @ (dv - pc)
    r0, r1 = dv - pc, dv - pc - D @ beta
    chi2_before = float(r0 @ W @ r0)
    chi2_after = float(r1 @ W @ r1 + (beta @ beta if inf.get("prior") != "none" else 0.0))
    out = {"method": "hessian_profile", "type": inf["type"], "center": inf["center"],
           "directions": names, "prior": inf.get("prior", "gaussian"),
           "measurements_used": [m[0] for m in meas], "measurements_skipped": skipped,
           "nbins": int(len(dv)), "chi2_center": chi2_before, "chi2_profiled": chi2_after,
           "shifts": {d: {"value": float(beta[i]), "error": float(math.sqrt(cov[i, i])),
                          "constraint": float(math.sqrt(cov[i, i]))}
                      for i, d in enumerate(names)},
           "correlation": (cov / np.sqrt(np.outer(np.diag(cov), np.diag(cov)))).tolist(),
           "warnings": [], "notes": [
               "linear model in each direction; with a unit Gaussian prior, `constraint` < 1 "
               "means the data narrow that direction (1 = unconstrained)",
               "MC covariance taken at the centre variant only"]}
    for d, nl in nonlin.items():
        if nl > 1.0:
            out["warnings"].append(f"direction {d} is nonlinear: (plus + minus - 2 centre)/2 "
                                   f"reaches {nl:.1f} data sigma; the linear profile is "
                                   "approximate")
    if len(names) >= len(dv):
        out["warnings"].append("more directions than bins: the profile is prior-dominated")
    return out


def _block_diag(blocks):
    n = sum(b.shape[0] for b in blocks)
    out, i = np.zeros((n, n)), 0
    for b in blocks:
        out[i:i + b.shape[0], i:i + b.shape[0]] = b
        i += b.shape[0]
    return out


def run(config: dict, results: str) -> dict:
    if config["inference"]["method"] == "hessian_profile":
        return hessian_profile(config, results)
    return scan_inference(config, results)


# ---------------------------------------------------------------------------
# Report section and plot
# ---------------------------------------------------------------------------

def plot(inf: dict, path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    params = inf["parameters"]
    if len(params) == 1:
        p = params[0]
        c = inf["curves"][p]
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.plot(c["x"], c["dchi2"], color="#2a78d6", linewidth=2,
                label="surrogate" if inf["method"] == "surrogate" else "profile")
        ax.plot([pt["point"][p] for pt in inf["points"]],
                [pt["chi2"] - inf["chi2_min"] for pt in inf["points"]], "o", color="#222222",
                ms=5, label="scan points", zorder=5)
        for cl, ls in zip(inf["cl"], ("--", ":")):
            ax.axhline(threshold(cl, 1), color="#888888", linestyle=ls, linewidth=1,
                       label=f"CL {cl:g}")
        ax.set_xlabel(p)
        ax.set_ylabel("Δχ²")
        ax.set_ylim(0, max(10.0, 2 * threshold(max(inf["cl"]), 1)))
    else:
        px, py = params
        m = inf.get("mesh")
        fig, ax = plt.subplots(figsize=(6.0, 5.0))
        if m:
            x, y = np.asarray(m["axes"][0]), np.asarray(m["axes"][1])
            z = np.asarray(m["chi2"]).reshape(len(x), len(y)).T - inf["chi2_min"]
            ax.contour(x, y, z, levels=[threshold(cl, 2) for cl in inf["cl"]],
                       colors=["#2a78d6", "#eb6834"], linewidths=2)
        pts = np.array([[pt["point"][px], pt["point"][py]] for pt in inf["points"]])
        ax.plot(pts[:, 0], pts[:, 1], ".", color="#888888", label="scan points")
        ax.plot([inf["best_fit"][px]], [inf["best_fit"][py]], "*", ms=12, color="#222222",
                label="best fit")
        ax.set_xlabel(px)
        ax.set_ylabel(py)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, color="#e6e6e6", linewidth=0.6)
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def markdown(inf: dict) -> list:
    L = ["## Inference", ""]
    if inf["method"] == "hessian_profile":
        L += [f"Hessian profiling around `{inf['center']}` over {len(inf['directions'])} "
              f"direction(s), prior: {inf['prior']}. χ² {inf['chi2_center']:.1f} → "
              f"{inf['chi2_profiled']:.1f} for {inf['nbins']} bins.", "",
              "| direction | shift | error (constraint) |", "|---|---:|---:|"]
        L += [f"| {d} | {s['value']:+.3f} | {s['error']:.3f} |" for d, s in inf["shifts"].items()]
    else:
        L += [f"{inf['type']} by `{inf['method']}` over {inf['n_points']} scan points, "
              f"{len(inf['measurements_used'])} measurement(s), {inf['nbins']} bins. "
              f"χ²_min = {inf['chi2_min']:.1f}, ndof = {inf['ndof']}.", ""]
        L += ["| parameter | best fit | " + " | ".join(f"CL {c:g}" for c in inf["cl"]) + " |",
              "|---|---:|" + "---:|" * len(inf["cl"])]
        for p in inf["parameters"]:
            ivs = inf["intervals"].get(p, {})
            cells = [f"[{ivs[f'{c:g}']['interval'][0]:.4g}, {ivs[f'{c:g}']['interval'][1]:.4g}]"
                     if f"{c:g}" in ivs else "–" for c in inf["cl"]]
            L.append(f"| {p} | {inf['best_fit'][p]:.4g} | " + " | ".join(cells) + " |")
        if inf.get("excluded"):
            L += ["", "Excluded:"]
            for cl, e in inf["excluded"].items():
                where = e.get("regions") or e["points"]
                L.append(f"- CL {cl} (Δχ² > {e['threshold_dchi2']:.2f} relative to "
                         f"{e['relative_to']}): {where if where else 'nothing'}")
        L += ["", "![Δχ²](plots/inference.png)"]
    if inf["warnings"]:
        L += ["", "**Warnings**", ""] + [f"- {w}" for w in inf["warnings"]]
    L += ["", "Notes: " + "; ".join(inf["notes"]) + ".", ""]
    if inf.get("measurements_skipped"):
        L += [f"Left out (empty for some variant): {inf['measurements_skipped']}", ""]
    return L
