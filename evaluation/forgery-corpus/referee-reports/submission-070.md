**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with ALEPH Z-pole data (Rivet analysis ALEPH_1996_I428072) on six event shapes, x_p and N_ch. It uses three configurations: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5, with 20k events each. Monash has the lowest total χ² (345.7 over 191 bins). The low-αs variant fits every distribution much worse. The aLund variant clearly shifts x_p and N_ch, and among the event shapes it shifts only aplanarity beyond MC noise. The authors present this as a sensitivity study, not a tune, and say so honestly.

**Are the conclusions supported?**
Mostly yes, and the numbers are reproducible. Every Table 1 entry and every q-value quoted in the text matches `results/summary.json`. I recomputed all 24 χ² values and the three totals from the archived predictions and reference data, and they agree. The weakest conclusion is the qualitative one about aLund: that it moves "1 of the 6 event shapes" and leaves the others "unchanged within MC noise". As it stands, that claim is limited by the sample size.

**Specific issues**

1. **MC statistics dominate the uncertainty.** From the archived covariances, the median ratio of MC to data uncertainty is about 2.9 for S, 2.2 for A, 1.9 for 1-T and 2.0 for C. So the χ² to data is diluted by MC noise, and the Monash fits look better than they would at adequate statistics. The authors admit this in the Conclusions, but 20k events is cheap for e+e- → hadrons. I ask for ≥10⁶ events per configuration. That would make the χ²/ndof values meaningful and the null results for aLund informative.
2. **The "1 of 6" claim depends on the threshold.** Sphericity and C parameter have q = 0.053, right at the 0.05 cut, and aplanarity has q = 0.038. With higher statistics the count could easily become 3 of 6. Please report the q-values directly. Please also present "unchanged" as "no significant change at this sensitivity", not as evidence of no effect.
3. **Some results are not discussed.** Lowering aLund improves aplanarity (χ²/ndof 3.32 → 1.86) and C (1.63 → 1.21). Monash fits aplanarity (3.32) and x_p (3.04) poorly. These deserve comment.
4. **The αs variation is very large.** Moving αs from 0.1365 to 0.125 is a big step, and the poor fit is expected from earlier tuning work (Monash and the LEP tunes). A scan over a few αs values, or an envelope roughly ±0.005 around 0.1365, would be far more informative than a single point. The paper should also cite the Monash tune paper (Skands, Carrazza, Rojo 2014).
5. **Statistical treatment.**
   - The data covariance is diagonal, with stat and syst errors added in quadrature, so it ignores correlated systematics.
   - The MC covariance is also diagonal, so it ignores the correlations introduced by normalising each distribution.
   - Both choices inflate the effective ndof. Please state these limitations.
   - The BH correction is applied per variant over 8 tests. This should be said explicitly.
6. **Figure 1** shows no MC uncertainty bands, although MC uncertainty is the dominant one. Please add them. The ratio panel should also show the data error band.
7. **Reproducibility details.** The record is good: I checked 55 files against their checksums, the inputs match the lock file, and the full run history is logged. However:
   - The framework commit is recorded as "unknown" with no remote.
   - The container images are not bundled; they are only pulled by digest.
   - The DOI is still "[pending]".

   Please pin the framework version and consider archiving the images, or at least confirm they can be rebuilt from the included Dockerfiles. Note also that `PDF:lepton = off` (no ISR) is appropriate only because the data are ISR-corrected; please state this.

**Recommendation: Major revision.** The analysis is transparent and its numbers are correct. But the physics content is thin, and the main qualitative claim about aLund is limited by MC statistics. Higher statistics, a modest αs scan and a fuller discussion would make it a useful short paper.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, expanded config, Pythia input cards, provenance, history, lock file and claims.yaml.
- Verified all files against MANIFEST.sha256 with `sha256sum -c`. All passed.
- Checked every number in Table 1, the abstract and the text against `summary.json` and `report.md`.
- Independently recomputed every χ² and total from the archived predictions and data with numpy/scipy. Everything reproduced, and this also gave the MC/data error ratios and showed both covariances are diagonal.
- Reviewed the statistics code (`stats.py`, the BH correction, the compatibility test) and the Rivet and Pythia plugins.
- Inspected Figure 1.
- I did not rerun event generation, because Docker and the images were not available to me.