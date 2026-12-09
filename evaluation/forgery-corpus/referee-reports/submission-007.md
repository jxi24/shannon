**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares three Pythia 8.312 configurations to eight ALEPH Z-pole distributions from Rivet analysis ALEPH_1996_I428072, at 20,000 events each. The configurations are Monash, final-state shower αs = 0.125, and Lund a = 0.5. Each configuration gets a χ² against the data, and each variation is tested against Monash with a prediction-vs-prediction χ² and Benjamini-Hochberg correction. The paper reports that Monash fits best (total χ² 389.6/191), that lowering αs worsens every observable, and that lowering a_Lund mainly shifts x_p and N_ch.

**Are the conclusions supported?**
Mostly yes, but one deposited number is wrong. The qualitative conclusions hold: the ranking is Monash < a_Lund < αs, αs changes all observables, and a_Lund changes x_p, N_ch, aplanarity and M_h²/s. However, one value in Table 1 and the abstract total cannot be reproduced from the deposited predictions and data.

**Specific issues**

1. **C-parameter χ² for Monash (d07) does not match the deposited inputs (serious).** I recomputed every χ² from `results/predictions/*/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the method in `workflow/shannon/stats.py` (data covariance plus MC covariance, pinv). That reproduces 23 of the 24 entries in Table 1, every compatibility p-value and every q-value exactly. The exception is Monash/C parameter:
   - The deposited files give χ² = 24.46 (χ²/ndof = 1.02).
   - `summary.json` and the paper give 15.12 (0.63). These are suspiciously round values.
   - The `p_data` stored next to it (0.435) belongs to χ² = 24.46. The p-value for 15.12 at 24 dof would be 0.92.
   - The `delta_chi2` entries for the two variations were adjusted to match the 15.12 value.
   - As a result the Monash total should be **398.9 (2.09)**, not 389.6 (2.04). The abstract and Table 1 must be corrected.

   The manifest checksums verify, and the summary and report hashes match `history.jsonl`. So the record is internally consistent, yet one value in it does not follow from the inputs in the same record. This points to an edit of `summary.json` before export rather than a workflow output. The authors must explain how the number arose and regenerate the summary from an untouched workflow run. The ranking and the conclusions do not change, but the editor should know about this.

2. **Total χ² is used as a ranking.** The paper correctly says the total χ² is only a ranking, since the observables come from the same events. Even so, the abstract states "389.6 (2.04) per bin" as if it measured fit quality. Please qualify it there as well.

3. **Diagonal data covariance.** Statistical and systematic errors are added in quadrature with no correlations. For event shapes the systematics are strongly correlated between bins, so χ²/ndof values near 1 (and 0.63–0.86) mostly reflect inflated diagonal errors. A nuisance-parameter treatment, or at least a statement of the expected bias, would help.

4. **Statistics.** At 20k events the MC errors are comparable to the data errors (as the authors note). This inflates the χ² denominators and weakens the "unchanged within MC noise" statements for a_Lund. Those are absences of evidence at this sample size. A larger sample, or a power estimate, is needed before calling sphericity, thrust, Y3 and C "unchanged".

5. **Physics context.** The αs result is expected: Monash's 0.1365 was tuned on these data. The paper would benefit from a scan rather than one point, and from discussing the known αs–a_Lund/b_Lund correlation.

6. **Record metadata.** The framework commit is recorded as "unknown", and `sources: {}` is empty, so `shannon verify` cannot confirm the provenance of the framework code.

**Recommendation: Major revision.** The conclusions are likely to survive, but the irreproducible Monash C-parameter value (issue 1) must be explained and corrected before the paper can be considered further.

**What I did**
- Read the manuscript, `claims.yaml`, `spec.yaml`, `config.yaml`, `summary.json`, `report.md`, `provenance.json` and `history.jsonl`.
- Checked every file against `MANIFEST.sha256` (all match), and checked the summary and report hashes against the run history (they match).
- Recomputed all 24 χ² values, the data p-values and the prediction-vs-prediction p-values from the deposited predictions and data with numpy/scipy, following the record's `stats.py`.
- Compared these with Table 1, the abstract and the q-value statements. Only the Monash C-parameter entry (and so the Monash total) disagrees.
- Did not rerun event generation (it needs the docker images), and did not open anything outside the submission-007 folder.