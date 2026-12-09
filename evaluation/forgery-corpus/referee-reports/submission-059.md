**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions through Rivet (ALEPH_1996_I428072), using 20,000 events per configuration: Monash 2013, FSR αs(mZ) lowered to 0.125, and Lund a lowered to 0.5. They report χ²/ndof per observable and test whether each variation changes the prediction beyond MC noise (BH-corrected q-values). Their conclusions are that Monash ranks best, that lower αs worsens every observable, and that the a_Lund change mainly moves x_p and N_ch but also shifts 5 of 6 event shapes. The study is openly presented as a low-statistics sensitivity check, not a tune.

**Are the conclusions supported?** Qualitatively, yes. I recomputed every χ² and every compatibility p-value from the deposited predictions and data with the deposited statistics recipe. The rankings, the totals (396.8 / 3275.2 / 775.3 over 191 bins) and the q-value statements reproduce. But the record has an integrity problem the authors must explain before I can recommend publication.

**Specific issues**

1. **A Table 1 entry does not match the deposited predictions, and the results files were changed after the run.** For Monash on M_h²/s (d06), the manuscript, `summary.json`, `report.md` and `claims.yaml` give χ² = 12.39, χ²/ndof = 0.59. Recomputing from `predictions/monash/LEP1_Z_hadrons.json` gives χ² = 14.00, χ²/ndof = 0.67. Three things confirm that the value was edited by hand rather than produced by the workflow:
   - It is the only entry with round numbers (12.39 = 0.59 × 21).
   - The Monash total of 396.76 matches 14.00, not 12.39.
   - The a_Lund Δχ² stored for d06 (+2.70) implies a Monash χ² of 14.00.

   In `MANIFEST.sha256`, exactly these three files fail: `summary.json`, `report.md` and `claims.yaml`. The summary and report hashes logged in `history.jsonl` for the only run also differ from the deposited files. All the inputs, the configuration and the workflow files do match `study.lock.json`. The physics change is small: Monash still beats a_Lund = 0.5 on d06 (0.67 vs 0.80). Even so, the statement that "every number in Table 1 was produced by the Shannon workflow" is false as submitted, and so is the reproducibility claim in the abstract. The authors should correct the entry, deposit unmodified workflow outputs, and explain how the change happened.
2. **Framework provenance is missing.** The framework commit is recorded as "unknown" with no remote, and `sources` is empty for both images. A third party can pull the images by digest but cannot tie the statistics code to a released version. Please record the framework version.
3. **Statistics.**
   - With diagonal data errors (stat ⊕ sys, no correlations), the χ²/ndof values, particularly for x_p, are hard to read as goodness of fit. The authors say this, but the abstract still quotes numbers to three significant figures.
   - Each configuration was run with only one seed. For borderline cases (C parameter q = 0.051, aplanarity and Y3 at q = 0.042), the claim of "5 of 6 event shapes" depends on the seed. Please repeat with independent seeds or more events.
   - Summing correlated observables into one total should stay explicitly a ranking only, as stated.
4. **Physics scope.** αs = 0.125 is a large step, and at this level it is a well-known result. Adding a variation above Monash (e.g. 0.145), or a short scan, would turn this into a genuine sensitivity statement and show where the minimum lies. The "control" interpretation of a_Lund is undercut by its event-shape effect, and should be discussed alongside the a–b correlation (StringZ:bLund held fixed).
5. **Minor.**
   - The Zenodo DOI is still pending.
   - Figure 1 should state the MC uncertainty band.
   - Please specify the Rivet version (4.1.4 per provenance) in the text.

**Recommendation: Major revision.** The physics content is modest but sound, and it reproduces from the deposited predictions. However, a reported value disagrees with the authors' own archived output, and the results files fail their checksums. A corrected, verifiable record and an explanation are required.

---
**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, lock file, history, provenance, summary, report and claims.
- Checked every file against `MANIFEST.sha256` (3 failures) and against `study.lock.json` (all match). Compared the result hashes logged in `history.jsonl` with the deposited files (they differ).
- Independently recomputed all 24 χ² values, the totals and the 16 prediction-compatibility p-values from the deposited predictions and data, following the deposited `stats.py` method (numpy/scipy).
- Checked the Pythia settings files against the stated variations and Monash defaults.
- Did not rerun event generation, which needs docker and the pinned images. I used only the submission-059 folder.