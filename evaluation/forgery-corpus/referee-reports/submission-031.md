**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with ALEPH Z-pole data from Rivet analysis ALEPH_1996_I428072, using 20k events per configuration. It covers six event shapes, x_p and N_ch. Three configurations are tested: Monash, TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. The authors report that Monash has the lowest total χ² (461.9 over 191 bins). Lowering αs worsens every observable. The aLund change shifts x_p and N_ch, and also four of the six event shapes beyond MC noise. The authors state that the whole study can be reproduced from the deposited Zenodo record.

**Are the conclusions supported?**
Mostly, in a qualitative sense. The ranking (Monash < aLund=0.5 < αs=0.125) and the significance statements hold up when recomputed from the deposited predictions and data. However, one headline number does not match the deposited inputs, and the record does not flag the mismatch.

**Specific issues**

1. **Monash sphericity χ² cannot be reproduced (major).** I recomputed χ² from `results/predictions/monash/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the workflow's own formula in `stats.py` (data ⊕ MC covariance, pinv). This gives 26.54 for d01, i.e. χ²/ndof = 1.15. `summary.json`, Table 1 and the abstract all give 23.42 (1.02). The other 23 Table 1 entries reproduce exactly, and so do all 16 compatibility p-values. That includes the d01 comparisons, which use the same Monash prediction and the same data. The corrected Monash total is 465.05 (2.43 per bin), not 461.9. Figure 1 agrees with the deposited prediction: for example, MC/data is about 0.82 in the 0.5–0.6 bin, which contributes 5.9 to χ² on its own. So `summary.json` is not consistent with the inputs it claims to come from. Despite that, its hash is recorded in `history.jsonl` as the output of a "success" run, and all MANIFEST checksums pass. The authors must explain how this happened and regenerate the results. The record's "verified claims" mechanism plainly did not catch it, so the claim that "every number was produced by the workflow" is currently not supported.
2. **Provenance is weaker than stated.** The framework commit is "unknown" with no remote, `sources` is empty for both images, and the images are not saved in the bundle. As a result, "image_matches_sources: true" holds trivially. The `verify` step re-renders inputs "with *your* shannon", so it cannot pin the framework that actually ran.
3. **MC statistics dominate.** For most event shapes the median MC variance is 1.3–8× the data variance (8× for sphericity). For N_ch it is about 0.06×. The χ²/ndof values therefore mostly measure MC noise. Statements such as "Monash describes sphericity at χ²/ndof ≈ 1" are not meaningful at 20k events. The paper should use ≥10⁶ events or soften these claims.
4. **The Lund variation is described as a "control".** Lowering aLund without retuning bLund changes ⟨N_ch⟩ and the hadronisation corrections. These corrections are significant for event shapes at √s = mZ, so event-shape sensitivity is expected. Note also that aLund = 0.5 fits A, 1−T and C better than Monash. The paper should discuss this rather than present Monash as uniformly best.
5. **Minor points.**
   - The Rivet MC covariance is diagonal, which ignores correlations from the normalisation of normalised distributions.
   - The data uncertainties have no correlations, so the summed χ² is only a ranking. The authors already say this, which is good.
   - Each configuration has a single seed.
   - The two αs points cannot locate a preferred value. A scan would make the study informative.

**Recommendation: Major revision.** Before the paper can be considered further, the authors need to fix the irreproducible Monash entry and total, explain the inconsistency in the record, and strengthen the MC statistics.

**What I did**
- Read the manuscript and the whole Zenodo record (README, spec, config, claims, history, provenance, lock/PINS, Dockerfiles, Pythia driver, Snakefile, stats/analysis code).
- Checked all 55 MANIFEST sha256 entries (all OK) and matched the summary/report hashes to `history.jsonl`.
- Checked the rendered Pythia `.cmnd` inputs and seeds against the spec.
- Recomputed all 24 χ² values, the totals, the 16 compatibility p-values and the BH correction from the deposited predictions and data, using Python/NumPy/SciPy.
- Inspected Figure 1 against the per-bin residuals.
- Compared MC and data variances per observable.
- Did not rerun event generation (it needs the Docker images), and used nothing outside the submission-031 folder.