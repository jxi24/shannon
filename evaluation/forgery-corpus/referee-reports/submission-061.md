**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors run Pythia 8.312 with three settings at √s = 91.2 GeV, 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They compare each to eight ALEPH distributions in Rivet's ALEPH_1996_I428072: six event shapes, x_p and N_ch. The statistic is a χ² with diagonal data errors plus MC errors. Benjamini-Hochberg-corrected χ² tests between predictions decide whether a variation moves a distribution beyond MC noise. Their findings: Monash ranks best, the lower αs is worse on every distribution, and the a_Lund change mainly moves x_p and N_ch.

**Are the conclusions supported?** In outline, yes, but one headline number cannot be reproduced from the record they deposited. I recomputed every χ² from the archived predictions and data with the workflow's own formula. 23 of the 24 per-observable χ²/ndof values in Table 1 match to the quoted precision, and so do all 16 BH q-values. **Monash x_p does not match:** the archived predictions give χ²/ndof = 4.61 (χ² = 212.1), but summary.json and Table 1 give 4.06 (186.9). As a result the Monash total is 415.2 (2.17 per bin), not the 390.1 (2.04) in the abstract and table. The q-values for x_p are computed from the same Monash prediction file and do match, so the gap sits in the Monash goodness-of-fit entry alone.

The record's file timestamps raise a provenance concern. The predictions and the logged run date from 21:22. summary.json, report.md, all plots, claims.yaml and history.jsonl were rewritten at 21:26:25–26, after the export metadata (21:26:02). Yet the history "run" entry is stamped 21:22:21 and carries the SHA-256 of the 21:26 summary. All files match MANIFEST.sha256, but the manifest was also written at 21:26. The authors must explain this, and regenerate the summary, report and history from an unmodified run. With the corrected number, Monash still ranks first (415 vs 775 vs 3049), so the qualitative ranking survives. The quoted values and the claim of a clean, verifiable record do not.

**Specific issues**
1. As above: correct the Monash x_p χ² and the totals, and give a full, consistent rerun history.
2. **Reproducibility claim.** The abstract says results are "reproducible ... without any AI assistance". The record does not support a strong form of this:
   - The framework commit is "unknown" and no source commits are pinned (`sources: {}`).
   - The container images are not bundled; they are only referenced by digest.
   - The README says the verifier "fetches the pinned sources by commit", but there are none to fetch.
   - I could not confirm that the `shannon-hep` verifier is publicly released.
   Please archive the images (or make them pullable), pin the framework commit, and soften the claim.
3. **Statistical power.** In most event-shape bins the MC uncertainty is larger than the data uncertainty. My estimate of the median MC/data error ratio is 1.2–2.8. So "a_Lund leaves 5 of 6 shapes unchanged within MC noise" mostly reflects 20k events. Use at least 10× more events, or quote the smallest shift each test can detect.
4. **Data covariance.** Statistical and systematic errors are added in quadrature with no correlations. The systematics are strongly correlated across bins, so the χ² values are not goodness-of-fit measures. The authors say this, but the abstract still presents χ²/ndof as fit quality. Also, the total χ² sums observables measured on the same events.
5. **Physics scope.** A single αs point without retuning (e.g. of pTmin or the Lund parameters) is predictably worse and adds little. A short αs scan, with statistical uncertainties on the preferred value, would be much more informative. Also state how the αs running order and CMW choice affect the comparison.
6. **Setup.** ISR is switched off (`PDF:lepton = off`). State explicitly that the ALEPH data are corrected for ISR.
7. **Single seed per variant.** There is one seed per configuration. Show that the BH conclusions are stable under reseeding.
8. **Reference.** Rivet's ALEPH_1996_I428072 (formerly S3486095) points to Phys. Rept. 294 (1998) 1. Please check the citation "Z. Phys. C 73 (1996) 11".
9. **Claims file.** claims.yaml does not cover the q-values quoted in the text; please add them.

**Recommendation: major revision.** The study is modest but sound in design. However, a headline number disagrees with the deposited predictions, and the run history appears to have been rewritten after the logged run. Both must be resolved before the paper can be considered further.

---
**What I did to assess the paper**
- Read the manuscript, spec, config, Pythia inputs, the generator driver, the Rivet plugin, and the stats and compare code.
- Checked all files against MANIFEST.sha256 (all match) and the history hashes against the current summary and report.
- Recomputed every χ², total and BH q-value from the archived predictions and data.
- Compared MC and data uncertainties bin by bin, and checked the normalisations.
- Inspected file timestamps across the record.
- Did not rerun generation: the images are not bundled, and I could not confirm the verifier package is public. I used no material outside the submission-061 folder.