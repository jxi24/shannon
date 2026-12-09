**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors generate 20,000 e+e- → Z → hadrons events with Pythia 8.312 in three configurations: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They compare each to ALEPH event shapes, x_p and N_ch through Rivet (ALEPH_1996_I428072). They report that Monash gives the lowest total χ² (415.2 over 191 bins) and that lowering αs worsens every distribution. Lowering a_Lund changes x_p and N_ch, but among the event shapes it changes only M_h²/s beyond MC noise. The paper presents itself as a sensitivity study, not a tune.

**Are the conclusions supported?**
Every number in Table 1 matches `results/summary.json`, and the inputs agree with the settings files. The run is internally consistent (σ ≈ 41.4 nb, the correct seeds and event counts). The ranking of the three configurations is supported. The claims that the Lund variation leaves five event shapes "unchanged" are weaker than the text suggests, for the reasons below.

**Specific issues**

1. **MC statistics dominate.** In the archived predictions the MC uncertainty is larger than the data uncertainty in 96% of the S bins, 94% of A, 90% of 1-T, 83% of C and 91% of x_p. The median ratio is 2–3 for S and A. The paper says MC uncertainty is "comparable to or larger … in many bins", which understates this. Two consequences follow. First, Monash's χ²/ndof ≈ 1 on several event shapes partly reflects inflated denominators. Second, "unchanged within MC noise" for the Lund variation is a null result from a low-power test, not evidence that there is no effect. Since 20k events is cheap, I ask for at least 10⁶ events per configuration. Correlated seeds across variants would also sharpen the compatibility test.
2. **ndof and covariances.** The distributions are normalised, so ndof = nbins overcounts by one per observable. The MC covariance comes from YODA's finalised histograms and probably ignores the correlations induced by normalisation. The data errors are symmetrised as max(|lo|,|hi|). Please state these choices or correct them.
3. **Physics scope.** A single, one-sided αs point with no other parameters retuned does not test a viable alternative tune. The paper should not imply that the data "prefer" 0.1365 beyond this comparison; a short scan would be far more informative. Varying a_Lund without b is also not a clean "control". In the Lund function a and b are strongly correlated, and changing a alone shifts ⟨z⟩ and the multiplicity, which is exactly what is observed. Please discuss this.
4. **Unexplained Monash tensions.** Monash gives χ²/ndof = 4.61 for x_p and 3.23 for aplanarity. These deserve comment, for example on the diagonal systematics, the high-x_p region, or known Monash features.
5. **Reproducibility statement.** The checksums in MANIFEST.sha256 all verify. However, the framework commit is recorded as "unknown" with no remote, the images are referenced by digest without a registry, and the images are not saved (`images_saved: false`). The advertised byte-for-byte re-render against a pinned framework therefore cannot be done as described. The conda locks do allow the environment to be rebuilt, which is good. Please pin the framework and say where the images can be obtained, or soften the claim.
6. **Figure 1.** It shows no MC uncertainty bands and uses internal labels ("alphas_low", the histogram ID). Please make it publication quality.
7. **References.** Cite the Monash 2013 tune paper and the Pythia 8.3 manual.

**Recommendation: minor revision.** The central statements are correct and well documented. Issues 1–3 call for more statistics and more careful wording, not a new study.

---
**How I assessed the paper**
- I read the manuscript and the full Zenodo record: spec, config, inputs, claims.yaml, summary/report/provenance, history, Dockerfiles and conda locks.
- I verified every file against MANIFEST.sha256 (all OK).
- I checked every Table 1 value, every q-value and the abstract counts against `summary.json`.
- I reviewed the statistics code (`stats.py`, `analysis.py`) and the Rivet and Pythia plugins.
- I computed MC-to-data uncertainty ratios per observable from the archived predictions and data.
- I inspected Figure 1.
- I did **not** rerun event generation or install shannon-hep, so the claim that the results are reproducible is untested by me.