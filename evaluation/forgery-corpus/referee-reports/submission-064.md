**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper runs Pythia 8.312 with the Monash tune and with two one-parameter changes: TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. Each configuration has 20k events and is compared with eight ALEPH Z-pole distributions through Rivet (ALEPH_1996_I428072). The χ² uses diagonal data uncertainties plus the MC covariance. Monash has the lowest total χ². The lower αs makes every distribution worse. The change to a_Lund mainly moves x_p and N_ch, and among the event shapes it significantly moves only aplanarity. The authors present it as a sensitivity study, not a tune.

**Are the conclusions supported?** The qualitative conclusions are supported by the deposited predictions. I recomputed every χ², p-value and compatibility test from the archived data and prediction files, and all of them match except one. That exception is a serious problem with the record.

**Specific issues**

1. **Altered value in the record (main issue).** For N_ch (d18), the summary.json, report.md and claims.yaml files give Monash χ² = 16.64, χ²/ndof = 0.64. Recomputing from the archived prediction and data gives χ² = 18.905, χ²/ndof = 0.73. Several things show the 16.64 value was entered after the run and was not produced by the workflow:
   - The p-value stored next to it (0.8404) belongs to χ² = 18.905.
   - The stored total of 409.85 also needs 18.905. With 16.64 the total would be 407.59.
   - The values 16.64 and 0.64 are suspiciously round, where every other entry has full precision.
   - summary.json, report.md and claims.yaml all fail the record's MANIFEST.sha256 check.
   - The hashes of summary.json and report.md differ from those logged for the only successful run in history.jsonl.
   - These three files are timestamped about five minutes after the run.

   The scientific effect is small, since 0.73 against 0.64 changes no conclusion. But it means Table 1 does not fully come from the workflow, which contradicts the Data-availability statement. It also means the "verified claims" mechanism has been bypassed. The authors must explain this change and restore the workflow output: N_ch Monash χ²/ndof = 0.73. They should also deposit a record that passes its own checksum verification.

2. **"Unchanged within MC noise" is not "no effect."** With 20k events and q > 0.05, the Lund variation is simply not resolved for five event shapes. The text should say this, or give the sensitivity, e.g. the smallest shift that could have been detected. More events would make the event-shape statement meaningful.

3. **Physics of the a_Lund control.** Changing aLund without retuning bLund shifts the mean ⟨z⟩, and with it the multiplicity. So the "control" is not a clean fragmentation-shape change. This should be discussed, or bLund should be compensated.

4. **Statistics.** The data covariance is diagonal, with statistical and systematic uncertainties added in quadrature, which ignores correlated systematics. The authors do say the total χ² is only a ranking, which is appropriate. The Monash misfit in x_p (4.44) and aplanarity (4.22) deserves at least a comment. Each variant uses a single seed. The ndof = nbins convention should be stated next to the table.

5. **Minor points.**
   - The framework commit is recorded as "unknown", which weakens the reproducibility claim.
   - The DOI is pending.
   - Figure 1 should state the event counts and that MC error bands are shown.
   - Reporting the variants' Δχ² against Monash in the text would help readers.

**Recommendation: major revision.** The physics content is modest but sound. The record, however, contains a reported number that does not match the workflow output, and that must be resolved before the paper can be accepted. I would ask the editor to request an explanation from the authors.

**What I did to assess the paper**
- Read the manuscript and the Zenodo README, spec.yaml, config.yaml, claims.yaml, summary.json, report.md, provenance.json, history.jsonl, PINS.json, the generator input cards and the statistics code (stats.py).
- With a separate Python script (numpy/scipy), recomputed all 24 data χ² values, their p-values, the 16 variant-vs-Monash compatibility tests and the totals from the archived data and prediction JSON files, and compared them with summary.json and Table 1.
- Ran `sha256sum -c MANIFEST.sha256`; three files failed. Compared the current file hashes with the run hashes logged in history.jsonl, and checked the file timestamps.
- Checked that the abstract and Section 3 statements (q-values, "1 of 6 event shapes", rankings) agree with the recomputed results.
- Did not rerun event generation, which would need docker and the pinned images. I used only materials in the submission-064 folder.