**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare three Pythia 8.312 configurations with ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, the x_p spectrum and N_ch. The configurations are Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5, with 20k events each. Fit quality is a χ² that combines the data uncertainties (diagonal) with the MC covariance. Whether a variation shifts an observable is tested with a χ² between the two predictions, using Benjamini-Hochberg-corrected p-values. The paper concludes that Monash ranks best. Lowering αs worsens every observable. Changing a_Lund mainly moves x_p and N_ch, and among the event shapes it moves only aplanarity. The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?**
Mostly, yes. I recomputed every χ² and the variant-vs-Monash comparison p-values from the deposited predictions and data, and they match `summary.json` exactly. All MANIFEST checksums verify. The run inputs contain the stated settings. The headline claims follow from the results: the ranking, the αs effect (q ≤ 6.7e-32) and the a_Lund effect on x_p and N_ch. However, the manuscript does not match its own record in two places, and one interpretive statement understates a limitation that matters.

**Specific issues**
1. **Transcription errors (must fix).**
   - Table 1 gives Monash M_h²/s as χ²/ndof = 0.18. The record (`summary.json`) and the authors' own `claims.yaml` both give 0.28 (χ² = 5.97/21).
   - The Monash total is given as 429.5 (2.25) in the abstract and in Table 1. The record gives 431.7 (2.26), which is also the value in `claims.yaml`.
   - So the manuscript was edited after the claims check, or was never checked against it. The paper says that every number was produced by the workflow, and that statement is currently false. Please rerun `shannon verify` on the final text.
2. **MC statistics dominate the uncertainty.** The paper says MC uncertainty is "comparable to or larger than" the data uncertainty. In fact, for the Monash sample the median ratio of MC variance to data variance per bin is 8.3 for sphericity, 4.9 for aplanarity, 3.8 for thrust, 3.9 for C and 2.3 for x_p. The MC uncertainty is larger in 83–96% of bins for these observables (N_ch is the exception). Two consequences:
   - The data-vs-MC χ² values are strongly diluted. The low Monash values (e.g. M_h²/s at 0.28) mainly reflect MC noise, not good agreement.
   - "Unchanged within MC noise" for the a_Lund variant is a statement about the test's lack of power, not evidence of no effect. Sphericity and C-parameter sit at q = 0.053, right on the threshold, so the "1 of 6 event shapes" count is fragile.
   - At ~1 CPU-minute per 20k events, raising the statistics by 10–50× is cheap and would settle the a_Lund question. I strongly recommend it.
3. **The αs comparison needs context.** Pythia's FSR αs(mZ) = 0.1365 is an effective one-loop shower parameter. It is not the MS-bar αs. Please say that 0.125 is a value within the shower's own scheme. Please also say whether the shower settings that compensate in Monash (the αs running order and the CMW option) were held fixed. Otherwise readers may take the result as a statement about αs itself.
4. **The total χ² sums correlated observables**, all measured on the same events. The authors acknowledge this and use the total only as a ranking, which is appropriate. Quoting the total χ²/ndof in the abstract nonetheless invites a goodness-of-fit reading, and I suggest dropping it there.
5. **x_p is poorly described even by Monash** (χ²/ndof = 4.9). Some comment is warranted: for example, which region of x_p fails, and whether this is a known feature of Monash.
6. **Minor points.**
   - Different seeds per variant are fine, but please state them.
   - The provenance records the framework commit as "unknown", which weakens the reproducibility claim. Please record it.
   - Figure 1 should label the variants with physical parameter values and give the observable name, not only the analysis-path ID.

**Recommendation: minor revision.** The physics content is modest but correct, and the deposit is unusually complete and verifiable. The numerical inconsistencies (issue 1) must be fixed. The MC-statistics limitation (issue 2) should be stated more strongly, or removed by generating more events.

**What I did to assess the paper**
- Read the manuscript and the README files, spec, expanded config, claims file, report, summary and provenance in the Zenodo record.
- Checked all 55 files against MANIFEST.sha256 (all OK).
- Checked the Pythia command files and seeds for each variant against the stated setup.
- Read the statistics code (stats.py) and the BH application in analysis.py.
- Independently recomputed every data-vs-MC χ², the totals and the variant-vs-Monash comparison p-values from the deposited prediction and data JSON (numpy/scipy). All matched `summary.json`.
- Compared each number in the manuscript with the record and with `claims.yaml`, which found the 0.18 and 429.5 discrepancies.
- Computed per-bin MC/data variance ratios.
- Inspected Figure 1 (the sphericity plot).
- Did not rerun event generation (no Docker or pinned images used); used only the submission-040 folder.