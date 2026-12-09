"""Pseudo-data: the truth PDF at log-spaced x, fluctuated by its uncertainty (a "level 1"
closure test). The fluctuations use the step's seed, so a rerun reproduces them."""
import json
import os

import numpy as np

from toypdf import xuv

with open(os.environ["SHANNON_PARAMS"]) as fh:
    p = json.load(fh)["parameters"]
rng = np.random.default_rng(int(os.environ["SHANNON_SEED"]))
x = np.geomspace(p["x_min"], p["x_max"], int(p["n_points"]))
truth = xuv(x, p["truth_a"], p["truth_b"], p["valence_number"])
err = p["rel_err"] * truth
value = truth + err * rng.standard_normal(x.size)
with open(os.path.join(os.environ["SHANNON_OUT"], "data.json"), "w") as fh:
    json.dump({"x": x.tolist(), "value": value.tolist(), "error": err.tolist()}, fh,
              indent=1)
