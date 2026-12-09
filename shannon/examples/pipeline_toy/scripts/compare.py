"""Compare the prediction with the measurement: chi-square, with the scale envelope as a
theory uncertainty, and a plot. Reads only the two declared inputs."""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

out = os.environ["SHANNON_OUT"]
with open("results/steps/predict/prediction.json") as fh:
    pred = json.load(fh)["bins"]
data = []
with open("data/measurement.csv") as fh:
    for row in csv.reader(l for l in fh if not l.startswith("#")):
        data.append([float(x) for x in row])

chi2 = 0.0
for p, (lo, hi, value, err) in zip(pred, data):
    theory = 0.5 * (p["scale_up"] - p["scale_down"])
    chi2 += (p["value"] - value) ** 2 / (err ** 2 + theory ** 2)
ndof = len(data)
with open(os.path.join(out, "chi2.json"), "w") as fh:
    json.dump({"chi2": chi2, "ndof": ndof, "chi2_ndof": chi2 / ndof}, fh, indent=1,
              sort_keys=True)

x = [0.5 * (d[0] + d[1]) for d in data]
fig, ax = plt.subplots(figsize=(5, 3.6))
ax.errorbar(x, [d[2] for d in data], yerr=[d[3] for d in data], fmt="o", color="k",
            label="measurement")
ax.step([p["lo"] for p in pred] + [pred[-1]["hi"]],
        [p["value"] for p in pred] + [pred[-1]["value"]], where="post", label="prediction")
ax.fill_between([p["lo"] for p in pred] + [pred[-1]["hi"]],
                [p["scale_down"] for p in pred] + [pred[-1]["scale_down"]],
                [p["scale_up"] for p in pred] + [pred[-1]["scale_up"]], step="post", alpha=0.3)
ax.set_xlabel("x")
ax.set_ylabel("events per bin")
ax.set_yscale("log")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(out, "spectrum.png"), dpi=120, metadata={"Software": None})
