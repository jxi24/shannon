"""Check: electromagnetic current conservation, q_mu J^mu = 0, for the hadronic current of
gamma(*) N -> pi N built from the UFO vertices (repository package chieft/photo.py, the
same semi-analytic evaluation that produces the paper's variant curves).

The paper states that every vertex is gauge invariant by construction and that the Ward
identity holds with F1V on the pion and contact vertices (Secs. IV, C 3), but shows no
numerical test. Evaluated for the four channels, at the W and Q^2 points declared in
spec.yaml, all spin states and pion angles of a 16-point grid, for the constant-width
model (the paper's "this work"). The running-width model is evaluated as well and its
value reported, without a pass criterion: Appendix E says the running width needs
gauge invariance restored, so it is not expected to pass.
"""
import numpy as np

from common import CARD, params, write_check, use_repo_paper_code

use_repo_paper_code()
from chieft import model, photo  # noqa: E402
from chieft.ufo import METRIC  # noqa: E402

p = params()
tol = p["tol_ward_rel"]
BW = {"MDelta": p["bw_MDelta"], "GamNPi": p["bw_GamNPi"], "GamNGam": p["bw_GamNGam"]}
models = {"pole_constant_width": model.load("pole", param_card=CARD),
          "bw_running_width": model.load("bw", param_card=CARD, overrides=BW)}


def worst(m, ch, W, Q2):
    kin = photo._cm_kinematics(m, ch, W, Q2)
    if kin is None:
        return None
    q, P, ks = kin
    MN, r = m["MNucleon"], 0.0
    for k, _ in photo._angles(m, ch, W, ks, 16):
        pp = P + q - k
        H = photo.current(ch, q, P, k, pp, m)
        for J in photo._spin_currents(H, P, pp, MN):
            qJ = abs(sum(METRIC[i, i] * q[i] * J[i] for i in range(4)))
            scale = max(np.max(np.abs(J)) * np.max(np.abs(q)), 1e-300)
            r = max(r, float(qJ / scale))
    return r


observed = {}
for name, m in models.items():
    observed[name] = {f"{ch} W={W} Q2={Q2}": worst(m, ch, W, Q2)
                      for ch in photo.CHANNELS for W in p["ward_W_points_GeV"]
                      for Q2 in p["ward_Q2_points_GeV2"]}
vals = [v for v in observed["pole_constant_width"].values() if v is not None]
write_check(bool(vals) and max(vals) <= tol,
            {"max_pole": max(vals) if vals else None, "points": observed},
            f"|q.J| / (max|J| max|q|) <= {tol} at every point, constant-width model")
