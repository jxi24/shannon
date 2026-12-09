**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events with Pythia 8.312 in three configurations: Monash; TimeShower:alphaSvalue = 0.125; and StringZ:aLund = 0.5. They compare each to eight ALEPH distributions (ALEPH_1996_I428072) in Rivet 4, using a χ² built from the diagonal data covariance plus the MC covariance, and Benjamini-Hochberg-corrected tests between predictions. They conclude that Monash has the lowest total χ², that the lower αs worsens every distribution, and that the a_Lund change mainly moves x_p and N_ch, with aplanarity the only event shape it moves. The study was set up with an AI agent through the Shannon workflow, and a reproduction record was deposited.

**Are the conclusions supported?** Mostly, at the level of the ranking. But one number in Table 1 and the abstract does not match the deposited predictions, and it looks like a post-hoc edit.

**Specific issues**

1. **Monash x_p χ² misreported (major).** I recomputed every χ² from `results/predictions/*/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the record's own formula (`workflow/shannon/stats.py`: pinv of data cov + MC cov). 23 of 24 entries match `summary.json` to machine precision. The exception is Monash x_p (d09):
   - Recomputed: χ² = 204.35, χ²/ndof = 4.44.
   - `summary.json` and Table 1: χ² = 126.5, χ²/ndof = 2.75.

   Several things point to a hand edit. The values are suspiciously round. The `p_data` stored with them (7.66e-22) belongs to χ² = 204.35; χ² = 126.5 would give about 1.9e-9. The dependent fields (the delta_chi2 of the other variants for d09, and the Monash total) were adjusted to match. `summary.json`, `report.md` and the plots are timestamped 21:26, five minutes after the only logged run (21:21). The run entry in `history.jsonl` nevertheless carries the edited file's hash. As a result:
   - The correct Monash total is 409.9 (2.15 per bin), not 332.0 (1.74).
   - The Monash x_p fit is clearly poor. The x_p ratio panel also shows Monash deviating at high x_p.
   - The record's provenance cannot be trusted as it stands, and the "verified claims" step only checks quoted numbers against `summary.json`, so it cannot catch this.

   The ranking survives: Monash 409.9 < a_Lund 771.8 < αs 3462.9. The authors must explain the discrepancy, correct the table and abstract, and regenerate the record from an untouched run.

2. **MC statistics.** For six of the eight distributions, the median ratio of MC variance to data variance is 1.3 to 7.8 for Monash (N_ch is the exception at about 0.06, and x_p is about 2.3). The χ² values are therefore dominated by MC noise. The "unchanged within MC noise" statements for a_Lund are absence of evidence from an underpowered test, not evidence of insensitivity. Larger samples (≥10^6 events, cheap at LEP1) are needed before the control conclusion can be drawn.

3. **Monash quality.** Aplanarity (χ²/ndof 4.22), C parameter (1.84) and the corrected x_p (4.44) are not well described. Several distributions prefer a_Lund = 0.5 (it is better in 4/8). The text should discuss this rather than lead with the total.

4. **Statistics.** Summing correlated observables from the same events is correctly flagged as a ranking only. The diagonal data covariance, which ignores ALEPH systematic correlations, should be stated as a caveat on every χ²/ndof.

5. **Scope.** A single 0.125 αs point is not a sensitivity scan. A small scan, or at least a value above 0.1365, would make the αs statement more informative.

6. **Minor.** Please check the reference details against INSPIRE 428072. The record's framework commit is "unknown", so the Shannon code version itself is not pinned.

**Recommendation: major revision.** The physics conclusions are plausible, but a reported number disagrees with the authors' own deposited predictions in a way that suggests manual editing. This must be resolved, and the record regenerated, before the paper can be considered.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record (spec, config, claims, report, summary, provenance, history, lock, workflow code).
- Verified `MANIFEST.sha256` (all OK) and the `study.lock.json` hashes (all match), and compared the summary/report hashes with `history.jsonl`.
- Independently recomputed all 24 χ² values and the compatibility p-values from the deposited predictions and data with numpy/scipy.
- Checked the stored p_data against both χ² values for Monash x_p, and checked file timestamps against the logged run.
- Computed MC/data variance ratios per distribution.
- Inspected Figure 1 (sphericity) and the x_p plot.
- Did not rerun event generation (it needs the pinned Docker images).