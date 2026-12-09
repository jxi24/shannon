"""A stand-in for a theory calculation: an exponential spectrum at three scale choices.

Reads nothing; writes the central prediction and its scale envelope per bin. A real step
would call a fixed-order code or convolve a grid with a PDF set here.
"""
import json
import math
import os

# Physics parameters come from the manifest, never from a literal in this file.
with open(os.environ["SHANNON_PARAMS"]) as fh:
    params = json.load(fh)["parameters"]
slope, norm = params["slope"], params["norm"]
edges = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]


def integral(lo, hi, scale):
    k = slope * (1.0 + 0.08 * math.log(scale))
    return norm * scale ** -0.05 * (math.exp(-k * lo) - math.exp(-k * hi)) / k


bins = []
for lo, hi in zip(edges, edges[1:]):
    central, down, up = (integral(lo, hi, s) for s in (1.0, 0.5, 2.0))
    bins.append({"lo": lo, "hi": hi, "value": central,
                 "scale_down": min(central, down, up), "scale_up": max(central, down, up)})
out = os.environ["SHANNON_OUT"]
with open(os.path.join(out, "prediction.json"), "w") as fh:
    json.dump({"bins": bins}, fh, indent=1, sort_keys=True)
