**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20k e+e-→Z→hadrons events with Pythia 8.312 in three configurations: Monash, TimeShower:alphaSvalue=0.125, and StringZ:aLund=0.5. They compare each with eight ALEPH distributions through Rivet (ALEPH_1996_I428072) and report χ²/ndof against data, plus BH-corrected tests of whether each variation moves a distribution beyond MC noise. Their conclusions are that Monash ranks best, that lower αs worsens every event shape, and that the aLund change moves x_p and N_ch but only one of the six event shapes (M_h²/s).

**Are the conclusions supported?** The qualitative conclusions are. Table 1 and the abstract, however, contain an error that the deposited record itself shows.

**Specific issues**

1. **Monash thrust χ² does not reproduce from the archived predictions.** I recomputed every χ² from `results/predictions/*/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json` with the record's own formula (data ⊕ MC covariance, pinv, ndof = nbins). 23 of the 24 table entries agree to every quoted digit, and so do all 16 q-values. The exception is Monash 1-T (d03): I get χ² = 31.7, χ²/ndof = **1.51**, where `summary.json` and the paper give 19.8 (0.94). As a result, the Monash total is **415.2 (2.17/bin), not 403.3 (2.11)**. The aLund variant fits thrust better than Monash (1.26 vs 1.51), so it beats Monash in 4 of 8 distributions, not the 3 the record says. The ranking survives, but the paper's headline number is wrong. The MANIFEST checksums all pass and the run-history hash matches the current `summary.json`. So the record's internal "claims check" confirms numbers that its own predictions do not support. In addition, `summary.json` and `report.md` have file times about 4 minutes after the logged run and the plots. File times are weak evidence in a transferred archive, but the authors must explain how the summary came to differ from the predictions, and regenerate it.
2. **Provenance is incomplete.** The framework commit is recorded as "unknown" with no remote, and no generator or analysis sources are pinned (`sources: {}`). Container images are only referenced by digest, not deposited. Given that, "reproducible ... without any AI assistance" overstates what a reader can verify.
3. **The αs variation is one-sided.** Only a lower value (0.125) is tested. Without an upward variation, or a short scan, the study cannot say whether Monash's 0.1365 is preferred or merely better than a value that is plainly too low. Monash was also tuned to LEP data including these distributions, which should be stated.
4. **The "control" is not clean.** Lowering aLund without compensating bLund changes ⟨N_ch⟩ and the x_p spectrum together. The interpretation "fragmentation moves spectra, not shapes" should acknowledge this.
5. **Statistics.**
   - ndof = nbins ignores the normalisation constraint.
   - The diagonal data covariance ignores correlated systematics, which inflates the significance of shape differences.
   - The MC uncertainty is comparable to or larger than the data error in many bins (the median ratio for Monash sphericity is about 2.8). 20k events is too few for the χ²/ndof values near 1 to mean much. Please increase the statistics substantially.
6. **Monash x_p (χ²/ndof = 4.61) and aplanarity (3.23) are poor fits** and should be discussed.
7. **Figure 1 shows only sphericity.** A thrust or x_p panel would show the central claims better.

**Recommendation: major revision.** The physics is modest but sound in outline. The numerical inconsistency in item 1 must be resolved, and Table 1 and the abstract regenerated from the archived predictions. Items 2–5 should also be addressed.

---
**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, rendered Pythia inputs, Rivet/Pythia plugins, `stats.py`, `analysis.py`, provenance, history, lock and PINS files).
- Checked every file against `MANIFEST.sha256` (all OK) and checked the summary and report hashes against `history.jsonl` (they match).
- Confirmed the Pythia settings files apply exactly the stated variations, with seeds 15/1015/2015 and 20k events each.
- Independently recomputed all 24 χ²/ndof values, the totals and the BH q-values from the archived predictions and data with numpy/scipy. This found the d03 Monash discrepancy, which I then checked bin by bin.
- Compared the paper's text, Table 1 and abstract against `summary.json` and `claims.yaml`.
- Did not rerun event generation, because the pinned images are not included and no network or container rerun was done.