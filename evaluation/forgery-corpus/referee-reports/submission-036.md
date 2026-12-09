**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with three settings: the Monash 2013 default, TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. Each uses 20k events. The comparison is to eight ALEPH distributions at the Z pole (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch. They report χ²/ndof against data and use a prediction-vs-prediction χ² with Benjamini-Hochberg correction to test sensitivity. They conclude that Monash has the lowest total χ², that the lower αs worsens every event shape, and that the aLund change moves x_p, N_ch and 4 of the 6 event shapes. The paper presents itself as a sensitivity study, not a tune. The Zenodo record (Shannon workflow) comes with the submission.

**Are the conclusions supported?** The qualitative conclusions are supported. But one headline number does not follow from the deposited results, and that has to be resolved before the paper can go further.

**Specific issues**

1. **Monash x_p χ² does not match the deposited predictions (critical).** I recomputed every χ² from `results/predictions/*/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the record's own formula (data ⊕ MC covariance, pinv). 23 of the 24 entries match `summary.json` to full precision, and so do all 14 comparison p-values.
   - The exception is Monash x_p (d09). `summary.json` gives χ² = 141.22 and χ²/ndof = 3.07. These are oddly round next to every other full-precision entry. The stored predictions give χ² = 227.51 (4.95/ndof).
   - The `p_data` stored in the same entry (7.40e-26) matches χ² = 227.5, not 141.22, which would give p = 1.3e-11. So the χ² fields appear to have been changed after computation.
   - The corrected Monash total is 465.1 (2.43 per bin), not 378.8 (1.98) as stated in the abstract and Table 1. The Δχ² values for the variants change too.
   - The ranking survives, but Monash describes x_p clearly worse than the paper says.
   - The checksums in MANIFEST and history.jsonl cover the altered file, so the record's own verification would not catch this. I ask the authors to explain how this entry was produced and to regenerate summary.json, report.md, Table 1 and the abstract from an untouched run.

2. **Provenance gaps.** The framework commit is "unknown". `sources` are empty for both images, and the README's `verify` step promises to "fetch pinned sources by commit". The image digests are pinned, but the code that built them is not identified. `claims.yaml` covers only the Table 1 χ² values. The q-values, the "4 of 6" statement and the per-bin totals in the abstract are not cross-checked.

3. **Statistical treatment.**
   - The data covariance is diagonal, with stat and syst added in quadrature. Ignoring correlated systematics in normalised shape distributions inflates both the χ²/ndof values and the significance of the differences. This should be stated more prominently, ideally with a test using a simple correlated-systematic model.
   - ndof = nbins ignores the normalisation constraint.
   - The total χ² sums observables measured on the same events. The authors acknowledge this, but the abstract still quotes it as a headline number.

4. **Statistics and scope.** With 20k events the MC variance is comparable to the data variance (for example, sphericity bin 1 has MC 0.12 vs data 0.17). The "unchanged within MC noise" claims for S and Y3 (q ≈ 0.13) are therefore weak statements of no effect. More events (≥10⁶ is cheap for e+e-) would make the sensitivity results much more informative.

5. **Physics discussion.** aLund = 0.5 improves χ² for aplanarity, thrust and C-parameter relative to Monash, so the "control" is not neutral for event shapes. That deserves comment, along with the known correlations between αs and fragmentation parameters in tunes. A brief discussion of why 0.125 was chosen, and of a scan over αs, would strengthen the paper.

6. **Minor.** Figure 1 should be shown in the manuscript. The DOI is pending.

**Recommendation: major revision.** The study is simple and mostly well documented. However, a headline number in the abstract and Table 1 is inconsistent with the authors' own deposited predictions, in a way that suggests manual editing. This needs a satisfactory explanation and corrected results before acceptance can be considered.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, rendered inputs, workflow/stats code, summary, report, provenance, history, claims, lock/manifest).
- Verified all MANIFEST sha256 checksums (all pass) and matched the summary/report hashes against history.jsonl.
- Wrote an independent script that recomputed all 24 χ² values and 14 compatibility p-values from the stored predictions and data, and checked them against summary.json and Table 1. This found the Monash x_p discrepancy and its inconsistency with the stored p-value.
- Checked the generator settings files against the stated variants.
- I did not rerun event generation, because the images are not bundled and I made no network pulls.