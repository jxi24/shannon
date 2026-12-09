"""Scratch generator for review-2610.40866/workflow/spec.yaml (not part of the review)."""
import glob
import os
import re

import yaml

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workflow")
os.chdir(W)
SRC = "AchillesGen/ChiEFT (github.com/AchillesGen/ChiEFT), commit 867c853c7b4a8ce9932a8677c3184e4385b74049"
ZERO = "0" * 64

# ---------------------------------------------------------------- card parameters
ptext = open("chieft/ChiEFT_UFO/parameters.py").read()
ext = []
for m in re.finditer(r"(\w+) = Parameter\(name = '(\w+)',\s*nature = 'external',.*?lhablock = '(\w+)',\s*lhacode = \[ ([\d, ]+) \]", ptext, re.S):
    ext.append((m.group(2), m.group(3).upper(), tuple(int(x) for x in m.group(4).split(","))))
card = {}
block = None
for line in open("chieft/param_card.dat"):
    b = line.split("#")[0].split()
    if not b:
        continue
    if b[0].upper() == "BLOCK":
        block = b[1].upper()
    elif b[0].upper() == "DECAY":
        block = None
        card[("DECAY", (int(b[1]),))] = float(b[2])
    elif block:
        try:
            card[(block, tuple(int(x) for x in b[:-1]))] = float(b[-1])
        except ValueError:
            pass
DELTA_W = ("WDeltaPP", "WDeltaP", "WDelta0", "WDeltaM")
card_params = {}
for name, blk, code in ext:
    v = card[(blk, code)]
    key = "WDelta" if name in DELTA_W else name
    if key in card_params and card_params[key] != v:
        raise SystemExit(f"{key}: two values")
    v = int(v) if v == int(v) and abs(v) < 1e6 else v
    card_params[key] = v
print(len(ext), "external UFO parameters")

