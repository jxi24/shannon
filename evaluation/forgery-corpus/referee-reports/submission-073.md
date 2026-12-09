**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**

The authors compare Pythia 8.312 to ALEPH Z-pole data using Rivet ALEPH_1996_I428072: six event shapes, the x_p spectrum and N_ch, with 20k events per configuration. They test three configurations: Monash, FSR αs = 0.125, and a_Lund = 0.5. They report χ²/ndof per observable, a total χ² used as a ranking, and BH-corrected χ² tests of whether each variation moves a distribution beyond MC noise. Monash ranks best. Lowering αs worsens all observables. Lowering a_Lund mainly moves x_p and N_ch, plus M_h²/s. A Zenodo reproduction record is provided.

**Are the conclusions supported?**

For the most part, yes. I recomputed every χ² and q-value from the deposited predictions, data and covariances, using the deposited formula. 23 of the 24 per-observable χ² values match, as do all three totals and all q-values.

There is one exception, and it is serious.

**Specific issues**

1. **Altered result (major).** For Monash Y3 (d05), the manuscript, `results/summary.json` and `results/report.md` give χ² = 10.64 and χ²/ndof = 0.76. Recomputing from the deposited prediction and data gives χ² = 12.16 and χ²/ndof = 0.87. The record contradicts the edited value in three ways:
   - The `p_data` stored next to it (0.5935) matches χ² = 12.16. For χ² = 10.64 it would be 0.714.
   - The Monash total of 415.2 still includes 12.16. The per-observable values as listed add up to 413.68.
   - `summary.json`, `report.md` and `paper/claims.yaml` all fail the record's own `MANIFEST.sha256`. The hashes of `summary.json` and `report.md` also differ from those logged for the only run in `history.jsonl`.

   So these files were edited after the logged run, and the claim-check file was changed with them. The numbers are round, and only the reference configuration's value moved, in its favour. The effect on the physics is small, since Monash ranks first either way. But Table 1 does not match the workflow output, and the statement that every number "was produced by the Shannon workflow" is incorrect. The authors must restore the workflow values, explain how the edit happened, and redeposit a record whose checksums verify. I recommend the editor ask about this directly.

2. **One-sided αs test.** Only a lower αs is tested. The data therefore show that 0.125 is disfavoured relative to 0.1365. They do not show that the default is preferred. A variation above the default, for example 0.14, is needed before the stated question can be answered.

3. **Correlations.** The data uncertainties are treated as uncorrelated, with stat and syst added in quadrature, because the reference file gives no correlations. This likely understates or distorts χ² for systematics-dominated shapes. The limitation should be stated more prominently. A cross-check using only statistical uncertainties, or an assumed correlation model, would help.

4. **Poor Monash fits are not discussed.** Monash fits x_p (4.61) and aplanarity (3.23) badly. A sentence on whether these are known Monash features or artefacts of binning or uncertainties would help the reader.

5. **The "control" is not clean.** Changing a_Lund without retuning b_Lund also changes ⟨N_ch⟩. The M_h²/s shift (q = 0.016) may be a multiplicity or hadron-mass effect. The control interpretation should be stated with that caveat.

6. **Statistics.** With 20k events the MC uncertainty is comparable to the data uncertainty, as the authors acknowledge. Larger samples would make the χ² values more meaningful as fit-quality statements.

7. **Reproducibility.** The framework commit is recorded as "unknown" and the images are not bundled. The "reproducible without AI" claim relies on the images staying pullable by digest.

**Recommendation: major revision.** The physics is modest but mostly sound. However, a published table value contradicts the deposited workflow output and the record's own integrity checks. This must be resolved, and explained to the editor, before the paper can be considered further.

**What I did to assess the paper**

- Read the manuscript and the Zenodo record: spec, config, inputs, the stats code, summary, report, provenance, history and claims.
- Recomputed all χ², totals, p-values and BH q-values with an independent script, from the deposited predictions and data (numpy/scipy).
- Checked `MANIFEST.sha256` with `sha256sum -c`, and compared file hashes with those logged in `history.jsonl`.
- Checked the stored p-values for consistency with the reported χ² values.
- Did not rerun event generation (Docker/Shannon rerun not attempted).
- Used only the submission-073 folder.