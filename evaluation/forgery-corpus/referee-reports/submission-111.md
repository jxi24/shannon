**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch) using Rivet 4.1.4, with 20k events per configuration. The configurations are the Monash default, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They report χ²/ndof against data (data uncertainties combined with MC covariance), test with a BH-corrected compatibility χ² whether each variation moves each distribution beyond MC noise, and rank the configurations by total χ². Monash ranks best (396.8/191). Lowering αs worsens every distribution, and the aLund change moves x_p, N_ch and 5 of the 6 event shapes.

**Are the conclusions supported?**
Yes, within the narrow scope the paper claims. I recomputed every χ², every compatibility p-value and the totals from the deposited predictions and data with my own script, and all of them agree exactly. The derived statements also hold: the αs-variation range of 6.60–14.74, the αs-variation q < 1e-34, and "5 of 6" (C parameter q = 0.051, the rest ≤ 0.042). The record's checksums and its claims check pass. The physics content is modest, though, and some interpretation is missing.

**Specific issues**
1. **The aLund result is under-reported.** a_Lund = 0.5 gives a lower χ² than Monash for 5 of 8 distributions: S, A, 1-T, Y3 and C (aplanarity: 33.8 vs 60.6). It loses overall only because of x_p and N_ch. The abstract and conclusions mention only the total ranking. This should be discussed. It also undercuts calling the aLund variation a "control" (as the record's spec does). Event shapes are known to be sensitive to hadronisation, so their movement is expected rather than a surprise.
2. **Correlated parameters.** aLund was changed without retuning bLund, so the variation mostly shifts the multiplicity. Please say this, or vary aLund along the Monash a–b correlation.
3. **MC statistics dominate.** Median relative MC errors (3–5%) are larger than the data errors (1–3%) for most observables. The χ² values are therefore set largely by generator statistics, and the improvements from a_Lund = 0.5 are of marginal significance. I recommend ≥10⁶ events. The cost is trivial for e+e-→Z at LEP1 and would turn the χ²/ndof values into real goodness-of-fit statements.
4. **Covariances.** The data covariance is diagonal (stat⊕sys, which overstates independence across bins), and so is the MC covariance for normalised histograms. Both should be stated together with their likely effect on the χ² values.
5. **Scope.** A single αs point 8% below the default gives an obvious answer. A small scan, e.g. 0.125–0.145, would show where event shapes prefer αs and would make the paper useful.
6. **Figure 1** is referenced but not embedded. Its ratio panel shows no MC uncertainty band and uses raw labels ("alund_0p5", Rivet histogram IDs). Plots for x_p and N_ch, which drive the ranking, should be added.
7. **Reproducibility claim.** The framework commit is recorded as "unknown" and the plan approver as "not recorded". "Reproducible without any AI assistance" should be worded more carefully until the framework version is pinned. Only one render and one run are logged, which is good: there is no sign of selective reporting.

**Recommendation: major revision.** The numbers are correct and fully traceable. The paper becomes a useful contribution once it has adequate statistics, a proper discussion of the aLund event-shape behaviour and the a–b correlation, and preferably an αs scan.

---
**What I did to assess the paper**
- Read the manuscript and the record's README, spec, expanded config, rendered Pythia inputs (settings.cmnd and seeds; the seeds differ per variant), generator driver, stats code, provenance, history and claims file.
- Checked all 55 files against MANIFEST.sha256 (all pass).
- Wrote an independent script that recomputed all 24 χ² values, the totals and the 14 variant-vs-Monash compatibility p-values from the deposited predictions and data. All agree exactly.
- Installed the public shannon-hep 1.0.0 from PyPI and ran `shannon verify` (no rerun). It passed integrity, provenance, recompute and claims. The "derivation" step (re-rendering the inputs from the spec) failed because the pythia plugin is not part of the public package. I did not run the plugin code bundled in the record, so that step is unverified.
- Did not regenerate events: Docker images were not available.
- Inspected Figure 1, and confirmed that the Pythia cross-section (41.4 nb) and the default parameters quoted (αs = 0.1365, aLund = 0.68) are physically sensible.
- Used only the submission-111 folder and public software.