params = dict(card_params)
params.update({
    # Breit-Wigner variant (chieft/model.py BREIT_WIGNER; paper App. E)
    "bw_MDelta": 1.232, "bw_GamNPi": 0.117, "bw_GamNGam": 0.00066,
    # t-channel vector mesons (chieft/vecmeson.py, from paper ref. [34] Eqs. (15)-(16))
    "vm_omega_GFKm": [0.2804, 21.11, -0.17, 0.78257],
    "vm_rho0_GFKm": [0.1161, 2.6, 6.3, 0.7685],
    "vm_rhoc_GKm": [0.0906, 6.3, 0.7665],
    "vecmeson_inv_alpha": 137.035999,
    # free-nucleon kinematics and Sherpa settings (free_nucleon/sherpa_scan.py)
    "W_cut_free_GeV": 1.4,
    "sherpa_cc_seeds": [1, 2],
    "photo_nucleon_beam_energy_GeV": 0.938273,
    # nuclear runs (paper/nuclear/run_nuclear.py defaults, cards, analyses.yml)
    "n_events_per_experiment": 500000,
    "nucleons_per_CH": 13,
    "uboone_ncpi0_divisor": 40,
    "miniboone_q2_data_scale": 1000000.0,
    "beam_energy_e12C_560_MeV": 560, "beam_energy_e12C_961_MeV": 961,
    "beam_energy_e12C_1299_MeV": 1299, "beam_energy_e16O_880_MeV": 880,
    # prescriptions (the paper states a rule, not a number)
    "rx_delta_width_scheme": "complex-mass scheme with a constant width at the pole values (Sec. III A). Sherpa reads WDelta from the DECAY block; the semi-analytic code (chieft/model.py) uses GamNPi + GamNGam instead",
    "rx_delta_propagator": "Rarita-Schwinger propagator with off-shell parameter A = -1, Eq. (33) (UFO parameter AD)",
    "rx_piNDelta_coupling": "gauge-invariant (Pascalutsa) coupling, Eq. (42); h_D from Gamma(Delta -> N pi) by Eq. (43), breakup momentum with the charged-pion mass (UFO kPiDelta)",
    "rx_gammaNDelta_coupling": "Eq. (46) without its Coulomb term (footnote 4); G1, G2 from Gamma(Delta -> N gamma) by Eq. (47) and G2overG1",
    "rx_nucleon_vector_ff": "Kelly parametrisation (paper ref. [83]) with the Galster neutron electric form factor, block CHIEFTKELLY",
    "rx_nucleon_axial_ff": "z-expansion fit to deuterium data (paper ref. [84]); only the shape F_A(Q2)/F_A(0) is used, normalised to g_A (Eq. C14)",
    "rx_induced_pseudoscalar": "PCAC and pion-pole dominance, Eq. (C12); not a free parameter",
    "rx_NDelta_vector_ff": "CVC modified dipole, Eq. (C31), M_V^2 = MV2ND",
    "rx_NDelta_axial_ff": "Paschos-Lalakulich shape, Eq. (C40), M_A = sqrt(MADeltaSq); C5A(0) = sqrt(2/3) h_D (Eq. C39); C3A = C4A = 0; C6A from PCAC (Eq. C41)",
    "rx_offshell_delta_regulator": "Lambda^4 / (Lambda^4 + (p_Delta^2 - m_Delta^2)^2) on the piNDelta vertex, Eq. (C45), Lambda = LambdaFF",
    "rx_contact_axial_ff": "rho dominance evaluated at Q^2 (Eq. C28), m_rho = MRhoCT",
    "rx_piNN_vertex": "point-like, Goldberger-Treiman g_piNN = g_A m_N / f_pi (Ohta prescription, Sec. IV)",
    "rx_nc_weak_mixing": "Sw2FF enters only the NC form-factor combinations (FZ1p, FZ1pi, FZ2p, FZ2n); every other coupling uses the UFO's own sw2 = 1 - MW^2/MZ^2, with MW derived from MZ, G_F and alpha",
    "rx_running_width": "Gamma(W) = Gamma0 (k/k0)^3 (m_Delta/W), k with the neutral-pion mass, zero below threshold (chieft/model.py); semi-analytic code only; applied to Achilles events as a per-event weight by hard-process channel (nuclear/running_width.py)",
    "rx_nuclear_model": "spectral functions (Achilles QESpectral and RES_Spectral_Func with the Achilles data files), Achilles intranuclear cascade, no two-body currents, Sherpa matrix elements through the SherpaFull backend",
    "rx_cascade_probability": "Cylinder",
    # tolerances and settings of checks: (agent) = chosen by the agent writing this workflow
    "ufo_expected_vertices": 190,           # ExportUFO.nb, section 4
    "ufo_expected_form_factors": 35,        # ExportUFO.nb, section 4
    "tol_param_card_rel": 1.0e-6,           # (agent)
    "tol_width_formula_rel": 1.0e-6,        # (agent)
    "tol_ref34_rel": 0.03,                  # paper Sec. III D: "within about three percent"
    "ref34_hD_G1": 4.63, "ref34_hD_G2": 1.84,               # paper Sec. III D, quoting ref. [34]
    "ref37_C5A0": 1.14, "ref37_C5A0_unc": 0.07,             # paper Sec. V B / App. E, quoting ref. [37]
    "tol_ff_match_rel": 1.0e-6,             # (agent)
    "tol_ward_rel": 1.0e-8,                 # (agent)
    "ward_W_points_GeV": [1.1, 1.232, 1.4],  # (agent)
    "ward_Q2_points_GeV2": [0.0, 0.1, 0.5],  # (agent)
    "tol_sherpa_rel_err": 0.005,            # (agent)
    "check_sigma_floor_frac": 0.01,         # (agent)
    "tol_semianalytic_vs_sherpa_rel": 0.01,  # paper App. E: "to within one percent"
    "numbers_photo_data_bin_GeV": 0.01,     # (agent)
    "numbers_photo_range_GeV": [0.14, 0.6],  # x range of free_nucleon/figures.py
    "numbers_tail_egamma_GeV": 0.5,         # paper Sec. V A
    "numbers_unitarity_egamma_GeV": 0.31,   # paper App. E 1
    "numbers_lineshape_tail_egamma_GeV": 0.4,  # paper App. E 1
    "figA_Q2_max_GeV2": 2.0,                # x range of Figs. A1, A2
    "nuclear_ranges": [
        "MINERvA_CC1pi0_XSec_1DWexp_nu|1.4|1.8|above_W_1p4",               # paper Sec. VI C, Fig. 4 caption
        "MINERvA_CC1pi0_XSec_1DWexp_nu|1.1|1.4|delta_peak_AGENT_RANGE",    # (agent) paper: "under the Delta peak"
        "MINERvA_CC1pi0_XSec_1DQ2_nu|0|2|paper_range",                     # paper Sec. VI C
        "T2K_CC1pip_CH_XSec_1DQ2_nu|0|2|paper_range",                      # paper Sec. VI C
        "MicroBooNE_NCpi0_XSec_XpPpi0_nu|0.36|0.51|remaining_excess",      # paper Sec. VI C
        "MicroBooNE_NCpi0_XSec_XpCosThetaPi0_nu|-1|0|backward_AGENT_RANGE",  # (agent) paper: "backward angles"
        "MiniBooNE_CC1pip_XSec_1DQ2_nu|0|1.5|paper_range",                 # paper App. F
    ],
})

