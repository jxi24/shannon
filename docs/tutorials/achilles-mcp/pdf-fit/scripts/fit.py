"""Fit (a, b) by least squares, then the Hessian uncertainty at the spec's tolerance:
covariance T^2 (J^T J)^-1, and one +/- eigenvector pair per parameter, as a Hessian PDF
set would ship them."""
import json
import os

import numpy as np
from scipy.optimize import least_squares

from toypdf import xuv

with open(os.environ["SHANNON_PARAMS"]) as fh:
    p = json.load(fh)["parameters"]
with open("results/steps/pseudodata/data.json") as fh:
    d = {k: np.array(v) for k, v in json.load(fh).items()}
n_val = p["valence_number"]


def residuals(q):
    return (xuv(d["x"], q[0], q[1], n_val) - d["value"]) / d["error"]


res = least_squares(residuals, [p["start_a"], p["start_b"]], method="lm")
chi2 = float(np.sum(res.fun ** 2))
ndof = d["x"].size - res.x.size
cov = p["tolerance"] * np.linalg.inv(res.jac.T @ res.jac)
vals, vecs = np.linalg.eigh(cov)
members = [{"name": f"ev{i + 1}{s}", "a": float(res.x[0] + sg * np.sqrt(v) * vecs[0, i]),
            "b": float(res.x[1] + sg * np.sqrt(v) * vecs[1, i])}
           for i, v in enumerate(vals) for s, sg in (("+", 1), ("-", -1))]
with open(os.path.join(os.environ["SHANNON_OUT"], "fit.json"), "w") as fh:
    json.dump({"converged": bool(res.success), "a": float(res.x[0]), "b": float(res.x[1]),
               "sigma_a": float(np.sqrt(cov[0, 0])), "sigma_b": float(np.sqrt(cov[1, 1])),
               "corr_ab": float(cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])),
               "chi2": chi2, "ndof": ndof, "chi2_ndof": chi2 / ndof,
               "covariance": cov.tolist(), "hessian_members": members}, fh, indent=1)
