"""Figs. A1 and A2: the nucleon electromagnetic form factors (Kelly) and the F1V that the
pi-pi and contact vertices carry, against the rho-dominance form and pion form-factor
data. The repository has no script for these two figures; this one is agent-written,
evaluating the form factors with the repository's chieft/formfactors.py from this
workflow's param card.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from common import CARD, UFO, out, params, use_repo_paper_code, write_json  # noqa: E402

use_repo_paper_code()
from chieft.formfactors import FormFactors  # noqa: E402
from chieft.ufo import load_ufo, parameter_namespace  # noqa: E402

p = params()
P, _, _ = load_ufo(UFO)
ff = FormFactors(parameter_namespace(P, CARD))
Q2 = np.linspace(0.0, p["figA_Q2_max_GeV2"], 201)
F = np.array([ff.dirac_pauli(q) for q in Q2])            # F1p, F1n, F2p, F2n
F1V = F[:, 0] - F[:, 1]
rho = np.array([ff.FrhoCT(q) for q in Q2])               # m_rho^2 / (m_rho^2 + Q^2)
write_json("form_factor_curves.json", {"Q2_GeV2": Q2.tolist(), "F1p": F[:, 0].tolist(),
                                       "F1n": F[:, 1].tolist(), "F2p": F[:, 2].tolist(),
                                       "F2n": F[:, 3].tolist(), "F1V": F1V.tolist(),
                                       "rho_dominance": rho.tolist()})

fig, ax = plt.subplots(figsize=(5, 4.75))
for i, lab in enumerate(("$F_1^p$", "$F_1^n$", "$F_2^p$", "$F_2^n$")):
    ax.plot(Q2, F[:, i], label=lab)
ax.set_xlabel("$Q^2$ [GeV$^2$]")
ax.set_ylabel("$F_i(Q^2)$")
ax.legend(frameon=False)
fig.savefig(out("figA1_em_form_factors.pdf"), metadata={"CreationDate": None})
plt.close(fig)

fig, ax = plt.subplots(figsize=(5, 4.75))
ax.plot(Q2, F1V, label="$F_1^V = F_1^p - F_1^n$")
ax.plot(Q2, rho, ls="--", label=r"$\rho$ dominance")
# TODO(unknown): the pion form-factor data of Fig. A2 (NA7, JLab F_pi, DESY reanalysis)
# are not in the repository; data/pion_ff_*.txt are placeholders of unknown format.
# Until real files and their format are known, the data are not drawn and this step
# refuses to finish, so a figure without the data cannot pass for Fig. A2.
for path in ("data/pion_ff_NA7.txt", "data/pion_ff_JLab.txt", "data/pion_ff_DESY_reanalysis.txt"):
    if open(path).read().startswith("PLACEHOLDER:"):
        raise SystemExit(f"{path} is a placeholder: Fig. A2 needs the real pion form-factor data")
ax.set_xlabel("$Q^2$ [GeV$^2$]")
ax.set_ylabel("$F(Q^2)$")
ax.legend(frameon=False)
fig.savefig(out("figA2_F1V_vs_rho.pdf"), metadata={"CreationDate": None})
plt.close(fig)