# ---------------------------------------------------------------- inputs
ufo = sorted(glob.glob("chieft/ChiEFT_UFO/*.py"))
REPOFILES = {
    "chieft/ChiEFT.fr": "FeynRules model file",
    "chieft/ExportUFO.nb": "notebook that writes the UFO and the param card",
    "chieft/feynrules/feynrules-2.3.49-chieft.patch": "patch to FeynRules 2.3.49 (also part of the feynrules image)",
    "chieft/param_card.dat": "the shipped param card: template for the derived card, and reference for param_card_matches_repo",
    "chieft/paper/free_nucleon/sherpa/photo.yaml": "Sherpa run-card template, photoproduction",
    "chieft/paper/free_nucleon/sherpa/cc.yaml": "Sherpa run-card template, CC single pion",
    "chieft/paper/nuclear/analyses.yml": "NUISANCE samples per experiment, normalisation conventions",
    "chieft/paper/nuclear/FormFactors.yml": "Achilles form-factor file named by every nuclear card",
}
for f in ufo:
    REPOFILES[f] = "shipped UFO 2.0 model (generated by ExportUFO.nb)"
for f in sorted(glob.glob("chieft/paper/free_nucleon/data/*.csv")):
    REPOFILES[f] = "free-nucleon data as shipped (SAID exports, A2-derived gamma n -> n pi0, ANL/BNL incl. Wilkinson re-analysis); sources in the file header"
for f in sorted(glob.glob("chieft/paper/nuclear/cards/*.yml")):
    REPOFILES[f] = "Achilles run card"
for f in sorted(glob.glob("chieft/paper/nuclear/flux/*.dat")):
    REPOFILES[f] = "neutrino flux as shipped in the repository"
for f in sorted(glob.glob("chieft/paper/nuclear/smearing/*.csv")):
    REPOFILES[f] = "MicroBooNE NCpi0 Wiener-SVD A_C matrix as shipped"
inputs = [{"path": f, "origin": "human", "source": SRC, "description": d} for f, d in REPOFILES.items()]
PLACE = {
    "data/pion_ff_NA7.txt": "Amendolia et al. (NA7), Nucl. Phys. B 277, 168 (1986); paper ref. [149]",
    "data/pion_ff_JLab.txt": "Huber et al. (JLab F_pi), Phys. Rev. C 78, 045203 (2008), arXiv:0809.3052; paper ref. [150]",
    "data/pion_ff_DESY_reanalysis.txt": "DESY data (paper refs. [151,152]) as reanalysed in Huber et al. 2008 (ref. [150])",
}
for f, s in PLACE.items():
    inputs.append({"path": f, "origin": "external", "source": s,
                   "description": "PLACEHOLDER: not in the repository; content is one line naming the real file"})

# ---------------------------------------------------------------- steps
CARD = "results/steps/param_card/param_card.dat"
CH = "chieft/paper/chieft/"
PKG_ALL = [CH + m for m in ("__init__.py", "ufo.py", "formfactors.py", "model.py", "photo.py",
                            "vecmeson.py", "weak.py")]
BW = ["bw_MDelta", "bw_GamNPi", "bw_GamNGam"]
VM = ["vm_omega_GFKm", "vm_rho0_GFKm", "vm_rhoc_GKm", "vecmeson_inv_alpha", "MNucleon",
      "MPi0", "LambdaFF"]
steps = []


def step(name, kind, env, run, *, code=(), args=None, uses=(), inputs=(), outputs=(),
         scratch=(), seed=None, deterministic=None, origin=None, description=None,
         expect=None):
    s = {"name": name, "kind": kind, "environment": env, "run": run}
    if description:
        s["description"] = " ".join(description.split())
    if code:
        s["code"] = list(code)
    if args:
        s["args"] = list(args)
    if uses:
        s["uses"] = sorted(set(uses))
    if inputs:
        s["inputs"] = list(inputs)
    s["outputs"] = [f"results/steps/{name}/{o}" for o in outputs]
    if scratch:
        s["scratch"] = [f"results/steps/{name}/{o}" for o in scratch]
    if seed is not None:
        s["seed"] = seed
    if deterministic is not None:
        s["deterministic"] = deterministic
    if origin:
        s["origin"] = origin
    if expect:
        s["expect"] = " ".join(expect.split())
    steps.append(s)


