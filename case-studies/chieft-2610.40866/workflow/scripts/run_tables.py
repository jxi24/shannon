"""Semi-analytic tables from the UFO (the repository's free_nucleon/tables.py), for what
Sherpa cannot do: the running Delta width, rho/omega exchange and the Delta line shape.

    run_tables.py photo      -> photo_curves.csv
    run_tables.py cc         -> running_width_cc.csv
    run_tables.py nc         -> running_width_nc.csv
    run_tables.py electron   -> running_width_electron.csv

Physics inputs the repository keeps as module constants are set from the parameter
table first: the Breit-Wigner Delta parameters (chieft/model.py), the muon mass
(chieft/weak.py), the vector-meson couplings, cutoff, masses and alpha of
chieft/vecmeson.py, and the W cut of the CC table (tables.py). The numerical grids
(photon energies, E_nu points, W and Q^2 grids, integration nodes) stay as written in
the repository.
"""
import functools
import math
import os
import sys
from multiprocessing import Pool

from common import CARD, out, params, use_repo_paper_code

use_repo_paper_code("free_nucleon")
import tables  # noqa: E402
from chieft import model, vecmeson, weak  # noqa: E402

which = sys.argv[1]
p = params()

# every model the tables build reads this workflow's card
model.load = functools.partial(model.load, param_card=CARD)
model.BREIT_WIGNER.update({"MDelta": p["bw_MDelta"], "GamNPi": p["bw_GamNPi"],
                           "GamNGam": p["bw_GamNGam"]})
weak.MMU = p["MMU"]
if which == "photo":
    vecmeson.MN, vecmeson.MPI, vecmeson.LAMBDA = p["MNucleon"], p["MPi0"], p["LambdaFF"]
    # vecmeson.py uses its own 1/alpha (137.035999), not the param card's aEWM1:
    # kept as a separate parameter so the manifest shows both values.
    vecmeson.EE = math.sqrt(4 * math.pi / p["vecmeson_inv_alpha"])
    G, F, K, m = p["vm_omega_GFKm"]
    vecmeson.OMEGA = dict(G=G, F=F, K=K, m=m)
    G, F_rho0, K, m = p["vm_rho0_GFKm"]
    vecmeson.RHO0 = dict(G=G, F=F_rho0, K=K, m=m)
    G, K, m = p["vm_rhoc_GKm"]
    vecmeson.RHOC = dict(G=G, F=math.sqrt(2) * F_rho0, K=K, m=m)   # as vecmeson.py: sqrt(2) F(rho0)
    vecmeson.EXCHANGES = {"ppi0": [vecmeson.OMEGA, vecmeson.RHO0],
                          "npi0": [vecmeson.OMEGA, dict(vecmeson.RHO0, F=-F_rho0)],
                          "npip": [vecmeson.RHOC], "ppim": [vecmeson.RHOC]}
tables.OUT = os.path.dirname(out("x"))
jobs = int(os.environ.get("CHIEFT_JOBS", max(1, (os.cpu_count() or 2) // 2)))


def cc_table(pool):
    """tables.cc_table with the W cut from the parameter table (the repository writes 1.4)."""
    js = [(ch, E, wm, False) for wm in (p["W_cut_free_GeV"], None)
          for ch in weak.CC_CHANNELS for E in tables.ENU]
    tables.width_table(pool, "running_width_cc.csv", js)


with Pool(jobs) as pool:
    {"photo": tables.photo_table, "cc": cc_table, "nc": tables.nc_table,
     "electron": tables.electron_table}[which](pool)
