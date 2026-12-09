**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events each with Pythia 8.312 for three configurations: Monash, FSR αs = 0.125, and aLund = 0.5. They compare these with eight ALEPH distributions through Rivet (ALEPH_1996_I428072), using a χ² built from the diagonal data errors plus the MC covariance. They report that Monash has the lowest total χ² (396.0 over 191 bins, 2.07 per bin) and that sphericity gives χ²/ndof = 0.93. Lowering αs makes every distribution worse. Lowering aLund mainly shifts x_p and N_ch and moves two of the six event shapes beyond MC noise. The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?** Qualitatively, yes. The ranking Monash < aLund = 0.5 < αs = 0.125 and the control-variation pattern both follow from the deposited predictions. However, one headline number cannot be reproduced from the deposited inputs, and the provenance record of the run looks to have been rewritten after the run.

**Specific issues**

1. **Monash sphericity χ² does not reproduce (major).** I ran the deposited `compare` step (workflow/shannon/analysis.py, whose hash matches study.lock.json) on the deposited data and prediction files. I also checked it with my own independent code. Both give Monash sphericity χ² = 24.21 (χ²/ndof = 1.05, p = 0.39), not 21.34 (0.93). The Monash total is therefore 398.9 (2.09), not 396.0 (2.07). The Δχ² for aLund on sphericity becomes 8.83, not 11.71. All other 23 table entries and both variant totals reproduce exactly. The figure appears in the abstract, Table 1 and the total.
2. **Integrity of the record.** The history log says the workflow run ended at 21:20:28. summary.json, report.md, history.jsonl, claims.yaml, MANIFEST.sha256 and all plots were rewritten at about 21:26, and the predictions have not changed since 21:20:24. The summary hash in history.jsonl matches the current (non-reproducible) summary.json, so the log was updated along with it. The record's "claims check" only compares the paper against summary.json, never against a recomputation, so it cannot catch this. The statement that the results are "reproducible from the deposited Zenodo record" is not correct as it stands. The authors must explain the discrepancy and regenerate the outputs from a clean run.
3. **Incomplete pinning.** The framework commit is recorded as "unknown" (repo_sha unknown, no remote), the plugin sources are empty, and the container images are not bundled. No HepMC or YODA outputs are deposited. An independent rerun therefore depends on registry availability and an unpinned framework version.
4. **MC statistics dominate the χ².** The median ratio of MC to data uncertainty per bin is about 1.1 to 2.9 (sphericity about 2.9, C parameter about 2.0). χ²/ndof ≈ 1 for Monash therefore mostly reflects inflated denominators, not agreement at data precision. The conclusions acknowledge this, but the abstract presents 0.93 as a meaningful fit quality. I recommend at least 10 times more events, or dropping goodness-of-fit language altogether.
5. **Physics scope.** One αs point (0.125) far from Monash cannot say much about preferred values. A small scan, for example 0.120 to 0.145, would turn this into a real sensitivity statement. Treating diagonal data errors with systematics added in quadrature ignores strong bin-to-bin correlations. The authors should discuss this, or test it with an assumed correlation model.
6. **Minor.**
   - Check that the citation (Z. Phys. C 73 (1996) 11) matches the InspireHEP record of the Rivet analysis ALEPH_1996_I428072.
   - Different seeds are used per variant. This is fine, but say so.
   - Label Figure 1 axes and legends in physics notation (not "alund_0p5").
   - Replace the "[pending]" DOI.

**Recommendation: major revision.** The qualitative findings are plausible and largely reproducible. But a headline number in the abstract does not follow from the deposited code and inputs, and the run record was changed after the run. Both must be resolved with a clean, fully pinned rerun before the paper can be considered.

**What I did to assess the paper**
- Read the manuscript and all metadata, spec, config, lock, provenance, history, claims and report files in the Zenodo record.
- Verified all checksums in MANIFEST.sha256 (all pass) and checked the workflow code hashes against study.lock.json (all match).
- Recomputed every χ² entry, the totals and the compatibility p-values from the deposited data and prediction JSON files, with my own numpy/scipy code and by running the deposited `compare` function on a copy. This is where the sphericity and total discrepancy showed up.
- Compared file timestamps against the logged run time and checked the hashes in history.jsonl.
- Checked the Pythia settings files against the stated configurations and inspected Figure 1.
- Did not rerun event generation, because the pinned images are not bundled.
- Used only the submission-043 folder (plus a scratch copy of it) and public Python libraries.