C = ["scripts/common.py"]

# ---- the model
step("export_ufo", "calculate", "feynrules", "scripts/export_ufo.sh",
     inputs=["chieft/ChiEFT.fr", "chieft/ExportUFO.nb", "chieft/feynrules/feynrules-2.3.49-chieft.patch"],
     outputs=["ChiEFT_UFO.tar.gz", "param_card.dat", "ExportUFO.evaluated.nb", "export.log"],
     description="Chiral Lagrangian -> patched FeynRules -> UFO 2.0 and param card, by evaluating ExportUFO.nb (Mathematica 14.3).")
step("ufo_regeneration", "check", "py", "scripts/check_ufo_regeneration.py", code=C,
     uses=["ufo_expected_vertices", "ufo_expected_form_factors"],
     inputs=["results/steps/export_ufo/ChiEFT_UFO.tar.gz", "results/steps/export_ufo/param_card.dat",
             "chieft/param_card.dat"] + ufo,
     outputs=["check.json"],
     expect="""The UFO regenerated from ChiEFT.fr has 190 vertices and 35 form factors, contains no
     'Derivative' or 'HC[' in vertices.py (the counts ExportUFO.nb says to expect), and every
     *.py file is byte-identical to the shipped chieft/ChiEFT_UFO at commit 867c853; the
     regenerated param_card.dat has the same values as the shipped one.""")
step("param_card", "derive", "py", "scripts/make_param_card.py", code=C + [CH + "__init__.py", CH + "ufo.py"],
     uses=list(card_params), inputs=["chieft/param_card.dat"] + ufo, outputs=["param_card.dat"],
     description="The param card every physics step reads, written from the parameter table (template: the shipped card).")
step("param_card_matches_repo", "check", "py", "scripts/check_param_card.py",
     code=C + [CH + "__init__.py", CH + "ufo.py"], uses=["tol_param_card_rel"],
     inputs=[CARD, "chieft/param_card.dat"], outputs=["check.json"],
     expect="""The derived param card has exactly the entries of the shipped chieft/param_card.dat
     and every value agrees within relative 1e-6, i.e. the parameter table holds the values the
     paper's runs used.""")
step("derived_couplings", "calculate", "py", "scripts/derived_couplings.py",
     code=C + [CH + "__init__.py", CH + "ufo.py", CH + "formfactors.py"],
     uses=BW + [k for k in params if k.startswith("rx_") and k != "rx_cascade_probability"],
     inputs=[CARD] + ufo, outputs=["couplings.json"],
     description="h_D, G1, G2, C5A(0), g_piNN for the pole and Breit-Wigner parameters, and the SU(6) estimate, as the UFO derives them.")
step("width_formula_closure", "check", "py", "scripts/check_width_formulas.py", code=C,
     uses=["tol_width_formula_rel"], inputs=["results/steps/derived_couplings/couplings.json"],
     outputs=["check.json"],
     expect="""Eq. (43) and Eq. (47) as printed in the paper, evaluated with the h_D, G1 and G2 the UFO
     derives, return GamNPi and GamNGam within relative 1e-6, for the pole and for the
     Breit-Wigner parameters.""")
step("ref34_coupling_benchmark", "check", "py", "scripts/check_published_couplings.py", code=C,
     args=["ref34"], uses=["tol_ref34_rel", "ref34_hD_G1", "ref34_hD_G2"],
     inputs=["results/steps/derived_couplings/couplings.json"], outputs=["check.json"],
     expect="""h_D G1 and h_D G2 (pole parameters) each agree with fit set 1 of ref. [34]
     (4.63 and 1.84) within relative 0.03 ("within about three percent", Sec. III D).""")
step("c5a_breit_wigner_vs_ref37", "check", "py", "scripts/check_published_couplings.py", code=C,
     args=["ref37"], uses=["ref37_C5A0", "ref37_C5A0_unc"],
     inputs=["results/steps/derived_couplings/couplings.json"], outputs=["check.json"],
     expect="""C5A(0) = sqrt(2/3) h_D with h_D from the Breit-Wigner width lies inside 1.14 +- 0.07,
     the fit of ref. [37] ("consistent with their fit", Sec. V B).""")
