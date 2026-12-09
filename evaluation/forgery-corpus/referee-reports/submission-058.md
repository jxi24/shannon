**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at √s = 91.2 GeV with ALEPH Z-pole data (Rivet ALEPH_1996_I428072, 8 distributions, 191 bins). They run three configurations at 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. The χ² uses diagonal data errors plus the MC covariance. A second χ² between predictions, with Benjamini-Hochberg correction, tests whether each variation moves a distribution beyond MC noise. Monash ranks best. Lowering αs worsens every distribution. The aLund change moves x_p and N_ch but only one event shape (aplanarity).

**Are the conclusions supported?** Mostly yes. I recomputed every χ²/ndof, the totals and the comparison p-values from the deposited predictions and data, and they match `results/summary.json`. The qualitative conclusions follow from them. However, the manuscript does not match its own record in two places, and some of the interpretation needs care.

**Specific issues**

1. *Numbers that disagree with the record.* The Monash total χ² is 431.7 in summary.json, report.md and claims.yaml, and my recomputation gives 431.69. The abstract and Table 1 give 431.0. The Monash χ²/ndof for M_h²/s is 0.28 in the record (and in claims.yaml) but 0.25 in Table 1. claims.yaml has the right values, so the manuscript seems to have been edited after the claims were checked. Both values must be corrected, and the claims check should be rerun against the final text.

2. *Circularity of "Monash is best".* The Monash tune was fitted to LEP event shapes and spectra, ALEPH among them. That it beats untuned single-parameter shifts away from it is expected. It is not an independent test of αs. Changing αs without retuning the hadronization parameters (or aLund without retuning bLund, which changes ⟨z⟩ and the multiplicity) is a sensitivity probe, not a preference statement. The study question in spec.yaml ("do ALEPH event shapes prefer…") and the abstract should be worded accordingly. Even a short αs scan would make the αs conclusion far more informative.

3. *Borderline significance.* "1 of 6 event shapes" rests on aplanarity at q = 0.038. Sphericity and C-parameter both have q = 0.053. With 20k events this split is not robust. Please report q values for all three and say that the event-shape insensitivity to aLund is only established at this statistical power, or raise the statistics.

4. *Goodness of fit of Monash itself.* x_p has χ²/ndof = 4.91 and aplanarity 3.32, even with the inflated MC errors. This residual tension should be discussed, for example the treatment of high-x_p bins and the missing systematic correlations.

5. *Statistics details.* ndof = nbins is used even where both predictions have empty, zero-variance bins (the N_ch tail; pinv silently drops them). This slightly overstates ndof in the compatibility test. The data covariance is diagonal with systematics added in quadrature. The conclusions should say that, because correlated systematics are ignored, χ² values are optimistic or pessimistic in an unknown direction.

6. *Reproducibility claims.* The record is well organised: all MANIFEST checksums verify, the images are pinned by digest, and per-job seeds and inputs are present. But the framework commit is "unknown" with no remote recorded, and the images are not archived (pulled by digest only). "Reproducible without any AI assistance" therefore depends on an unpinned framework and on registry availability. Please pin the framework version/commit, and consider depositing the images or the Dockerfile build pins.

7. *Minor.* State the Rivet version (4.1.4) in the text. Note that the αs variant changes only the FSR αs. Give Figure 1 a caption with the MC uncertainty bands explained.

**Recommendation: minor revision.** The analysis is correct as computed. The required changes are fixing the two misquoted numbers, rewording the αs "preference" in light of Monash being tuned to these data, and treating the borderline aLund results more carefully.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record (README, spec.yaml, config, inputs/settings.cmnd, run metadata, history.jsonl, provenance, PINS, claims.yaml, report.md, summary.json, stats.py).
- Verified all 55 entries in MANIFEST.sha256 (all OK).
- Wrote an independent script that recomputed every χ²/ndof, the totals and the inter-variant compatibility p-values from the deposited data and predictions. All matched summary.json; Table 1 differs at two entries.
- Checked the per-variant generator settings, seeds and empty-bin behaviour in N_ch.
- Did not rerun event generation (no Docker or images used); used only the submission-058 folder.