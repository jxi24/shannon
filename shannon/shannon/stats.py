# SPDX-License-Identifier: GPL-3.0-or-later
"""Statistics shared by every tool: predictions with covariance, chi2 tests, BH.

``weighted_mc_covariance`` is the MC uncertainty of a weighted histogram built from a
generator's trial counts (the multinomial over all N non-zero trials, so the selection's
acceptance fluctuates); any plugin whose generator reports trial counts can use it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

import numpy as np
from scipy import stats


@dataclass
class Prediction:
    values: np.ndarray
    covariance: np.ndarray

    @property
    def nbins(self) -> int:
        return self.values.shape[0]

    def to_dict(self) -> dict:
        return {"values": self.values.tolist(), "covariance": self.covariance.tolist()}

    @classmethod
    def from_dict(cls, d: dict) -> "Prediction":
        return cls(values=np.asarray(d["values"], dtype=float),
                   covariance=np.asarray(d["covariance"], dtype=float))


def weighted_mc_covariance(bin_index: np.ndarray, weights: np.ndarray, nbins: int,
                           n_nonzero_trials: int, rel_xsec_err: float = 0.0,
                           response: Optional[np.ndarray] = None) -> Prediction:
    """C_jk = d_jk sum_{i in k} w_i^2 - S_j S_k / N + rel_xsec_err^2 S_j S_k, then R S, R C R^T."""
    if not n_nonzero_trials or n_nonzero_trials <= 0:
        raise ValueError(f"n_nonzero_trials must be positive, got {n_nonzero_trials!r}")
    w = np.asarray(weights, dtype=float)
    S = np.bincount(bin_index, weights=w, minlength=nbins)[:nbins]
    Q = np.bincount(bin_index, weights=w ** 2, minlength=nbins)[:nbins]
    cov = np.diag(Q) - np.outer(S, S) / float(n_nonzero_trials)
    if rel_xsec_err:
        cov = cov + float(rel_xsec_err) ** 2 * np.outer(S, S)
    if response is not None:
        S, cov = response @ S, response @ cov @ response.T
    return Prediction(values=S, covariance=cov)


@dataclass
class ChiSquare:
    chi2: float
    ndof: int
    pvalue: float

    @property
    def per_ndof(self) -> float:
        return self.chi2 / self.ndof if self.ndof > 0 else float("nan")


def _chi2(delta: np.ndarray, cov: np.ndarray, ndof: int) -> ChiSquare:
    chi2 = float(delta @ np.linalg.pinv(cov) @ delta)  # pinv: empty bins have zero variance
    return ChiSquare(chi2, ndof, float(stats.chi2.sf(chi2, ndof)) if ndof > 0 else float("nan"))


def goodness_of_fit(pred: Prediction, data: np.ndarray, data_cov: np.ndarray) -> ChiSquare:
    """Prediction vs data with the MC covariance added to the data's."""
    delta = pred.values - np.asarray(data, dtype=float)
    return _chi2(delta, np.asarray(data_cov, dtype=float) + pred.covariance, delta.shape[0])


def compatibility(a: Prediction, b: Prediction) -> ChiSquare:
    """(b - a)^T (C_a + C_b)^-1 (b - a): small p means the two predictions differ."""
    delta = b.values - a.values
    return _chi2(delta, a.covariance + b.covariance, delta.shape[0])


def benjamini_hochberg(pvalues: Sequence[float]) -> np.ndarray:
    p = np.asarray(pvalues, dtype=float)
    if not p.size:
        return p
    order = np.argsort(p)
    ranked = p[order] * p.size / np.arange(1, p.size + 1)
    q = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(p.size)
    out[order] = np.minimum(q, 1.0)
    return out