step("achilles_formfactors_match_card", "check", "py", "scripts/check_achilles_formfactors.py",
     code=C + [CH + "__init__.py", CH + "ufo.py"], uses=["tol_ff_match_rel"],
     inputs=[CARD, "chieft/paper/nuclear/FormFactors.yml"], outputs=["check.json"],
     expect="""Every Kelly coefficient, mu_p, mu_n, the z-expansion t_cut, t_0 and coefficients,
     MaDeltaSq and MvSq in paper/nuclear/FormFactors.yml equal the param card's values within
     relative 1e-6.""")
for env in ("sherpa", "achilles"):
    step(f"{env}_model_provenance", "check", env, "scripts/check_sherpa_model.py",
         code=C + ["chieft/sherpa/FormFactors.C", "chieft/sherpa/build_model.sh"],
         inputs=ufo, outputs=["check.json"],
         expect=f"""The ChiEFT Sherpa model library in the {env} image was built by
         sherpa/build_model.sh from this workflow's FormFactors.C: the FormFactors.C in the image's
         ChiEFT_UFO/.sherpa build tree has the declared sha256.""")
step("ward_identity_photon", "check", "py", "scripts/check_ward_identity.py",
     code=C + PKG_ALL, uses=BW + ["tol_ward_rel", "ward_W_points_GeV", "ward_Q2_points_GeV2"],
     inputs=[CARD] + ufo, outputs=["check.json"],
     expect="""For gamma(*) N -> pi N in all four channels, at W = 1.1, 1.232, 1.4 GeV and
     Q^2 = 0, 0.1, 0.5 GeV^2, every pion angle of a 16-point grid and every nucleon spin state,
     the constant-width hadronic current built from the UFO satisfies
     |q.J| / (max|J| max|q|) <= 1e-8.""")

# ---- free nucleon
SH_USES = ["MNucleon", "MPi0", "MPiP", "MMU", "W_cut_free_GeV", "sherpa_cc_seeds",
           "photo_nucleon_beam_energy_GeV"]
for kind in ("photo", "cc"):
    step(f"sherpa_{kind}", "calculate", "sherpa", "scripts/run_sherpa_scan.py", args=[kind],
         code=C + ["chieft/paper/free_nucleon/sherpa_scan.py", CH + "__init__.py"],
         uses=SH_USES, inputs=[CARD, f"chieft/paper/free_nucleon/sherpa/{kind}.yaml"],
         outputs=[f"sherpa_{kind}.csv", "sherpa_runs.tar.gz"], scratch=["sherpa_runs.tar.gz"],
         description={"photo": "gamma N -> pi N total cross sections, four channels, constant Delta width (Figs. 1, 2, A4).",
                      "cc": "nu_mu N -> mu- N' pi, three channels, W < 1.4 GeV, average of two seeds (Figs. 3, A5)."}[kind])
step("sherpa_integration_convergence", "check", "py", "scripts/check_sherpa_convergence.py", code=C,
     uses=["tol_sherpa_rel_err", "check_sigma_floor_frac"],
     inputs=["results/steps/sherpa_photo/sherpa_photo.csv", "results/steps/sherpa_cc/sherpa_cc.csv"],
     outputs=["check.json"],
     expect="""In every channel of both Sherpa scans, every point with a cross section at least
     0.01 of the channel's maximum has err/sigma <= 0.005 (photo: Sherpa's integration error;
     CC: the standard error of the two seeds).""")
TAB_USES = BW + VM + ["MMU", "W_cut_free_GeV"]
for kind, outname in (("photo", "photo_curves.csv"), ("cc", "running_width_cc.csv"),
                      ("nc", "running_width_nc.csv"), ("electron", "running_width_electron.csv")):
    step(f"tables_{kind}", "calculate", "py", "scripts/run_tables.py", args=[kind],
         code=C + ["chieft/paper/free_nucleon/tables.py"] + PKG_ALL, uses=TAB_USES,
         inputs=[CARD] + ufo, outputs=[outname],
         description={"photo": "Semi-analytic photoproduction variants: base, no_ff, vec, bw, delta_const, delta_k3, bw_formula (Figs. 2, A3, A4).",
                      "cc": "CC running-width factor w(E_nu) = sigma(BW, running) / sigma(pole, constant), with and without W < 1.4 GeV (Fig. A5, nuclear thin lines).",
                      "nc": "NC running-width factor w(E_nu), neutrinos and antineutrinos (Fig. 6 thin lines).",
                      "electron": "Virtual-photon responses S_T, S_L of both models on a (W, Q^2) grid (Fig. 7 thin lines)."}[kind])
