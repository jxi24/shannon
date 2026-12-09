"""A second method for the same number: the analytic Born result 4 pi alpha^2 / (3 s).
The tolerance comes from the spec, declared before the C++ step ran."""
import json
import math
import os

with open(os.environ["SHANNON_PARAMS"]) as fh:
    p = json.load(fh)["parameters"]
with open("results/steps/xsec/xsec.json") as fh:
    got = json.load(fh)
exact = 4 * math.pi * p["alpha"] ** 2 / (3 * p["sqrt_s"] ** 2) * p["gev2_to_pb"]
rel = abs(got["sigma_pb"] - exact) / exact
with open(os.path.join(os.environ["SHANNON_OUT"], "check.json"), "w") as fh:
    json.dump({"passed": rel < p["check_tolerance"],
               "observed": {"numerical_pb": got["sigma_pb"], "analytic_pb": exact,
                            "relative_difference": rel}}, fh, indent=1)
