**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072) in three configurations: Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. They use 20k events each and eight distributions (six event shapes, x_p and N_ch). They report a χ² per observable that includes the MC covariance, a χ² between two predictions to ask whether a variation moves a distribution beyond MC noise (with Benjamini-Hochberg correction), and a total χ² used only for ranking. Their conclusions are that Monash ranks first, that the lower αs worsens every event shape, and that the a_Lund change moves x_p and N_ch and also 5 of the 6 event shapes.

**Are the conclusions supported?** Mostly, but one headline number is not reproducible from the deposited record.

**Specific issues**

1. **The Monash x_p χ² cannot be reproduced (major).** I recomputed every χ² from the deposited `results/data` and `results/predictions` files, using the deposited `stats.py` formula. 23 of the 24 Table 1 entries and all compatibility p-values agree to every digit. Monash x_p (d09) does not: Table 1 and `summary.json` give χ²/ndof = 2.47 (χ² = 113.5), but the deposited predictions give 3.98 (χ² = 183.1). The two lowest x_p bins alone have pulls of −7.0 and −5.5, and the deficit is visible in the deposited d09 plot. As a result, the abstract's "327.1 (1.71)" should be 396.8 (2.08), and the Δχ² values against Monash for the other variants also change. The ranking survives. However, the record's hashes and history do not explain how `summary.json` came to differ from the inputs it claims to summarise. The `claims.yaml` check only confirms that the paper matches `summary.json`, not that `summary.json` matches the predictions. The authors must explain this and regenerate the results.
2. **The framing of the a_Lund variation.** The spec calls a_Lund = 0.5 a "control". In fact it gives a lower χ² than Monash for 5 of 8 observables, including S, A, 1−T, Y3 and C. Monash wins on the total mainly because of x_p and N_ch. The abstract and conclusions should say this plainly rather than resting on the summed χ². Correlated observables from the same events are summed in that total, which the authors themselves acknowledge.
3. **MC statistics dominate the uncertainty.** In the deposited files the MC uncertainty is larger than the data uncertainty in most bins: the median ratio is 2.8 for S, 2.2 for A and about 2 for 1−T and C. Every χ² is therefore diluted, and several "q < 0.05" results for the Lund variation are marginal (q = 0.042 for A and Y3, 0.051 for C). The conclusion is correctly hedged, but 20k events is cheap for e+e− at the Z. I recommend at least 10⁶ events per configuration, after which the event-shape statements would be firm.
4. **Data covariance.** Treating stat ⊕ sys as diagonal ignores the strongly correlated ALEPH systematics. This should be stated as a limitation, and correlated systematics should be tried at least as a cross-check, because it affects the "beyond data" interpretation.
5. **Physics scope.** With a single lowered value (0.125), the study can only say that 0.125 is disfavoured relative to 0.1365. It does not show that the data prefer the Monash value. A short αs scan, or both an upward and a downward variation, would make the sensitivity claim meaningful. The motivation for 0.125 should also be given.
6. **Provenance gaps.** The framework commit is recorded as "unknown", and the image sources are empty. The reproducibility statement in the abstract is therefore weaker than claimed.
7. **Minor.** Give the formula for the compatibility χ², define the BH family (here the 8 observables for each variant), and add the missing digits to the Zenodo DOI.

**Recommendation: major revision.** The analysis is simple and largely sound, and most numbers check out. The irreproducible headline χ², the event-shape result being driven by MC statistics, and the framing of the total-χ² ranking need to be fixed before publication.

---

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, workflow code (`stats.py`, `analysis.py`), history, lock, provenance and `claims.yaml`.
- Checked all files against `MANIFEST.sha256` (all pass), and checked the summary and report hashes against `history.jsonl` (they match).
- Checked the Pythia settings files and the Monash default values (αs = 0.1365, a_Lund = 0.68).
- Independently recomputed all goodness-of-fit and compatibility χ², the p-values and the BH q-values from the deposited data and predictions. This found the d09 Monash discrepancy.
- Compared MC and data uncertainties bin by bin, and looked at the d01 and d09 plots.
- I did not rerun event generation (no Docker or pinned images available).