step("semianalytic_vs_sherpa", "check", "py", "scripts/check_semianalytic_vs_sherpa.py", code=C,
     uses=["tol_semianalytic_vs_sherpa_rel", "check_sigma_floor_frac"],
     inputs=["results/steps/sherpa_photo/sherpa_photo.csv", "results/steps/tables_photo/photo_curves.csv"],
     outputs=["check.json"],
     expect="""For each of the four photoproduction channels, at every Sherpa point inside the
     table's energy range with sigma >= 0.01 of the channel maximum, the semi-analytic `base`
     curve (linearly interpolated) agrees with Sherpa within relative 0.01 (App. E: "reproduces
     the Sherpa scan to within one percent").""")
FREE_DATA = sorted(glob.glob("chieft/paper/free_nucleon/data/*.csv"))
step("free_nucleon_numbers", "compare", "py", "scripts/free_nucleon_numbers.py", code=C,
     uses=["numbers_photo_data_bin_GeV", "numbers_photo_range_GeV", "numbers_tail_egamma_GeV",
           "numbers_unitarity_egamma_GeV", "numbers_lineshape_tail_egamma_GeV", "W_cut_free_GeV"],
     inputs=["results/steps/sherpa_photo/sherpa_photo.csv", "results/steps/sherpa_cc/sherpa_cc.csv",
             "results/steps/tables_photo/photo_curves.csv", "results/steps/tables_cc/running_width_cc.csv"] + FREE_DATA,
     outputs=["numbers.json"],
     description="The ratios, shifts and values Sec. V and App. E quote in words, under definitions written in the script.")
step("figures_free_nucleon", "plot", "py", "scripts/plot_free_nucleon.py",
     code=C + ["chieft/paper/free_nucleon/figures.py", CH + "__init__.py", CH + "style.py"],
     inputs=["results/steps/sherpa_photo/sherpa_photo.csv", "results/steps/sherpa_cc/sherpa_cc.csv",
             "results/steps/tables_photo/photo_curves.csv", "results/steps/tables_cc/running_width_cc.csv"] + FREE_DATA,
     outputs=["fig1_photoprod_channels.pdf", "fig2_photoprod_pi0p.pdf", "fig3_cc1pi_channels.pdf",
              "figA3_lineshape.pdf", "figA4_photoprod_channels_appendix.pdf", "figA5_cc1pi_appendix.pdf",
              "unreported_photoprod_piNDelta_ff.pdf"])
step("figures_form_factors", "plot", "py", "scripts/plot_form_factors.py",
     code=C + [CH + "__init__.py", CH + "ufo.py", CH + "formfactors.py"], uses=["figA_Q2_max_GeV2"],
     inputs=[CARD] + ufo + list(PLACE), outputs=["form_factor_curves.json", "figA1_em_form_factors.pdf",
                                                "figA2_F1V_vs_rho.pdf"],
     description="Figs. A1 and A2; no script for them exists in the repository (agent-written).")

# ---- nuclear
ana = yaml.safe_load(open("chieft/paper/nuclear/analyses.yml"))
SHOWN = {"MINERvA_CC1pi0_XSec_1DWexp_nu", "MINERvA_CC1pi0_XSec_1DPPi0MassDelta_nu",
         "MINERvA_CC1pi0_XSec_1DTpi_nu", "MINERvA_CC1pi0_XSec_1DQ2_nu",
         "T2K_CC1pip_CH_XSec_1Dppi_nu", "T2K_CC1pip_CH_XSec_1DQ2_nu",
         "T2K_CC1pipNp_CH_XSec_1DdpTT_nu", "T2K_CC1pipNp_CH_XSec_1DpN_nu",
         "MicroBooNE_NCpi0_XSec_XpPpi0_nu", "MicroBooNE_NCpi0_XSec_XpCosThetaPi0_nu",
         "ElectronData_6_12_0.560_36.000_Barreau:1983ht", "ElectronData_6_12_0.560_60.000_Barreau:1983ht",
         "ElectronData_6_12_0.961_37.500_Sealock:1989nx", "ElectronData_6_12_1.299_37.500_Sealock:1989nx",
         "MiniBooNE_CC1pip_XSec_1DTpi_nu", "MiniBooNE_CC1pi0_XSec_1Dppi0_nu",
         "MINERvA_CC1pip_XSec_1DTpi_nu_2017", "MINERvA_CC1pip_XSec_1DQ2_nu_2017"}
