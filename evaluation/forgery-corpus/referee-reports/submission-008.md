**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 at three settings with ALEPH Z-pole data (Rivet ALEPH_1996_I428072). The settings are the Monash 2013 default, a lower final-state shower coupling (TimeShower:alphaSvalue 0.1365 → 0.125) and a lower Lund a (StringZ:aLund 0.68 → 0.5). Each uses 20,000 events. They use eight distributions: six event shapes, x_p and N_ch. The χ² includes the data uncertainties (diagonal) and the MC covariance. A χ² between two predictions, with Benjamini-Hochberg correction, tests whether a variation changes a distribution beyond MC noise. Monash ranks best (Σχ² = 415.2 over 191 bins). Lowering αs makes every distribution worse. Lowering a mainly moves x_p and N_ch, and among the event shapes it moves only M_h²/s. The authors call the work a sensitivity study, not a tune.

**Are the conclusions supported?**
Yes, within the limited scope the authors claim. Every number in Table 1, the totals, the per-bin ratios and the q-values quoted in the text match the deposited results. I recomputed all χ² values and BH q-values from the archived data and prediction files and they agree. The trends make physical sense. A lower αs gives narrower events (smaller <S>, <1-T>, <C>), a lower multiplicity and a softer x_p spectrum. A lower a hardens fragmentation and lowers N_ch. The conclusions are suitably cautious: the total χ² is a ranking, and χ²/ndof is not a precise goodness-of-fit measure.

**Specific issues**
1. **MC statistics dominate.** In the event shapes, the median MC uncertainty is 1.2 to 2.8 times the data uncertainty, so most of each χ² comes from MC noise. This weakens two things:
   - Most importantly, the statement that a "leaves S, A, 1-T, Y3, C unchanged within MC noise". With 20k events this test has little power, so a null result says little. The authors should either generate substantially more events (≥10⁶ is cheap for e+e-) or quote the size of shift the test could have detected. As written, "unchanged" overstates a non-detection.
2. **Diagonal data covariance.** The analysis adds statistical and systematic uncertainties in quadrature and treats bins as uncorrelated. ALEPH systematics are strongly correlated between bins, so χ²/ndof values near 1 (and the 0.72 for N_ch) are not meaningful as fit quality. Please add a sentence on this, or a check with a fully correlated systematic component.
3. **One-sided variations.** Only downward shifts are studied. The claim that event shapes "prefer" the Monash αs over 0.125 is fair, but it says nothing about whether a higher value would do better still. A symmetric variation (for example 0.145), or a short scan, would make the sensitivity statement much more informative.
4. **x_p is poorly described even by Monash** (χ²/ndof = 4.6; the MC is about 7% below the data in the lowest bins). This deserves a comment, since x_p dominates the total χ² and therefore the ranking.
5. **Multiplicity binning.** N_ch has no bin edges in the archive. Please state the binning convention (even multiplicities only?).
6. **Reproducibility metadata.** The framework commit is recorded as "unknown" and the containers are not included (they are pulled by digest). Please record the framework version and confirm that the images will remain available.
7. **Presentation.** Figure 1 should have uncertainty bands on the MC curves. With 20k events the MC noise visibly dominates the tails of the ratio panel.

**Recommendation: minor revision.** The results are correct and reproducible from the deposited material, and the conclusions are mostly appropriately hedged. Raising the MC statistics (point 1) and acknowledging the correlation limitation (point 2) are needed before publication. Point 3 is strongly recommended.

**What I did**
- Read the manuscript and the whole Zenodo record (README, spec, config, lock file, history, provenance, generator inputs, claims.yaml, summary.json, report.md, statistics and Rivet plugin code), opening nothing outside the submission-008 folder.
- Checked all 55 checksums in MANIFEST.sha256: all pass. The inputs, seeds and settings match the spec and lock file.
- Recomputed independently, from the archived data and prediction files, all 24 χ² values, the three totals and the 16 BH-corrected q-values: all match the manuscript.
- Checked that the direction of each variation makes physical sense, using the distribution means (S, 1-T, C, Y3, M_h², x_p, N_ch), and compared the size of the MC and data uncertainties.
- Looked at Figure 1.
- Did not rerun event generation (no Docker or network images available).