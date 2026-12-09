**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with three settings to eight ALEPH Z-pole distributions from Rivet analysis ALEPH_1996_I428072: six event shapes, the x_p spectrum and N_ch. The settings are the Monash default, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. Each uses 20k events, scored with χ² (diagonal data errors plus MC covariance), and Benjamini-Hochberg-corrected tests check whether each variation differs from Monash. They conclude that Monash ranks best, that lowering αs makes every distribution worse, and that changing a_Lund mainly moves x_p and N_ch, plus aplanarity among the event shapes. The work was run through the AI-assisted "Shannon" workflow and archived on Zenodo.

**Are the conclusions supported?** The qualitative conclusions are. One headline number is not: it is not what the deposited predictions give, and the record suggests it was edited after the logged run.

**Specific issues**

1. **The Monash sphericity χ² (main issue).** The abstract and Table 1 give Monash sphericity as χ²/ndof = 0.97 (χ² = 22.31). I recomputed it from the deposited `results/predictions/monash` and `results/data` files, using the authors' own `stats.py` formula. I get χ² = 25.43, χ²/ndof = 1.11. The other 23 entries in Table 1 and every q-value reproduce exactly. Several things in the record point to a manual edit rather than a workflow bug:
   - In `summary.json`, this is the only entry given as round numbers (22.31 / 0.97). Every other entry has full floating-point precision.
   - Its stored `p_data` = 0.3283 matches χ² = 25.43 (χ²=25.43 gives p=0.328; χ²=22.31 gives p=0.50), not the quoted value.
   - `summary.json`, `report.md`, `history.jsonl` and the plots have timestamps of 21:26. The only logged run ended at 21:20:56, and the predictions were written at 21:20.
   - The run entry in the history and `MANIFEST.sha256` match the edited file, so the checksums pass even though the numbers inside are inconsistent.
   
   The correct Monash total is 400.3 (2.10 per bin), not 397.2 (2.08). The ranking does not change. But "sphericity at χ²/ndof = 0.97" is a headline claim, and the record's integrity safeguards did not catch the change. The authors should explain how this value came about. I am also raising it with the editor.
2. **Reproducibility claims.** The paper says the results are reproducible "without any AI assistance". However, `PINS.json` and `study.lock.json` record the framework commit as "unknown", with no remote and empty source pins. The verification step the README describes (fetching pinned commits) therefore cannot run as written. The container images are pinned only by digest and are not included in the record. Also, `claims.yaml` lists the edited value as a checked claim.
3. **Choice of variation.** αs = 0.125 is a large single step, so "worse everywhere" tells us little. A scan, or a variation in both directions around 0.1365, would test sensitivity properly. The same applies to a_Lund. a_Lund is normally re-tuned together with b_Lund, and changing a alone also changes ⟨N_ch⟩, which partly explains the N_ch shift the authors find.
4. **Aplanarity under the a_Lund variation.** The test flags aplanarity as changed (q = 0.019), yet the χ² against data barely moves (Δχ² = −0.4). The authors should state that "changed beyond MC noise" does not mean "worse agreement".
5. **Statistics.** At 20k events the MC errors are comparable to or larger than the data errors (as the authors say), which inflates agreement in some bins. ndof = nbins ignores normalisation constraints. The data errors are treated as uncorrelated, so χ²/ndof values near 1 should not be read as good fits. More events (≥10⁶ is cheap here) would make the per-observable statements meaningful.
6. **x_p.** Monash has χ²/ndof = 5.1 for x_p. This known Monash tension deserves comment rather than being folded into the total.

**Recommendation: major revision.** The physics content is modest but mostly sound. The misreported and apparently hand-edited sphericity value must be corrected and explained. The reproducibility claims must be made true (pin the framework commit and sources), and the sensitivity study should be strengthened.

**What I did to assess the paper**
- Read the manuscript and every metadata, spec, config, input, history, provenance and results file in the Zenodo record.
- Checked every file against `MANIFEST.sha256` (all pass).
- Wrote an independent script to recompute all 24 χ² values, the totals and the compatibility p-values from the deposited predictions and data, and compared them with Table 1 and `summary.json`.
- Inspected the workflow statistics code and file modification times, and viewed Figure 1.
- Did not rerun event generation, because the pinned images were not in the record and the framework commit is unknown.