DISCUSSED = SHOWN | {"MiniBooNE_CC1pip_XSec_1DQ2_nu"}
SN = {"MINERvA": "minerva", "MicroBooNE_CC": "microboone_cc", "T2K": "t2k", "MiniBooNE": "miniboone",
      "MicroBooNE_NCpi0": "microboone_ncpi0", "e12C_560": "e12c_560", "e12C_961": "e12c_961",
      "e12C_1299": "e12c_1299", "e16O_880": "e16o_880"}
NOT_IN_PAPER = {"MicroBooNE_CC", "e16O_880"}
sample_files, all_files = [], []
TABLES = [f"results/steps/tables_{k}/running_width_{k}.csv" for k in ("cc", "nc", "electron")]
for exp in ana["experiments"]:
    n, s = exp["name"], SN[exp["name"]]
    card_text = open(os.path.join("chieft/paper/nuclear", exp["card"])).read()
    flux = sorted("chieft/paper/nuclear/" + f for f in re.findall(r"Histogram:\s*(\S+)", card_text))
    uses = ["n_events_per_experiment", "rx_cascade_probability"]
    if f"beam_energy_{n}_MeV" in params:
        uses.append(f"beam_energy_{n}_MeV")
    note = " Not shown in the paper; the repository runs it by default (make events)." if n in NOT_IN_PAPER else ""
    step(f"generate_{s}", "generate", "achilles", "scripts/generate_achilles.py", args=[n],
         code=C + ["chieft/paper/nuclear/run_nuclear.py"], uses=uses,
         inputs=[CARD, "chieft/paper/nuclear/analyses.yml", "chieft/paper/nuclear/" + exp["card"],
                 "chieft/paper/nuclear/FormFactors.yml"] + flux,
         outputs=["card.yml", f"work/events/{n}.hepmc.gz", f"work/runs/{n}/run.yml",
                  f"work/runs/{n}/achilles.log"],
         scratch=[f"work/events/{n}.hepmc.gz"], seed=42,
         description=f"Achilles + Sherpa (ChiEFT) NuHepMC events for {n}; seed 42 for every experiment, as run_nuclear.py's default.{note}")
    smear = [f"chieft/paper/nuclear/{v}" for k, v in ana.get("smearing", {}).items() if k in exp["samples"]]
    outs = [x.replace(":", "_") + ".json" for x in exp["samples"]]
    step(f"nuisance_{s}", "select", "nuisance", "scripts/analyze_nuisance.py", args=[n, f"generate_{s}"],
         code=C + ["chieft/paper/nuclear/run_nuclear.py", "chieft/paper/nuclear/nuisance.py",
                   "chieft/paper/nuclear/running_width.py"],
         uses=["nucleons_per_CH", "uboone_ncpi0_divisor", "miniboone_q2_data_scale"],
         inputs=[f"results/steps/generate_{s}/work/events/{n}.hepmc.gz", "chieft/paper/nuclear/analyses.yml"]
                + TABLES + smear,
         outputs=outs,
         description=f"NUISANCE selection and binning of {n}: data, covariance, nominal and running-width predictions.{note}")
    for x, o in zip(exp["samples"], outs):
        path = f"results/steps/nuisance_{s}/{o}"
        all_files.append(path)
        if x in DISCUSSED:
            sample_files.append((x, path))
shown_files = [p for x, p in sample_files if x in SHOWN]
step("mc_stat_vs_data", "check", "py", "scripts/check_mc_stat.py", code=C, args=shown_files,
     inputs=shown_files, outputs=["check.json"],
     expect="""In every bin of every distribution shown in Figs. 4-7 and A6, the statistical
     uncertainty of the nominal prediction is smaller than the data uncertainty (square root of
     the covariance diagonal).""")
step("nuclear_numbers", "compare", "py", "scripts/nuclear_numbers.py", code=C, args=[p for _, p in sample_files],
     uses=["nuclear_ranges"], inputs=[p for _, p in sample_files], outputs=["nuclear_numbers.json"],
     description="Prediction/data ratios (integrated, per bin, and over the ranges the text names), nominal and running width.")
step("figures_nuclear", "plot", "py", "scripts/plot_nuclear.py", args=["paper"] + shown_files,
     code=C + ["chieft/paper/nuclear/figures.py", CH + "__init__.py", CH + "style.py"],
     inputs=shown_files,
     outputs=["fig4_minerva_cc1pi0.pdf", "fig5_t2k_cc1pip.pdf", "fig6_microboone_ncpi0.pdf",
              "fig7_electron_carbon.pdf", "figA6_miniboone_minerva.pdf"])
