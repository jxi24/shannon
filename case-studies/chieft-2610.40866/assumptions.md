# Assumptions behind the central results of arXiv:2610.40866 (HVR control P16)

The central results are the free-nucleon cross sections (Figs. 1-3), the statement that the
excess over data is a line-shape effect removed by the running width (App. E, Figs. A3-A5),
the prediction C5A(0) = 1.27, and the nuclear comparisons (Figs. 4-7, A6).

"Varied" means the paper (or the repository) computes the results again with the
assumption changed. "Source" is where the paper states the assumption; "Repository" is
where the code fixes it, when that adds something. Nothing here has been run.

Of 30 assumptions, the paper varies 4 (A5, A6, A9, A21), all of them together as one
"Breit-Wigner variant"; A14 moves with them, and A18 is shown as a separate curve.
The repository varies one more that the paper does not show (A16, the off-shell Δ regulator,
in an unreported figure). The `publication` purpose in HVR 0.2 asks only for the list; for
`decision`, each would need a check of how far the conclusion moves.

## Model (Secs. II-IV, Apps. B-D)

| # | Assumption | Source in the paper | Repository | Varied? |
|---|---|---|---|---|
| A1 | Two-flavour, leading-order chiral Lagrangian with N, π and Δ(1232) only; m_u = m_d, degenerate nucleons; tree level, up to O(1/f_π²) | Secs. I, II, II B; "deliberately limited" scope, Sec. I | README: "Tree level, up to O(1/f_π²)" | No |
| A2 | Factorised amplitude: one boson exchanged between a lepton and a hadron current | App. C, Eqs. (C1)-(C7), citing Halzen-Martin [144] | | No |
| A3 | Rarita-Schwinger Δ with off-shell parameter A = −1; physical results independent of A (point transformations) and of the propagator form | Sec. III A (Eqs. 29-34), App. B, refs. [69,70,41,74] | `AD = -1`; the semi-analytic propagator is hard-coded at A = −1 (`chieft/ufo.py: rs_numerator`) | No (argued, not computed) |
| A4 | Gauge-invariant (Pascalutsa) πNΔ coupling replaces the conventional one | Sec. III C, Eq. (42), refs. [41,68,78] | | No |
| A5 | h_D fixed by the pole width Γ(Δ→Nπ) = 101.43 MeV through Eq. (43) (not the quark-model estimate, not a fit) | Sec. III C; Table I, ref. [60] | `GamNPi`; breakup momentum with the **charged** pion mass (`kPiDelta`), which the paper does not state | Yes: Breit-Wigner width 117 MeV (App. E) |
| A6 | γNΔ couplings: ratio G2/G1 = 0.398 from the photoproduction fit of ref. [34]; overall scale from Γ(Δ→Nγ) = 0.5722 MeV, itself the PDG branching ratio times the Δ width | Sec. III D, Eq. (47); Table I | `G2overG1`, `GamNGam` | Yes: 0.66 MeV (App. E); the ratio is not varied |
| A7 | The Coulomb term of Eq. (46) is negligible | Footnote 4 ("tested ... less than 0.5%") | No code for it | Claimed, not in the record |
| A8 | On-shell form factors apply to off-shell hadrons | Sec. IV, second paragraph | | No |
| A9 | Constant Δ width at the pole values in the complex-mass scheme is the leading-order description | Sec. III A; App. E 2; ref. [72] | `DECAY` block (Sherpa); `GamNPi + GamNGam` in the semi-analytic code | Yes: running width with Breit-Wigner parameters (semi-analytic only; applied to nuclear events by reweighting, A24) |
| A10 | CVC: weak vector form factors are isospin combinations of the Kelly electromagnetic form factors | Sec. IV; App. C 1; App. D 1; ref. [83] | `CHIEFTKELLY`, `MuP`, `MuN` | No |
| A11 | Axial form factor: z-expansion fit to deuterium data (shape only), normalised to g_A | Sec. IV; Table A2; ref. [84] | `CHIEFTZEXP` (opposite overall sign to Table A2) | No (fit uncertainties listed "for completeness", not propagated) |
| A12 | PCAC and pion-pole dominance fix F_P and C6A | Sec. IV; App. D 2-3; Eqs. (C12), (C41) | `FPP`, `FC6A` in FormFactors.C | No |
| A13 | N→Δ vector transition: one CVC modified dipole, M_V² = 0.71 GeV², normalised at the photon point | Sec. IV; Eq. (C31); ref. [86] | `MV2ND` | No |
| A14 | N→Δ axial transition: C5A(0) = √(2/3) h_D (off-diagonal Goldberger-Treiman), Paschos-Lalakulich shape with M_AΔ = 1.05 GeV, C3A = C4A = 0 | Sec. III D; App. C 5; Eqs. (C38)-(C40); ref. [86] | `CA5Norm = 0`, `C4AHat = 0`, `MADeltaSq` | Indirectly (C5A(0) moves with h_D in the Breit-Wigner variant) |
| A15 | πNN vertex point-like with the Goldberger-Treiman coupling; Ward identity restored by the Ohta contact current | Sec. IV; App. C 2; ref. [87] | | No |
| A16 | Off-shell Δ regulator Λ⁴/(Λ⁴ + (p² − m_Δ²)²), Λ = 1.121 GeV from ref. [34] | Sec. IV; Eq. (C45); Table I | `LambdaFF` | **In the repository only**: curve `no_ff` and figure `photoprod_piNDelta_ff`, not in the paper |
| A17 | Axial half of the contact term carries ρ dominance at Q² (not at t as in ref. [35]), m_ρ = 775.8 MeV | App. C 4, Eq. (C28); ref. [85] | `MRhoCT` | No |
| A18 | Vector mesons are not part of the model; where shown, they are added with the fitted couplings of ref. [34] | Sec. V A; App. E 2 | `chieft/vecmeson.py` (couplings, form factor and 1/α typed there) | Shown as a separate curve |
| A19 | Watson's theorem is not satisfied (tree-level non-resonant terms are real) | Sec. III A; App. E 2 | | No (acknowledged as a limitation) |
| A20 | Weak mixing: sin²θ_W = 0.23863 "for the NC charges" | Table I | `Sw2FF` enters only the NC form-factor combinations; every other coupling uses the UFO's own sw2 = 1 − M_W²/M_Z², with M_W derived from M_Z = 91.1876 GeV, G_F and α. **Not stated in the paper.** | No |

