**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 to ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch) for three configurations at 20k events each: Monash, a lowered FSR αs, and aLund = 0.5. They find that Monash has the lowest total χ² (422.3/191). The αs variation worsens every distribution. The aLund variation moves x_p and N_ch, and moves two of the six event shapes (aplanarity and thrust) beyond MC noise. The paper presents itself as a sensitivity study, not a tune, and states that it is fully reproducible from the Zenodo record.

**Are the conclusions supported?** Only in part. Every number in Table 1 and in the q-values matches `results/summary.json`. However, the record shows that the αs variation actually generated was **not** αs = 0.125, the value stated in the abstract, Sec. 2, Table 1 and Sec. 4.

**Major issue**

1. **Wrong parameter value for the αs variation.** The Pythia input that actually ran (`study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`) contains `TimeShower:alphaSvalue = 0.13`. The expanded config (`study/config/config.yaml`) also gives 0.13, in both its settings and its question text. Both files match the hashes in `study.lock.json`, and `provenance.json` reports `inputs_match_lock: true`. In contrast, `study/spec.yaml` says 0.125, and its sha256 (43b896c9…) does **not** match the `spec_sha256` recorded in the lock, the provenance and the run history (5b983b93…). `results/report.md` also says 0.125, although the report code renders that text from the config, which says 0.13. The most likely explanation is that the spec and the report were edited after the run, and MANIFEST.sha256 was then regenerated, so the manifest check still passes. Either way, the αs column of Table 1 and every statement about "αs = 0.125" describe a run made with αs = 0.13. This must be corrected and explained. The authors should either rerun at 0.125 from an unmodified spec, or restate all claims for 0.13. They should also say how the record came to be inconsistent. As it stands, the claim that the results are reproducible from the deposited record is not supported, because re-rendering from the deposited spec would give different inputs.

**Minor issues**

2. **MC statistics.** In the deposited predictions, the Monash MC uncertainty exceeds the data uncertainty in most bins of every event shape and of x_p (for example 22 of 23 bins for sphericity and 42 of 46 for x_p). It is smaller only for N_ch. The caveat in Sec. 4 understates this: the χ² values are dominated by MC. The authors should increase statistics substantially (≥10⁶ events is cheap for e+e-) before drawing any conclusions about the event shapes.
3. **Correlations.** The data covariance is diagonal, with statistical and systematic errors added in quadrature. Systematics in event-shape measurements are strongly correlated between bins, so χ²/ndof values near 1 are not meaningful. This deserves an explicit statement.
4. **Monash and x_p.** Monash already gives χ²/ndof = 5.5 for x_p. This should be discussed (binning, the low-x_p region, or the treatment of the data errors) before x_p is used as the discriminating observable.
5. **Physics scope.** A single downward step in αs (and a single step in aLund) cannot address the question posed. A scan with at least one upward variation would be needed to show that Monash sits near a minimum.
6. The figure that the text calls Figure 1 is not included in the manuscript itself. It should be included with a caption.
7. ndof = number of bins ignores normalisation constraints. This is minor, but it should be stated.

**Recommendation: major revision.** The parameter mismatch in issue 1 alone means the paper currently misreports what was computed. Once it is resolved, and statistics are increased, this could become a useful short sensitivity note.

---
**What I did to assess the paper**
- Read the manuscript and the Zenodo record's README, spec, config, lock file, provenance, history, claims file and report.
- Checked every Table 1 value, the totals and the q-values in the text against `results/summary.json`. All of them match.
- Compared the Pythia input files that were actually run with the spec, which revealed αs = 0.13 against the stated 0.125.
- Ran `sha256sum -c MANIFEST.sha256` (it passes) and recomputed file hashes against `study.lock.json` (the spec.yaml hash does not match the recorded spec_sha256).
- Inspected the report-rendering code in `workflow/shannon/analysis.py` to see where the report's variant text comes from.
- Compared the MC and data per-bin uncertainties in the deposited predictions and data JSON files.
- I did not rerun the event generation (it needs Docker images pulled by digest), and I used only files in the submission-034 folder.