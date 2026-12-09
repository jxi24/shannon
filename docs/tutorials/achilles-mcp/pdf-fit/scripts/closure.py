"""The closure test, with its criterion fixed in the spec before the fit ran: pulls of the
fitted parameters against the truth, and the sum rule integrated numerically (the fit
imposes it analytically, so this checks the implementation, not the physics)."""
import json
import os

import numpy as np
from scipy.integrate import quad

from toypdf import xuv

with open(os.environ["SHANNON_PARAMS"]) as fh:
    p = json.load(fh)["parameters"]
with open("results/steps/fit/fit.json") as fh:
    fit = json.load(fh)
pulls = {k: (fit[k] - p[f"truth_{k}"]) / fit[f"sigma_{k}"] for k in ("a", "b")}
integral = quad(lambda x: xuv(x, fit["a"], fit["b"], p["valence_number"]) / x, 0, 1,
                limit=200)[0]
sum_rule_dev = abs(integral - p["valence_number"])
passed = bool(fit["converged"] and all(abs(v) < p["max_pull"] for v in pulls.values())
              and sum_rule_dev < 1e-6)
with open(os.path.join(os.environ["SHANNON_OUT"], "check.json"), "w") as fh:
    json.dump({"passed": passed, "observed": {"pull_a": pulls["a"], "pull_b": pulls["b"],
                                               "sum_rule_deviation": sum_rule_dev}},
              fh, indent=1)
