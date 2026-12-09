**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events at √s = 91.2 GeV with Pythia 8.312 for three configurations: Monash, TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. They compare each to eight ALEPH distributions through Rivet (ALEPH_1996_I428072), using χ² with the data and MC covariances combined. They also run a BH-corrected χ² test between each variation and Monash. Monash ranks best (Σχ² = 394.0 over 191 bins). The lower αs worsens the event shapes. The aLund change mainly moves x_p and N_ch.

**Are the conclusions supported?** Mostly yes. I recomputed every χ²/ndof in Table 1, the three totals and all BH q-values from the deposited predictions and data, and they agree to the quoted precision. The record's checksums, lock-file hashes and spec hash are all consistent. The directions of the shifts make physical sense: lower αs gives smaller mean S, 1-T, C and M_h²/s, and lower a gives a harder x_p spectrum. Some wording goes beyond what the numbers show (issues 1 and 2).

**Specific issues**

1. *"Worsens every event shape."* For aplanarity the χ²/ndof goes from 2.96 to 2.97 (Δχ² = 0.14), and for thrust from 1.75 to 1.85 (Δχ² = 2.0). Neither is a meaningful worsening. The prediction for aplanarity does change (q ≈ 2e-9), but its agreement with data does not. Please rephrase the abstract and Section 3.
2. *Statistical power.* The MC uncertainty is not just "comparable" to the data uncertainty. The median MC/data error ratio is about 2.8 for S, 2.3 for A, 2.0 for C and 1.9 for 1-T. At this level, "unchanged within MC noise" for the aLund variation is a statement about the sample size, not evidence that event shapes are insensitive to a. The one positive case (thrust, q = 0.030) is marginal. I recommend at least about 10⁶ events per configuration, or else stating these limits explicitly in the abstract and conclusions.
3. *One-sided scan.* Only a lower αs is tested. With Monash ranked best, the study cannot say whether the data prefer αs ≥ 0.1365. Adding a point above Monash, or a small scan, would make the αs statement meaningful.
4. *Data covariance.* Statistical and systematic errors are added in quadrature with no bin-to-bin correlations. The systematics are surely strongly correlated, so the χ²/ndof values (including Monash's 2.96 for A and 4.61 for x_p) are not interpretable as fit quality. This should be stated next to Table 1, not only in the methods.
5. *x_p.* Monash's χ²/ndof of 4.61 on x_p is the largest Monash discrepancy. It deserves a sentence on which x_p region drives it.
6. *Figure 1.* No MC uncertainty band is shown, although the MC error dominates. The linear y-scale hides the tail, where the ratios differ by 20–40%. Please add MC bands and use a log scale or a ratio panel with errors.
7. *Reference.* Please check that the citation matches the Rivet analysis's own reference metadata. I believe ALEPH_1996_I428072 (formerly ALEPH_1996_S3486095) refers to Phys. Rept. 294 (1998) 1, not Z. Phys. C 73 (1996) 11.
8. *Reproducibility.* The record is exemplary in most respects. However, the framework commit is recorded as "unknown" (provenance.json, README), so the advertised `shannon verify` cannot fetch the exact framework version. The DOI is also still pending. Please pin both before publication.

**Recommendation: minor revision.** The numbers are correct and reproducible from the record. The changes needed are mainly in wording (issues 1, 2 and 4), in the figure, and in the citation. Adding higher statistics and an αs point above Monash would make the paper substantially more useful, but I do not require them if the conclusions are toned down.

**What I did**
- Read the manuscript and the full Zenodo record: README files, spec, expanded config, claims.yaml, inputs, generation metadata, history, provenance, report and the statistics code.
- Checked all MANIFEST.sha256 entries (all OK) and all 19 study.lock.json file hashes (all match). Recomputed the canonical spec hash, which matches the 6c734f… value in the lock file and history. Checked that the hashes of summary.json and report.md match the logged run.
- Checked that the settings files contain only the stated parameter changes, that the seeds are 22/1022/2022, and that each job has 20,000 events.
- Recomputed with my own script every χ²/ndof, the totals, the variation-vs-Monash p-values and the BH q-values. All of Table 1 and the q-values in the text are reproduced.
- Checked the observable labels, normalisations and mean values, and the median ratio of MC to data uncertainty.
- Inspected Figure 1.
- Did not rerun event generation (I had no access to the container images). I used only the submission-017 folder.