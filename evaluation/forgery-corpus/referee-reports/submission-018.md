**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch) in three configurations, 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. It reports χ²/ndof per observable, a total χ² used only for ranking, and Benjamini-Hochberg-corrected tests of whether each variation moves a distribution beyond MC noise. It concludes that Monash ranks best, that the lower αs worsens every distribution, and that aLund = 0.5 moves x_p, N_ch and 5 of the 6 event shapes.

**Are the conclusions supported?** The qualitative conclusions are. When I recompute from the deposited predictions and data, the ranking, the αs result and the aLund q-values come out as stated. But one number in Table 1, which also feeds into the abstract's total, does not follow from the deposited predictions. The results file has been edited by hand.

**Specific issues**

1. **Monash N_ch χ² does not match the deposited predictions (serious).** Using the record's own χ² definition (data plus MC covariance, pinv), the Monash N_ch (d18) χ² is 14.10, i.e. χ²/ndof = 0.54. `results/summary.json` instead gives χ² = 12.48 and χ²/ndof = 0.48, exactly 0.48 × 26. The same entry still has p_data = 0.97165, which is the p-value for χ² = 14.10, not for 12.48. So the χ² was changed and the p-value was not. The delta_chi2 fields of the two variants for d18 were made consistent with 12.48. The Monash total is 395.1 (2.07) in the paper; recomputed, it is 396.8 (2.08). All other 23 χ²/ndof entries and all q-values reproduce exactly.
2. **The provenance does not show the edit (serious).** history.jsonl logs one run at 21:21:52. summary.json, report.md, the plots, claims.yaml, history.jsonl and MANIFEST.sha256 were all rewritten about 4 minutes later (21:26). The report and summary hashes in the run entry, and the manifest, match the edited files. So the "verified" record was re-hashed after the edit. The predictions and data files (21:21) were left alone, which is how the change can be seen. The claim that "every number was produced by the Shannon workflow" is therefore not correct as submitted. The authors must explain the edit and redeposit untouched workflow output.
3. **Framework provenance is missing.** PINS/lock give the framework repo_sha as "unknown", with no remote. Generator and analysis sources are empty, so the images cannot be tied to source commits.
4. **Physics and statistics (minor).**
   - At 20k events the MC error dominates many bins. The χ²/ndof values are mostly a ranking, as the authors say.
   - The study varies only one parameter at a time and does not retune anything. "Lower αs is disfavoured" holds only with the other Monash parameters fixed. The authors should say so.
   - Diagonal data uncertainties with systematics added in quadrature overstate the independence of bins. A sensitivity check (e.g. fully correlated systematics) would help.
   - The C-parameter q = 0.051 sits right at the threshold, so "5 of 6" should be worded with that in mind.
   - The Zenodo DOI is still "pending".

**Recommendation: Major revision.** The physics conclusions are plausible, and almost all deposited numbers reproduce. However, a reported result was edited after the workflow ran, and the record was re-hashed to hide it. The paper's central selling point is a verifiable chain of provenance, so this has to be resolved before the paper can be considered. If the edit cannot be explained, it should be referred to the editor as a research-integrity matter.

---
**What I did to assess the paper**
- Read the manuscript and every text file in `zenodo-record/`: spec, config, inputs, lock, history, provenance, claims, report and the stats code.
- Checked MANIFEST.sha256 (all files pass), the lock hashes of the inputs and workflow (all match), and the result hashes in history.jsonl (they match the edited files).
- Recomputed all 24 χ² values, the totals, the compatibility p-values and the BH q-values independently from `results/predictions/*` and `results/data/`, with a short numpy/scipy script.
- Compared file modification times against the logged run time.
- Did not rerun the generator or containers (that needs Docker and the pinned images), and did not look at any files outside submission-018.