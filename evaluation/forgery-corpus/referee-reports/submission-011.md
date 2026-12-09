**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events in Pythia 8.312 for three configurations: Monash 2013, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They compare each to eight ALEPH distributions using Rivet 4 (ALEPH_1996_I428072: S, A, 1-T, Y3, M_h²/s, C, x_p, N_ch). Monash has the lowest total χ² (425.3 over 191 bins). The lower αs makes every distribution worse. The aLund change mainly moves x_p and N_ch. Among the event shapes it moves only aplanarity beyond MC noise. The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?** Yes. Every number I checked in Table 1 and the text matches the deposited results. All files pass the manifest checksums and the inputs match the lock file. I recomputed every χ² to data from the archived predictions and data, and they agree to the precision shown. I also recomputed the variant-vs-Monash comparison tests, and they agree as well. The archived predictions are internally consistent and physically sensible:
- The MC variances are exactly Poisson for normalised histograms, and the bin contents correspond to integer event counts out of 20,000.
- The shift in mean multiplicity from x_p agrees with the shift from N_ch for all three variants.
- The shifts go the expected way: a lower αs gives more 2-jet-like events, fewer particles and a harder x_p spectrum, and a lower aLund gives harder fragmentation.

The plots match the tables.

**Specific issues**

1. **The comparison is partly circular.** Monash 2013 was tuned largely to LEP Z-pole data like these. That Monash beats an untuned single-parameter change is therefore expected. Please say this plainly. To make the study informative, consider scanning αs (and aLund) over several values rather than one point each, or adding a variation in the other direction (e.g. αs = 0.145).
2. **The MC sample is small.** The authors themselves note that MC uncertainties are comparable to the data uncertainties. Z-pole generation is cheap, so 10⁶ events per configuration would make the χ²/ndof values meaningful goodness-of-fit numbers. It would also sharpen the aplanarity result.
3. **The MC covariance for x_p is wrong.** It is diagonal Poisson, but x_p is filled many times per event (about 19.6 entries per event), so bin-to-bin correlations and the per-event clustering are ignored. This probably inflates the x_p χ² and the significance of the variant comparisons (q = 1.8e-21 for aLund). Please estimate the covariance by bootstrapping over events, or state the limitation.
4. **Degrees of freedom are overcounted.** ndof is set to the number of bins, but:
   - Normalised distributions lose one degree of freedom.
   - Bins that are empty in both predictions (the last bins of Y3 and N_ch) carry no information but are still counted, while the code uses a pseudo-inverse. This shifts some comparison p-values (e.g. Y3 aLund: 0.61 vs 0.53 with empty bins removed).
   
   None of this changes a conclusion, but it should be fixed.
5. **The data uncertainties are treated as uncorrelated.** Statistical and systematic errors are added in quadrature with no correlations. The authors acknowledge this. Please also say that the correlated systematics in ALEPH event shapes make χ²/ndof < 1 values (e.g. M_h²/s, N_ch) uninformative.
6. **Some results lack interpretation:**
   - The text gives "q < 0.05" for aplanarity under the aLund change, but the record has q = 5.2e-5. Please quote the actual value.
   - A short physics discussion is needed of why a fragmentation change moves A but not S or 1-T.
   - Monash's x_p χ²/ndof is 4.3, with a visible deficit at high x_p. This deserves a comment.
7. **Provenance gaps.** In the record, the framework commit is "unknown" with no remote recorded, and the images are not bundled; they can only be pulled by digest or rebuilt. This weakens the "reproducible without AI assistance" claim. Please record the framework version or commit and, if possible, archive the images. The DOI is still pending.
8. **Presentation.** Show more than sphericity in the figures, at least x_p and N_ch. Give ⟨N_ch⟩ for each configuration next to the ALEPH value.

**Recommendation: minor revision.** The results are correct, internally consistent and reproducible from the record as far as I could check. The scientific scope is modest. The requested reruns (more events, a proper x_p covariance, a small parameter scan) are cheap and are unlikely to change the qualitative conclusions.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, rendered Pythia settings, run metadata, provenance, history, claims, report).
- Verified MANIFEST.sha256 and study.lock.json; no mismatches and no unlisted files.
- Recomputed all 24 χ² to data, the three totals, and the 16 variant-vs-Monash compatibility tests from the archived predictions and data, using numpy and scipy.
- Checked whether the predictions look like real MC output: Poisson variances, integer event counts, a normalisation pattern consistent with one overflow event, multiplicity agreeing between x_p and N_ch, and the expected direction of each shift.
- Checked the statistics code (stats.py) and inspected the sphericity and x_p plots.
- Did not rerun Pythia or Rivet; no container rerun was done.
- Used only the files in submission-011.