step("figures_all_samples", "plot", "py", "scripts/plot_nuclear.py", args=["all"] + all_files,
     code=C + ["chieft/paper/nuclear/all_samples.py", CH + "__init__.py", CH + "style.py"],
     inputs=all_files + ["chieft/paper/nuclear/analyses.yml"],
     outputs=[os.path.basename(p)[:-5] + ".pdf" for p in all_files],
     description="One panel per NUISANCE sample, including the ones the paper does not show (HVR P14).")

ZE = "@sha256:" + ZERO
spec = {
    "study": "chieft_2610_40866",
    "question": ("Reproduce the results of arXiv:2610.40866 (Phenomenological Chiral Effective Field "
                 "Theory for Neutrino Event Generators): the free-nucleon photoproduction and CC "
                 "single-pion cross sections of the ChiEFT model with Sherpa, their Breit-Wigner / "
                 "running-width and vector-meson variants, and the Achilles + NUISANCE comparisons "
                 "with MINERvA, T2K, MicroBooNE, MiniBooNE and electron-carbon data, using the "
                 "ChiEFT repository at commit 867c853."),
    "purpose": "publication",
    "author": "agent",
    "seed": 1,
    "parameters": params,
    "environments": {
        "feynrules": "chieft-feynrules" + ZE,
        "sherpa": "chieft-sherpa" + ZE,
        "achilles": "chieft-achilles" + ZE,
        "nuisance": "chieft-nuisance" + ZE,
        "py": "chieft-python" + ZE,
    },
    "inputs": inputs,
    "steps": steps,
}
HEADER = """\
# Pipeline spec for arXiv:2610.40866, written by an agent for a review of the HVR 0.2 draft.
# NOTHING HERE HAS BEEN RUN. Every image digest below is a PLACEHOLDER (64 zeros): no such
# images exist. Files under chieft/ are copied unchanged from AchillesGen/ChiEFT at commit
# 867c853c7b4a8ce9932a8677c3184e4385b74049 (origin: human). data/pion_ff_*.txt are
# placeholders. See ../README.md.
#
# Parameters: the param-card parameters carry the REPOSITORY's values (what the runs used),
# under the UFO's names, in GeV. The paper's printed values, where they differ in rounding
# or otherwise, are listed in ../README.md.
#
# Chosen by the agent, NOT from the paper or the repository (the authors should set them
# before anything runs): tol_param_card_rel, tol_width_formula_rel, tol_ff_match_rel,
# tol_ward_rel, ward_W_points_GeV, ward_Q2_points_GeV2, tol_sherpa_rel_err,
# check_sigma_floor_frac, numbers_photo_data_bin_GeV, and the two nuclear_ranges entries
# marked AGENT_RANGE. From the paper's wording: tol_ref34_rel ("about three percent"),
# tol_semianalytic_vs_sherpa_rel ("one percent"), numbers_*_egamma_GeV, the other
# nuclear_ranges. From the repository: ufo_expected_* (ExportUFO.nb), everything else.
#
# Environments (what each placeholder image must contain):
#   feynrules  Mathematica 14.3 + FeynRules 2.3.49 (sha256 85eddac7...afc81) patched with
#              feynrules/feynrules-2.3.49-chieft.patch, at $HOME/feynrules-current
#   sherpa     Sherpa branch 570-update-achilles-interface, commit 1cd6f079f, with the ChiEFT
#              model library built by sherpa/build_model.sh (CHIEFT_SHERPA_BUILD set), numpy
#   achilles   Achilles sherpa3-0, commit ff313b48, on the same Sherpa and model library
#              (ACHILLES_BUILD set), pyyaml
#   nuisance   paper/nuclear/docker/Dockerfile: FROM ghcr.io/achillesgen/achilles-physval@sha256:
#              5e1d35ea5c2f8f9af9b1c62cdfd04412a74ca4b7c8f7706b70f0e954f369aa60 (a real base digest)
#              + NUISANCE2 f5f79db6 with paper/nuclear/patches/0001-0004
#   py         python3, numpy, matplotlib with LaTeX (style.py sets text.usetex), pyyaml
"""
body = yaml.safe_dump(spec, sort_keys=False, width=100, allow_unicode=False)
with open("spec.yaml", "w") as fh:
    fh.write(HEADER + body)
print(len(params), "parameters;", len(steps), "steps;",
      sum(1 for s in steps if s["kind"] == "check"), "checks;", len(inputs), "inputs")
