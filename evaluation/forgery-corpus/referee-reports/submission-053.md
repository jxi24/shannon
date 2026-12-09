**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072, 8 distributions, 191 bins) in three configurations, each with 20k events: default Monash, FSR αs lowered to 0.125, and Lund a lowered to 0.5. Monash has the lowest total χ². Lowering αs makes every distribution worse. Lowering a mainly moves x_p and N_ch, and among the event shapes only M_h²/s changes beyond MC noise. The study was set up with an AI agent through the Shannon framework and comes with a Zenodo record.

**Are the conclusions supported?** Mostly, at the level of a sensitivity study. I recomputed every χ²/ndof and the prediction-vs-prediction p-values from the archived predictions and data, and they match `results/summary.json`. All 55 checksums in the manifest verify. However, the manuscript does not quote the archived results faithfully in two places, and one qualitative claim is stated more strongly than the statistics allow.

**Specific issues**

1. **Numbers that do not match the record.** For M_h²/s with Monash, Table 1 gives χ²/ndof = 1.08, but the record gives 1.23 (χ² = 25.83/21). The Monash total is given as 412.0 (2.16) in Table 1 and the abstract, but the record gives 415.2 (2.17). Both `claims.yaml` and the record's own report have 1.23 and 415.2. So the manuscript was edited after the claims were checked, and the claimed "every number produced by the workflow" does not hold. Please correct these values and rerun the claims check against the final text. The ranking and conclusions do not change.

2. **"Unchanged within MC noise" has little statistical power.** In the archived covariances the MC uncertainty is larger than the data uncertainty in most event-shape bins. The median ratio σ_MC/σ_data is 2.8 for S, 2.3 for A, 1.9 for 1-T and 2.0 for C, with MC larger in 22 of 23 sphericity bins. A non-significant q at 20k events is therefore weak evidence that the a variation leaves event shapes unaffected. The abstract's "1 of the 6 event shapes" should be phrased as a limit of the test, or the statistics increased (≥10⁶ events is cheap for e+e-). The Conclusions mention this point but the abstract and Section 3 do not.

3. **Limited physics content.** Monash was tuned to these LEP data, including αs = 0.1365. It is therefore expected that a one-parameter shift away from it, with nothing retuned to compensate, makes the fit worse. The study does not ask whether αs = 0.125 combined with retuned hadronisation (and, for example, a different shower cutoff) could describe the data. The authors should acknowledge this, or add a minimal scan or a compensating retune. A one-dimensional αs scan would turn the "preference" into an actual constraint.

4. **Figure 1** shows no MC uncertainty bands, which matters because MC uncertainty dominates. Please add them. The labels should also use physics names rather than internal variant names (alphas_low, alund_0p5).

5. **Statistics description.** The total χ² sums correlated observables measured on the same events. The authors acknowledge this, but then quote it with a per-bin value of 2.16, which looks like a goodness-of-fit number. I suggest dropping the per-bin total. Please also state how bins with zero MC variance are handled in the comparison test: the N_ch comparison matrix is singular unless empty bins are dropped.

6. **Provenance gaps.** The framework commit is recorded as "unknown" with no remote, the pinned `sources` are empty, and the images are not bundled (`images_saved: false`). Reproducibility therefore depends on registry images staying available and on an unpinned framework version. Please record the framework commit, and consider archiving the images or relying on the Dockerfiles. The statement "reproducible … without any AI assistance" is plausible, but it is only as strong as these pins.

**Recommendation: minor revision.** The analysis is correct as archived. The revision needs to fix the transcription discrepancies, temper the claims about the null result, and add MC bands and context on what is expected when a tuned parameter is moved.

**What I did to assess the paper**
- Read the manuscript and the record's README, spec, config, claims.yaml, report, summary, provenance, history and the inputs (.cmnd files).
- Ran `sha256sum -c MANIFEST.sha256`: all 55 files OK.
- Recomputed with my own script all 24 χ²/ndof values, the three totals and the Lund-vs-Monash comparison p-values from the archived predictions, data and covariances. All match summary.json, and the mismatches lie only in the manuscript.
- Compared MC and data uncertainties bin by bin.
- Inspected the Figure 1 plot.
- Did not rerun event generation (Docker, pinned images): the χ² values were recomputed, but the events themselves were not regenerated.