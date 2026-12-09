"""Check (HVR W3): in every distribution the paper shows, the Monte Carlo statistical
uncertainty of the nominal prediction is below the data uncertainty in every bin.

The sample files are the command-line arguments. The data uncertainty is the square
root of the covariance diagonal NUISANCE provides; the prediction's is the stat_err
run_nuclear.py writes. The paper states neither the event counts' adequacy nor any MC
uncertainty.
"""
import json
import os
import sys

import numpy as np

from common import params, write_check

params()
observed, ok = {}, True
for path in sys.argv[1:]:
    r = json.load(open(path))
    d_err = np.sqrt(np.clip(np.diag(np.asarray(r["data_cov"], float)), 0, None))
    mc_err = np.asarray(r["predictions"]["nominal"]["stat_err"], float)
    bad = [int(i) for i in np.nonzero(mc_err > d_err)[0]]
    ratio = mc_err / np.where(d_err > 0, d_err, np.inf)
    observed[os.path.basename(path)] = {"bins": int(d_err.size), "bins_failing": bad,
                                        "max_mc_over_data_err": float(np.max(ratio))}
    ok = ok and not bad
write_check(ok, observed, "MC stat error < data error in every bin of every sample shown")
