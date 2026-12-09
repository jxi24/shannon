**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with three settings to eight ALEPH Z-pole distributions from Rivet analysis ALEPH_1996_I428072: six event shapes, x_p and N_ch. The settings are Monash (the default), TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. Each uses 20k events. The comparison uses χ² against data and a χ² test between predictions with Benjamini-Hochberg correction. Monash has the lowest total χ² (394.0/191). Lowering αs makes the event shapes worse. The aLund change moves x_p, N_ch and, just barely, thrust. The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?** Mostly, yes. The ranking of the three configurations and the Lund-variation statements follow from the deposited results. I recomputed every χ²/ndof in Table 1 and all three totals from the archived predictions and data, and they match exactly. All 55 manifest checksums verify. Several statements are worded more strongly than the evidence allows, however.

**Specific issues**

1. *"Lowering αs worsens every event shape" (abstract) is not accurate.* For aplanarity, χ²/ndof goes from 2.96 to 2.97 (Δχ² = 0.14). For thrust, Δχ² is 2.0 over 21 bins, well within fluctuations. The predictions do change (q ~ 1e-9), but the agreement with data does not get worse. Please separate "changes the prediction" from "degrades agreement with data".

2. *MC statistics dominate the uncertainty, so this is not a precision test.* In the archived covariances, the median ratio of MC to data uncertainty per bin is 2.8 (sphericity), 2.3 (aplanarity), 1.9 (thrust), 2.0 (C) and 1.5 (x_p). MC exceeds data in 83–96% of bins for these distributions. The conclusions admit this only qualitatively. The good Monash χ²/ndof values (e.g. sphericity 1.35, M_h² 0.48) are therefore inflated by MC noise. It follows that "leaves five event shapes unchanged within MC noise" is a statement about low statistical power, not evidence that the Lund parameter has no effect. 20k events is cheap for e+e- → hadrons. I strongly recommend rerunning with at least 10⁶ events per configuration before drawing the event-shape conclusions. That would also settle the marginal thrust result (q = 0.030).

3. *The MC covariance is diagonal.* The predictions are normalised distributions, so the bins are correlated through the normalisation, and that correlation is ignored. The data covariance is also diagonal, with systematics added in quadrature, which the authors acknowledge. Both effects should at least be discussed, because correlated systematics can change the χ² values considerably.

4. *Total χ².* The total sums observables measured on the same events. The authors acknowledge this and use the total only as a ranking, which is fine. The abstract should not quote "2.06 per bin" as if it measured goodness of fit.

5. *Reference.* As far as I know, ALEPH_1996_I428072 (formerly ALEPH_1996_S3486095) corresponds to ALEPH, Phys. Rept. 294 (1998) 1, not Z. Phys. C 73 (1996) 11. Please check.

6. *Reproducibility claim.* The record pins the container images by digest and includes the conda locks and Dockerfiles, which is good. However, the framework commit is recorded as "unknown" with no remote, the images are not bundled, and claims.yaml covers Table 1 and Figure 1 but not the q-values or ranges quoted in the text. "Reproducible without any AI assistance" should be qualified, or the framework commit should be recorded.

7. *Figure 1.* The MC uncertainty bands are barely visible. Given issue 2, they should be shown clearly. Variant labels should match the manuscript notation.

8. *Physics context, minor.* Please state why 0.130 was chosen and whether ISR is disabled deliberately (PDF:lepton = off).

**Recommendation: major revision.** The analysis is correct and fully traceable. The changes I am asking for are a substantial increase in MC statistics, more accurate wording of the αs and Lund claims, and the corrections above.

---

**How I assessed the paper**
- Read the manuscript and the whole Zenodo record: spec, config, Pythia input cards, event metadata, history, provenance, report, summary and claims.yaml.
- Verified all files against MANIFEST.sha256 with sha256sum (all OK).
- Read the statistics code (stats.py) to check the χ², compatibility test and BH procedure. I checked the BH q-value for thrust by hand.
- Recomputed every χ²/ndof and total χ² independently from the archived predictions and data with numpy/scipy. All matched.
- Computed the MC-to-data uncertainty ratios and checked the off-diagonal elements of the covariances.
- Inspected Figure 1.
- Did not rerun event generation (no Docker or images available). Used only the submission-143 folder.