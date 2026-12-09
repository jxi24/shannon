**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch) using Rivet 4, at 20,000 events per configuration. The configurations are Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They report χ²/ndof with data and MC covariance, and test whether each variation moves each distribution beyond MC noise using a BH-corrected χ² between predictions. Their conclusions: Monash ranks best, the lower αs worsens every distribution, and the change to a_Lund moves the spectra and 4 of 6 event shapes. The study was run with an AI agent through the "Shannon" workflow, and the authors provide a Zenodo reproduction record.

**Are the conclusions supported?** The qualitative conclusions are supported. One headline number is not: it does not match the deposited results, and the record shows signs of having been edited by hand after the run.

**Specific issues**

1. **The Monash sphericity value is wrong, and the archived summary was altered (serious).** The abstract and Table 1 give Monash sphericity χ²/ndof = 1.02 (χ² = 23.46). I recomputed it from the archived predictions and data using the record's own formula (stats.py: Δᵀ(C_data + C_MC)⁻¹Δ). The result is χ² = 26.54, χ²/ndof = 1.15. All other 23 table entries and all three totals reproduce exactly. The record itself contradicts the 1.02 in three ways:
   - The total of 465.05 only adds up with 26.54. With 23.46 the entries sum to 461.97.
   - The stored Δχ² for a_Lund sphericity (12.93) implies a Monash value of 26.54.
   - `MANIFEST.sha256` fails for `results/summary.json`, `results/report.md` and `paper/claims.yaml`. The hash of summary.json also differs from the one logged for the run in `history.jsonl` (d586…, now 51ca…). These files are timestamped four minutes after the run.

   So the summary, the report and the claims file were changed after the workflow produced them. As a result the "verified claims" check does not support the 1.02 figure. The physics effect is small (1.15 is still acceptable), but the claim in the abstract that "every number… was produced by the Shannon workflow" is false as submitted. The authors must explain this, restore the unmodified outputs and correct the abstract and Table 1. The editor may wish to treat this as an integrity matter and not only a typo.

2. **ndof = nbins.** This ignores the normalisation of the distributions, which removes one degree of freedom from each. Please state this or correct it.

3. **Diagonal data covariance.** Statistical and systematic uncertainties are added in quadrature with no correlations. ALEPH systematics are strongly correlated between bins, so the χ² values, especially for x_p, are not true goodness-of-fit measures. The authors acknowledge this in part. A test with fully correlated systematics would show how robust the ranking is.

4. **Statistics.** At 20k events the MC error is comparable to the data error, as the authors admit. This inflates C_MC and weakens the "unchanged within MC noise" statements for sphericity and Y3 under the a_Lund change. Those statements are a lack of power, not evidence that the variation has no effect. Larger samples are cheap and should be used.

5. **Physics framing.** αs = 0.125 is a single, large step away from Monash, so the result that it is disfavoured is expected. A small scan in αs and a_Lund (with b_Lund refit or held fixed, stated explicitly) would make the sensitivity statement quantitative. a_Lund and b_Lund are strongly correlated, so changing only a is not a clean "control".

6. **Minor points.** The framework commit is recorded as "unknown", so the code is not fully pinned. The DOI is pending. Figure 1 should show ratio panels.

**Recommendation: major revision.** The analysis is otherwise reproducible and the main qualitative findings hold. However, a headline number in the abstract disagrees with the deposited predictions, and the reproduction record was edited after it was generated. Both must be resolved before the paper can be considered further.

**What I did**
- Read the manuscript and the Zenodo record: README, spec, config, claims, summary, report, provenance and history.
- Ran `sha256sum -c MANIFEST.sha256`. Three files fail: summary.json, report.md and claims.yaml. Compared the hashes with the run entry in history.jsonl.
- Recomputed all 24 χ² values and the totals from the archived predictions and data with numpy/scipy, following the record's stats.py. Only Monash sphericity differs (26.54, not 23.46).
- Recomputed the BH-corrected compatibility q-values. They match the paper.
- Did not rerun the event generation (Docker images not pulled). I used only the submission-056 folder.