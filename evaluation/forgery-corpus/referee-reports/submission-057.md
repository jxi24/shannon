**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with ALEPH Z-pole data from Rivet analysis ALEPH_1996_I428072: six event shapes, x_p and N_ch. Three configurations are used, each with 20k events: Monash, FSR αs = 0.125, and aLund = 0.5. The fit uses a χ² that combines diagonal data uncertainties with the MC covariance, plus BH-corrected prediction-vs-prediction compatibility tests. The authors find that Monash ranks best (total χ² 396.1 over 191 bins), that lowering αs worsens every observable, and that lowering aLund mainly moves x_p and N_ch, plus aplanarity and M_h²/s.

**Are the conclusions supported?**
The qualitative conclusions hold. I recomputed every χ² and every compatibility p-value from the deposited predictions and data, and 23 of the 24 Table 1 entries match exactly. However, one number in Table 1, and therefore the Monash total in the abstract, does not follow from the deposited predictions. The record also shows signs that the results were edited after the logged run. I cannot recommend acceptance until this is explained.

**Specific issues**

1. **Monash C-parameter entry (d07) does not reproduce.** The deposited Monash prediction and ALEPH data give χ² = 24.46 (χ²/ndof = 1.02). `summary.json`, `report.md` and Table 1 instead give exactly 21.6 (0.90). The `p_data` stored next to it (0.4354) is the p-value for χ² = 24.46, not for 21.6 (that would be 0.603). So the χ² field was changed and the field derived from it was not. The correct Monash total is 398.9 (2.09 per bin), not 396.1 (2.07). The ranking does not change, but the paper's own Δχ² values for d07 and the totals are affected.

2. **Results changed after the logged run.** `history.jsonl` records one render and one successful run, finishing at 21:20:28. `summary.json`, `report.md` and all plot files carry timestamps around 21:26, and no later run is logged. The `summary_sha256` recorded in the history should be compared with the deposited file. The authors must regenerate all results in one logged run and correct Table 1 and the abstract. Because claims.yaml only checks that quoted numbers agree with `summary.json`, it cannot catch an edit made to `summary.json` itself. The statement that everything is "reproducible from the deposited record" is not true as submitted.

3. **Provenance is incomplete.** The framework commit is "unknown", no remote is recorded, and the pinned source lists are empty. `image_matches_sources: true` is therefore vacuous. The container images are not in the bundle; they are only referenced by digest.

4. **Physics scope.** Each parameter is varied once and in one direction only. This tests sensitivity but cannot show that the data "prefer" Monash over nearby values. A scan, or at least a variation on both sides, would make the result informative. aLund is known to control multiplicity and the x_p spectrum, so calling it a "control" is misleading, especially when bLund is not adjusted to compensate. Even Monash has a poor x_p description (χ²/ndof 4.86) and poor aplanarity (2.83), and the paper does not discuss either.

5. **Statistics.** The authors acknowledge that 20k events leave the MC uncertainty comparable to the data uncertainty, which inflates the denominator and makes the near-unit χ²/ndof values for Monash look good. More events, or showing that the results are stable as the sample grows, are needed before any goodness-of-fit language is used. Treating systematic uncertainties as uncorrelated bin to bin should be flagged as a limitation more prominently.

6. **Minor.** Give the Y3 compatibility result explicitly (q = 0.066, close to threshold). Define the "MC noise" criterion where it is first used in the abstract.

**Recommendation: major revision.** The physics content is modest but correct in direction. The altered d07 entry and the unlogged post-run changes to the results must be fully explained, and all results regenerated in a clean logged run, before the paper can be considered further.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (README, spec, config, the Pythia input settings files, provenance, lock file, history, claims.yaml, summary, report).
- Checked every file against MANIFEST.sha256; all match.
- Recomputed all 24 χ² values, the totals and the compatibility p-values from the deposited predictions and data, using the record's stated method (pinv of data covariance + MC covariance) with numpy/scipy, and cross-checked the `p_data` values.
- Compared file modification times with the run history.
- Did not rerun event generation (no Docker images available), and used no material outside the submission-057 folder.