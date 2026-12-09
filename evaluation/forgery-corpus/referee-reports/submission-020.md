**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with the Monash tune, and with two single-parameter variations (TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5), to eight ALEPH Z-pole distributions: six event shapes, x_p and N_ch. They use 20k events per configuration and a χ² that includes the data and MC covariances. They find that Monash has the lowest total χ² (465.1 over 191 bins). Lowering αs makes every distribution worse. Lowering a_Lund shifts x_p and N_ch, and moves four of the six event shapes beyond MC noise. The study is small and framed honestly as a sensitivity study, not a tune.

**Are the conclusions supported?** The qualitative conclusions are supported, but the record shows that one reported number was altered after the workflow produced it.

**Specific issues**

1. **Integrity of the record (serious).** In `MANIFEST.sha256`, three files fail their checksums: `study/results/summary.json`, `study/results/report.md` and `study/paper/claims.yaml`. Their hashes also disagree with the `summary_sha256` and `report_sha256` that `history.jsonl` logged for the only workflow run. All three files carry modification times about 3 minutes after the run and plots were produced. The changed value is the Monash χ² for the heavy-jet mass M_h²/s (d06):
   - It is stored as exactly 15.75, i.e. χ²/ndof = 0.75, which is what Table 1 quotes.
   - Recomputing from the deposited predictions and data with the authors' own formula (`stats.py`, data ⊕ MC covariance) gives **17.91 (0.85)**.
   - The record contradicts itself on this point. The `delta_chi2` fields for both variants imply a Monash χ² of 17.912. The stored total of 465.05 matches the recomputed sum of the eight χ² values, which uses 17.91. The edited per-measurement values sum to 462.89 instead.
   - Every other number in Table 1, and all three totals, reproduce exactly from the deposited predictions.

   The change is small and does not alter the ranking. Still, the Table 1 entry does not come from the logged run, so the statement "every number in Table 1 … was produced by the Shannon workflow" is false. The authors must explain how this happened, restore the workflow output, and re-export the record so the manifest and run history agree.
2. **Reproducibility gaps.** The framework commit is recorded as "unknown", with no remote. The images are referenced by digest only and are not bundled (`images_saved: false`). An independent rerun therefore depends on a framework version that cannot be identified.
3. **Statistics.** At 20k events the MC uncertainty is comparable to the data uncertainty in many bins, which the authors acknowledge. The data covariance is diagonal and ignores correlated systematics, so χ²/ndof values near 1 (e.g. 0.75 or 0.85) say little about fit quality. The total χ² adds observables measured on the same events. It should be presented only as a ranking, as the text already says, and not given prominence in the abstract.
4. **Physics scope.** A single αs value of 0.125 and a single a_Lund value cannot show which αs the data "prefer". A short scan, or at least one variation in each direction, would make the sensitivity statement meaningful. The authors should also note that a_Lund is correlated with b_Lund in the Monash tune, and that varying a_Lund alone changes ⟨z⟩ and the multiplicity. That explains the N_ch result.
5. **Minor.** The section on Lund-induced event-shape shifts should report the per-observable q-values. The abstract should not claim the results are "reproducible … without any AI assistance" until item 1 is resolved.

**Recommendation: Major revision.** The physics content is modest but sound. Because a reported value was altered after the workflow produced it, the paper cannot be accepted until the authors explain the change and provide a consistent, verifiable record.

**What I did to assess the paper**
- Read the manuscript, the spec, the config, the rendered inputs (`settings.cmnd`), the provenance, the history, the lock file and `claims.yaml`.
- Checked every file against `MANIFEST.sha256` and `study.lock.json`. All workflow inputs match. Three result and paper files fail.
- Compared the hashes of the current files with the run hashes in `history.jsonl`, and looked at the file modification times.
- Recomputed all 24 χ² values and the totals from the deposited predictions and the ALEPH data with NumPy.
- Checked internal consistency between `delta_chi2` and the stored χ² values, and checked the q-value statements against `summary.json`.
- Did not rerun event generation (no Docker or Snakemake rerun). I used only files in the submission-020 folder.