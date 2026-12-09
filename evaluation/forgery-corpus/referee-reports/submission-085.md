**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The author runs Pythia 8.312 in three configurations: Monash 2013, FSR αs(mZ) lowered to 0.125, and Lund a lowered to 0.5. Each run has 20k e+e- → Z → hadrons events. The predictions are compared via Rivet to eight ALEPH distributions: six event shapes, x_p and N_ch. The paper reports χ²/ndof per observable and a summed χ² used only for ranking. A two-sample χ² with Benjamini-Hochberg-corrected q-values tests whether each variation moves each distribution beyond MC noise. The conclusions are that Monash ranks best, that lowering αs worsens every observable, and that the a_Lund change mainly moves x_p and N_ch plus 2 of the 6 event shapes. The paper presents itself as a modest-statistics sensitivity study, not a tune.

**Are the conclusions supported?**
The qualitative conclusions are supported by the deposited record. However, two numbers in the manuscript do not match the record, and they need correcting before publication.

**Specific issues**

1. **Monash x_p and Monash total disagree with the record (must fix).** Table 1 gives χ²/ndof = 4.27 for Monash x_p (d09), and the Table 1 and abstract give a Monash total of 371.9 (1.95 per bin). The record's `results/summary.json` and `report.md` give 4.86 and 398.9 (2.09). I got 4.86 and 398.913 independently from the deposited data and predictions. The record's own `paper/claims.yaml` lists the quoted values as "4.86" and "398.9", so the submitted text was apparently edited after the claims were registered. The difference is consistent within itself: (4.86 − 4.27) × 46 ≈ 27 = 398.9 − 371.9. This does not change the ranking, but it makes Monash look better than it is, on exactly the observable where it fits worst. The author must restore the archived values or explain the discrepancy. The "1.95 per bin" in the abstract should read 2.09.

2. **x_p is poorly described even by Monash** (χ²/ndof ≈ 4.9, p ≈ 4e-25). This deserves a sentence of discussion: for example, which region of x_p fails, and whether it comes from the MC covariance at 20k events.

3. **Statistics.** The data covariance is diagonal because the reference file gives no correlations, so ALEPH systematics, which are strongly correlated between bins, are treated as uncorrelated. The paper says this, but it should state plainly that this makes the absolute χ²/ndof values unreliable, not only "imprecise". The two-sample tests are less affected. The paper should also state the family over which BH is applied (per variant, 8 tests, according to the record).

4. **Reproducibility statement.** The abstract says the results reproduce "without any AI assistance", while the Introduction says an AI agent wrote the specification. Both can be true, since the workflow itself is deterministic, but the wording should make the distinction explicit. In the record, the framework commit is "unknown" and the container images are not bundled, only pulled by digest. Long-term reproducibility therefore depends on registry availability, and this should be acknowledged.

5. **Minor.** Give the Figure 1 caption. Note that the αs variation (0.1365 → 0.125) is large relative to tuning uncertainties, so "worsens every event shape" is expected. A scan, or a variation in both directions, would make the study more informative. The Zenodo DOI is pending.

**Recommendation: Major revision.** The physics content is modest but sound, and the record is otherwise complete and self-consistent. However, a submitted headline number that differs from the archived result, and from the author's own claims file, has to be resolved before acceptance.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record's README, spec, config, claims file, report, summary, provenance and history.
- Verified all 55 SHA-256 checksums in `MANIFEST.sha256`. All pass. The hashes of `summary.json` and `report.md` match the run entry in `history.jsonl`.
- Recomputed every χ²/ndof and total from the deposited data and prediction covariances. They match `summary.json` exactly and match the manuscript except for the Monash x_p and total entries.
- Compared every value in Table 1 against `claims.yaml` and `summary.json`.
- Checked the Pythia inputs (settings.cmnd, seeds, event counts) and the generator driver's seed handling. They are consistent with the manuscript's Setup section.
- Did not rerun event generation (it needs Docker and the pinned images). I used only files in the submission-085 folder.