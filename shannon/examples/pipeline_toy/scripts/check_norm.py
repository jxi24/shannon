"""A validation check with a known answer: at the central scale the prediction summed
over all bins must equal the analytic integral of the spectrum over the full range.
The expectation is stated in the spec before this runs; this script only reports."""
import json
import math
import os

with open("results/steps/predict/prediction.json") as fh:
    pred = json.load(fh)
with open(os.environ["SHANNON_PARAMS"]) as fh:
    params = json.load(fh)["parameters"]
slope, norm = params["slope"], params["norm"]
total = sum(b["value"] for b in pred["bins"])
lo, hi = pred["bins"][0]["lo"], pred["bins"][-1]["hi"]
exact = norm * (math.exp(-slope * lo) - math.exp(-slope * hi)) / slope
rel = abs(total - exact) / exact
with open(os.path.join(os.environ["SHANNON_OUT"], "check.json"), "w") as fh:
    json.dump({"passed": rel < 1e-9, "observed": {"relative_difference": rel}}, fh,
              indent=1, sort_keys=True)
