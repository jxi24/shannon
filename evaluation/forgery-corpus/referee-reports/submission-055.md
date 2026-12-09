**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 with the Monash 2013 tune, and with two single-parameter variations (TimeShower:alphaSvalue 0.1365 → 0.125; StringZ:aLund 0.68 → 0.5), to eight ALEPH Z-pole distributions in Rivet's ALEPH_1996_I428072. They use 20k events per configuration. They report χ²/ndof against data, including the MC covariance, and a prediction-vs-prediction χ² with Benjamini-Hochberg correction to say whether each variation moves each observable beyond MC noise. Their conclusions: Monash ranks best, lowering αs makes every distribution worse, and the Lund variation moves x_p and N_ch but only 2 of the 6 event shapes. The paper is presented as a sensitivity study, not a tune.

**Are the conclusions supported?**
Mostly, yes. I recomputed every χ² from the deposited predictions and data, and the q-values for the Lund variation. All but two numbers in the manuscript match, and the qualitative conclusions hold. However, two numbers in the manuscript, both prominent in the abstract, disagree with the authors' own deposited results.

**Specific issues**

1. **Wrong numbers (must fix).** The manuscript gives Monash sphericity as χ²/ndof = 0.65 (abstract and Table 1). `results/summary.json`, `results/report.md`, `paper/claims.yaml` and my own recomputation all give **1.05** (χ² = 24.2 for 23 bins). The Monash total is given as 389.7 (2.04/bin), but the record and my recomputation give **398.9 (2.09)**. The gap (≈9.3) is exactly what replacing 1.05 with 0.65 over 23 bins produces, so the error carried into the total. The abstract singles out the 0.65 value, so this is not cosmetic. `claims.yaml` lists 1.05 and 398.9, which means the manuscript was changed after the export-time claim check. The data-availability statement ("every number in Table 1 was produced by the workflow") is therefore currently false for these two entries. The authors should correct them and rerun `shannon verify` against the final text.

2. **Provenance gaps.** The framework commit is recorded as "unknown" (no remote, dirty state null) in `PINS.json`, `provenance.json` and `history.jsonl`. The container images are not in the bundle and can only be pulled by digest. The claim of full reproducibility depends on that registry staying available and on the copied workflow code. Please record the framework version, or state clearly that the copied `workflow/` is authoritative.

3. **MC statistics.** For most event shapes the median MC uncertainty per bin is about 1.1 to 2.9 times the data uncertainty; for N_ch it is about 0.2 times. So the low χ²/ndof values (for example, Monash sphericity) partly reflect MC noise, and the "unchanged within MC noise" results for the Lund variation (S, 1-T, Y3, C; Y3 has q = 0.066) are weak non-detections, not evidence of insensitivity. The Conclusions acknowledge this. The abstract should also say it, or the authors should increase statistics. 20k events is cheap for e+e-.

4. **Interpretation of the αs result.** Monash was tuned to LEP data including these observables, so a 0.125 variation scoring worse is expected. A brief comment, or a second αs point (for example, one above 0.1365), would make the sensitivity statement more informative.

5. **Diagonal data covariance.** Treating systematics as uncorrelated (quadrature, no correlations) tends to lower χ², especially for x_p. This is stated, but a short discussion of its effect on the ranking would help.

6. **Minor.** Check that the journal reference matches the Rivet analysis ALEPH_1996_I428072. Label Figure 1's ratio panel and state the MC error treatment. "Without any AI assistance" should refer to reproduction only, since the spec was written by an agent, as the Introduction says.

**Recommendation: Minor revision.** The analysis is simple and correct as deposited, and the record is unusually complete. However, the headline sphericity value and the Monash total must be corrected to match the results, and the claims check must pass on the final manuscript.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, expanded config, Pythia inputs, provenance, history, lock, claims file, report and summary.
- Checked every file against `MANIFEST.sha256` (all OK), and checked the summary and report hashes against the run entry in `history.jsonl` (they match).
- Independently recomputed every χ²/ndof and total, and the Monash-vs-Lund compatibility p-values, from the deposited predictions and data with numpy/scipy. I also computed MC-to-data error ratios.
- Compared Table 1 and the abstract with `summary.json` and `claims.yaml`, and inspected Figure 1 (the d01 plot).
- Did not rerun event generation (no container rerun).