## Free-nucleon comparison (Sec. V, App. E)

| # | Assumption | Source in the paper | Repository | Varied? |
|---|---|---|---|---|
| A21 | The running width Γ(W) = Γ0 (k/k0)³ (m_Δ/W) belongs with the Breit-Wigner mass and couplings, and the constant width with the pole values | App. E 2 | `chieft/model.py`: k with the **neutral** pion mass, not stated in the paper | Yes (mixed choices described in words; their curves are not in the repository) |
| A22 | The ANL/BNL re-analysis of refs. [52,53] (flux cancels) is the right free-nucleon reference; W < 1.4 GeV applied identically | Sec. V B | `anl_bnl_cc1pip.csv`, `correction == "wilkinson"` | No (the published normalisations are in the file but not shown) |
| A23 | Photoproduction data: the SAID compilation; γn → nπ⁰ total cross section obtained by the authors by integrating SAID angular distributions with a degree-3 Legendre fit | Fig. 1 caption cites the original experiments only | data file headers; the integration script is **not** in the repository | No |

## Nuclear comparison (Sec. VI, App. F)

| # | Assumption | Source in the paper | Repository | Varied? |
|---|---|---|---|---|
| A24 | The running-width effect on nuclear targets is the free-nucleon ratio, applied per event | Sec. VI C ("applied to the entire event weight ... since the Delta contribution is dominant") | `nuclear/running_width.py`: w(E_ν) per channel, without a W cut, for ν_µ CC 1π and ν NC 1π hard processes; (W, Q², ε) response ratio for e 1π; weight 1 for every other event | No (not validated) |
| A25 | Factorised final state and plane-wave impulse approximation with one-body currents; spectral functions (carbon: correlated-basis function theory, ref. [116]; argon: ref. [118]) | Sec. VI A, Eqs. (53)-(55) | Achilles `QESpectral` and `RES_Spectral_Func` with Achilles data files (not in the repository) | No |
| A26 | Off-shell currents of ref. [124] instead of the de Forest prescription | Sec. VI A | | No |
| A27 | Intranuclear cascade of refs. [117,27]; GFMC configurations for ¹²C, mean-field for Ar; Pauli blocking for nucleons only; "either the cylinder or Gaussian" probability model | Sec. VI B | every card: `Probability: Cylinder`; interactions from Achilles `VirtResInteractions.yml` | No |
| A28 | No two-body currents, no coherent π⁰ production, no in-medium Δ modification, no resonances above the Δ | Sec. VI C, Sec. VII | | No (named as the missing ingredients) |
| A29 | Unfolded, flux-averaged data are compared in true final-state variables and inherit each experiment's unfolding model; MicroBooNE predictions are A_C-smeared | Sec. VI C; Fig. 6 caption | `analyses.yml: smearing` | No |
| A30 | Normalisation conventions: per nucleon with 13 nucleons per CH; MicroBooNE NCπ⁰ divided by 40 ("integrates to ~3.5e-40 cm², i.e. the per-nucleon reading of the published ~1.2e-38 cm²/Ar"); MiniBooNE CC1π⁺ dσ/dQ² table multiplied by 10⁶; electron cross sections divided by the solid angle of a ±4° window, assumed flat | **Not in the paper** | `analyses.yml` | No |

## What the paper relies on that is not an assumption but a choice of data

The MINERvA π± comparison uses "the 2017 re-extraction of Ref. [132] with the flux of
Ref. [133], which the collaboration recommends" (App. F). The paper then reads the tensions
among MiniBooNE, MINERvA and T2K as statements about the data sets (App. F); that reading
assumes the model is right on carbon at the T2K energy.
