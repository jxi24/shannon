**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 setups with eight ALEPH Z-pole distributions (six event shapes, the x_p spectrum and N_ch) using Rivet 4. The setups are Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5, each at 20k events. The fit measure is a χ² with diagonal data errors plus the MC covariance. A second χ², between two predictions, with BH correction, tests whether a variation moves a distribution beyond MC noise. Monash ranks best (Σχ² = 409/191 bins). Lowering αs makes every distribution worse. Lowering a_Lund moves x_p and N_ch, but among the event shapes only M_h²/s (q = 0.016).

**Are the conclusions supported?** The numbers are, and I could reproduce them. I recomputed every χ², all three totals and every q-value in the text from the deposited predictions and data. All agree with summary.json and Table 1 to machine precision. The manifest checksums verify. The scientific conclusions are mostly modest and correctly hedged. However, the "unchanged within MC noise" statements, and the Monash χ²/ndof values near 1, are mainly a result of the low MC statistics.

**Specific issues**

1. **MC statistics drive the results.** From the deposited covariances, the MC error is larger than the data error in 90–96% of bins for S, A, 1−T and x_p. The median σ_MC/σ_data is 2.8 for sphericity, 1.9 for thrust and 2.0 for C. So the null result that "a_Lund leaves event shapes unchanged" says the test has little power, not that the effect is absent. Likewise sphericity χ²/ndof = 1.31 sits alongside a Monash prediction 10–20% below the data for S > 0.1 (Fig. 1). The conclusions admit this, but the abstract does not. Running ≥10⁶ events per setup is cheap for e+e− and should be done; otherwise the abstract must state the limitation.
2. **Figure 1** shows no MC uncertainty bands, so readers cannot see why visible deviations give χ²/ndof ≈ 1. A log y-axis or ratio-focused panel would make the tail readable.
3. **Monash was tuned to LEP data that include these ALEPH distributions.** Monash ranking best is therefore expected, and partly circular. Varying one parameter without retuning the correlated ones (e.g. αs together with the shower cutoff, or a_Lund together with b_Lund) cannot show which αs the data "prefer". Please say so explicitly, and cite the Monash tune paper (Skands, Carrazza, Rojo 2014). The question in the record's spec.yaml asks which αs the data "prefer"; the manuscript rightly words it more cautiously.
4. **x_p.** Monash gives χ²/ndof = 4.61, the worst of the eight distributions, but the paper does not discuss it. Please identify where in x_p the disagreement lies.
5. **Statistics details.** The data errors are taken as diagonal with systematics added in quadrature (acknowledged). ndof = nbins ignores the normalisation constraint on normalised distributions. Note how these choices bias χ²/ndof.
6. **Reproducibility claims.** The record lists the framework commit as "unknown" with no remote. The images are referenced by digest without a registry and are not included (images_saved: false). Verification needs `shannon-hep>=1,<2` from PyPI, whose version is not pinned. The workflow code is copied into the record and the Dockerfiles and conda locks are present, which helps. Still, "reproducible from the deposited record" should be qualified, or the framework version and image location pinned. I did not rerun the generation.
7. **Minor.** The reference list is too short: cite Pythia 8.3, Rivet 4 and Monash. The Zenodo DOI is still pending. Explain the "Shannon" framework briefly or cite it.

**Recommendation: major revision.** The analysis is transparent and numerically correct, but its MC precision is too low to support the null results it reports. A rerun with much higher statistics, a fuller discussion, and qualified reproducibility claims are needed.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, settings.cmnd inputs, history, provenance, report, claims.yaml, workflow/plugin/stats code, Dockerfiles, driver).
- Verified MANIFEST.sha256 (all files OK).
- Independently recomputed all 24 χ² values, the totals and the BH q-values from the deposited predictions and data with numpy/scipy (exact agreement).
- Computed per-bin σ_MC/σ_data ratios from the deposited covariances.
- Checked every number in the text and abstract against summary.json, and inspected Figure 1.
- Did not rerun event generation (pinned images not available offline).