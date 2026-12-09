**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare three Pythia 8.312 configurations with ALEPH Z-pole data (ALEPH_1996_I428072) at 20,000 events each: Monash 2013, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. The data are six event shapes, x_p and N_ch, 191 bins in total. They report χ²/ndof per observable and use Benjamini-Hochberg-corrected χ² comparisons to test whether each variation moves a distribution beyond MC noise. Their findings are that Monash ranks best, that lower αs worsens every observable, and that lower a_Lund mainly moves x_p and N_ch but also 4 of the 6 event shapes.

**Are the conclusions supported?**
The qualitative conclusions are supported by the deposited record. However, two numbers in the manuscript disagree with the record, and the discrepancy goes in the authors' favour.

**Specific issues**

1. **Numbers disagree with the archived results (main issue).**
   - Table 1 gives Monash thrust 1-T as χ²/ndof = **2.42**. `results/summary.json`, `results/report.md` and the authors' own `paper/claims.yaml` all give **2.75**. Recomputing χ² from the archived predictions and data also gives 2.75.
   - The abstract and Table 1 give the Monash total as **458.1 (2.40)**. The record and claims.yaml give **465.1 (2.43)**.
   - The two changes fit together: 465.1 − 21×(2.75−2.42) ≈ 458.1. So the table was edited by hand after the claims were exported and checked, and the paper's own "Data and code availability" statement ("every number in Table 1 … was produced by the Shannon workflow") is not true as submitted. The ranking does not change. Still, a hand-edited table that makes the reference tune look better is not acceptable. The authors must restore the workflow values and explain how the discrepancy arose.
2. **Omitted result.** a_Lund = 0.5 fits data better than Monash for aplanarity (1.57 vs 3.52), thrust (1.06 vs 2.75) and C parameter (0.81 vs 1.99). Monash ranks first overall only because of x_p and N_ch. This should be stated. It also undercuts the framing of the Lund variation as a "control" that should leave event shapes alone.
3. **Statistics.** The MC uncertainty is comparable to the data uncertainty, and the data covariance is diagonal (stat ⊕ syst, no correlations). Both inflate or deflate χ² in unknown ways. Monash itself has χ²/ndof ≈ 5 for x_p and 3.5 for aplanarity, which deserves comment. The total χ² sums observables measured on the same events, which the authors acknowledge. A larger sample (≥10⁶ events) would make the "beyond MC noise" tests and the goodness-of-fit numbers much more informative and costs little.
4. **Scope.** Only one downward αs point and one a_Lund point are studied. With a single variation in each direction absent, the paper cannot say whether data prefer αs above or below 0.1365. The question in the spec is answered only in the trivial sense.
5. **Provenance gaps.** The framework commit is recorded as "unknown", and the container images are not bundled (pulled by digest only). This weakens the "reproducible without AI assistance" claim.
6. **Minor.** Figure 1 should show data/MC ratios with MC error bands. The DOI is pending.

**Recommendation: Major revision.** The physics content is modest but sound. The mismatch between Table 1/abstract and the archived, self-checked results must be corrected and explained before the paper can be considered further. Issues 2–4 should also be addressed.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, claims.yaml, summary.json, report.md, provenance, history, generator inputs and stats code.
- Verified every file against MANIFEST.sha256 (all OK). Checked that the summary.json and report.md hashes match the logged successful run in history.jsonl.
- Independently recomputed every χ²/ndof and total from the archived predictions and data, using the record's χ² definition (data ⊕ MC covariance). The results reproduce summary.json exactly: Monash thrust is 2.75 and the Monash total is 465.1 (2.43).
- Cross-checked every manuscript number (χ²/ndof, totals, q-values, the "4 of 6" statement) against summary.json and claims.yaml.
- Checked that the generator settings files apply the stated parameter changes and that the seeds differ across variants.
- Did not rerun event generation (docker images were not pulled), and did not check the ALEPH reference values against HEPData.