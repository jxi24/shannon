"""Ratios of prediction to data for every nuclear sample the paper discusses, nominal and
with the running-width weights: integrated over all bins, per bin, and over the
sub-ranges the paper's sentences name (declared as nuclear_ranges in spec.yaml).

Sec. VI and Appendix F state these comparisons in words ("about 50% above the data",
"60-70% above ... reduces the excess to 10-20%", "about 15% below under the Delta
peak"); the repository has no code that computes them. "Integrated" means
sum(prediction x bin width) / sum(data x bin width) over the bins in range, a definition
this workflow chose.

Arguments: sample json files.
"""
import json
import os
import sys

import numpy as np

from common import params, write_json

p = params()
ranges = {}
for spec in p["nuclear_ranges"]:          # "sample|lo|hi|label"
    sample, lo, hi, label = spec.split("|")
    ranges.setdefault(sample, []).append((float(lo), float(hi), label))

res = {}
for path in sys.argv[1:]:
    r = json.load(open(path))
    name = os.path.basename(path)[:-len(".json")]
    data = np.asarray(r["data"], float)
    edges = np.asarray(r["edges"], float) if r["edges"] else np.arange(data.size + 1.0)
    width = np.diff(edges)
    entry = {"per_bin": {}, "ranges": {}}
    for key in ("nominal", "running_width"):
        pred = np.asarray(r["predictions"][key]["values"], float)
        entry["integrated_" + key] = float((pred * width).sum() / (data * width).sum())
        entry["per_bin"][key] = (pred / np.where(data != 0, data, np.nan)).tolist()
        for lo, hi, label in ranges.get(name, []):
            m = (edges[:-1] >= lo) & (edges[1:] <= hi)
            entry["ranges"].setdefault(label, {
                "lo": lo, "hi": hi, "bins": int(m.sum()),
                "data_fraction": float((data[m] * width[m]).sum() / (data * width).sum())})
            entry["ranges"][label][key] = (float((pred[m] * width[m]).sum()
                                                 / (data[m] * width[m]).sum())
                                           if m.any() else None)
    entry["edges"] = edges.tolist()
    res[name] = entry
write_json("nuclear_numbers.json", {"samples": res, "definitions": __doc__})
