"""The couplings the model derives from its inputs, as the UFO evaluates them, for the
pole parametrisation (the paper's "this work") and the Breit-Wigner one (Appendix E).

Writes couplings.json. These are the numbers the paper prints as h_D = 1.557,
G1 = 3.07, G2 = 1.22, C5A(0) = 1.27/1.271 (pole) and 1.18 (Breit-Wigner), h_D G1 and
h_D G2, g_piNN(0) and g_piNN at the pion pole, and the SU(6) estimate of Sec. III C.
"""
import math

from common import CARD, UFO, params, use_repo_paper_code, write_json

use_repo_paper_code()
from chieft.formfactors import FormFactors  # noqa: E402
from chieft.ufo import load_ufo, parameter_namespace, re_  # noqa: E402

p = params()
P, _, _ = load_ufo(UFO)
BW = {"MDelta": p["bw_MDelta"], "GamNPi": p["bw_GamNPi"], "GamNGam": p["bw_GamNGam"]}


def couplings(overrides):
    ns = parameter_namespace(P, CARD, overrides)
    r = {k: re_(ns[k]) for k in ("hD", "G1", "G2", "Kappa", "kPiDelta", "kGamDelta",
                                 "MDelta", "MNucleon", "MPiP", "fPi", "ga", "GamNPi",
                                 "GamNGam", "ee")}
    r["hD_G1"], r["hD_G2"] = r["hD"] * r["G1"], r["hD"] * r["G2"]
    # The propagator width of the semi-analytic code (chieft/model.py): the sum of the
    # partial widths; for the Breit-Wigner parameters this is the paper's Gamma_0.
    r["Gamma_total_semianalytic"] = r["GamNPi"] + r["GamNGam"]
    # C5A(0) = sqrt(2/3) h_D (paper Eq. C39); the plugin and formfactors.py use the same.
    r["C5A0"] = math.sqrt(2.0 / 3.0) * r["hD"]
    # Goldberger-Treiman g_piNN(0) = g_A m_N / f_pi (Eq. C22) and, through Eq. (C21),
    # its value at Q^2 = -m_pi^2 with the z-expansion F_A ratio of the model.
    r["gpiNN_0"] = r["ga"] * r["MNucleon"] / r["fPi"]
    ff = FormFactors(ns)
    r["gpiNN_pion_pole"] = r["gpiNN_0"] * ff.FA_ratio(-r["MPiP"] ** 2)
    r["gpiNN_GT_shortfall"] = 1.0 - r["gpiNN_0"] / r["gpiNN_pion_pole"]
    return r


pole, bw = couplings({}), couplings(BW)
# Sec. III C: the SU(6) estimate h_D = (3/5) sqrt(2) g_A and the width it implies through
# Eq. (43), with the same breakup momentum as the UFO's h_D (charged pion mass).
k, mN, mD, fpi = pole["kPiDelta"], pole["MNucleon"], pole["MDelta"], pole["fPi"]
hD_su6 = 0.6 * math.sqrt(2.0) * pole["ga"]
gamma_su6 = hD_su6 ** 2 * k ** 3 * (math.sqrt(k ** 2 + mN ** 2) + mN) / (12 * math.pi * fpi ** 2 * mD)

write_json("couplings.json", {
    "pole": pole, "breit_wigner": bw,
    "su6": {"hD": hD_su6, "Gamma_Npi_GeV": gamma_su6},
    "prescriptions": {k: p[k] for k in sorted(p) if k.startswith("rx_")},
    "not_computed": {"E2_M1": "the paper quotes E2/M1 = -2.45% for G2/G1 = 0.398 but neither "
                              "the paper nor the repository gives the formula used"}})
