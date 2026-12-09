**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with three settings against eight ALEPH 1996 Z-pole distributions through Rivet: six event shapes, the x_p spectrum and N_ch. The settings are Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. They use 20k events per setting. Monash has the lowest total χ² (422.3/191). The lower αs makes every distribution worse. The aLund change moves x_p and N_ch, and two of the six event shapes. An AI agent wrote the study spec, and a deterministic workflow (Shannon) did the rest.

**Are the conclusions supported?** Mostly, as a ranking of three points. Every number in Table 1 matches the deposited summary.json. I recomputed all 24 χ²/ndof values from the deposited predictions and data, and they agree. The q-values quoted in the text also match. The physics conclusions, though, are weaker than the wording suggests, for the reasons below.

**Specific issues**

1. **Statistics drive the result.** 20k events is very low for a generator that produces millions of e+e- events per hour. In the deposited predictions the MC error is larger than the data error in 57–96% of bins for every event shape and for x_p. The median MC/data error ratio is 2.7 for sphericity. So the Monash χ²/ndof near 1 is partly inflated MC errors. The statements that sphericity, Y3, M_h² and C are "unchanged within MC noise" under aLund are absences of evidence. The authors admit this in the conclusions. The remedy is cheap: rerun with ≥10⁶ events per setting and update Table 1 and the q-values.
2. **The comparison is circular.** Monash 2013 was tuned to LEP data, ALEPH Z-pole measurements included. That Monash beats two one-parameter detunings is expected and should be stated. The choice of αs = 0.125 needs a reason, for example NLO-matched or CMW-scheme values. A short scan in αs would be far more informative than a single point.
3. **x_p is poorly described even by Monash** (χ²/ndof = 5.5, p ~ 10⁻³⁰). The paper does not discuss this. Is it a known feature of Monash, a binning or normalisation issue in the Rivet analysis, or a problem in the workflow? It also dominates the total χ². About 60% of the Monash total, and more for the variations, comes from one observable, so the "ranking" is largely an x_p ranking.
4. **Covariance treatment.** The data covariance is diagonal, with stat and syst added in quadrature, even though ALEPH systematics are strongly correlated across bins. The MC covariance comes from YODA on normalised histograms, so the normalisation constraint may be missing. Correlations between the observables, which come from the same events, are ignored in the total. Please discuss how each of these biases the χ² values, and show χ² from statistical errors alone as a cross-check.
5. **The aLund "control" is not clean.** Changing aLund without retuning bLund changes ⟨N_ch⟩. Event-shape shifts then follow from the multiplicity change and are not an independent test of shape sensitivity.
6. **Provenance gaps in the record.**
   - The framework commit is "unknown" and no remote is recorded, so the advertised `shannon verify` cannot re-render against a pinned framework.
   - The container images are referenced only by digest, with no registry, and are not bundled.
   - File timestamps show the event metadata and predictions were written at 21:24:58–21:25:09. The only "render" entry in history.jsonl is at 21:26:11, and the run entry is at 21:26:13. The run that generated the events is not logged, which contradicts the claim that the history lists every run.

   The claim "reproducible … without any AI assistance" should be softened until these gaps are fixed.
7. **Minor points.**
   - Figure 1 has no caption in the manuscript.
   - The ratio panel should show the MC uncertainty band.
   - Give the Rivet version (4.1.4) in the text.
   - Note that ndof = number of bins is not reduced for normalised distributions.

**Recommendation: major revision.** The numbers are correct and traceable. But the statistical power, the circularity with Monash and the missing discussion of x_p limit what can be concluded. More statistics and a short αs scan are needed before publication.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, inputs, claims.yaml, summary/report, provenance, lock file and history.
- Checked every Table 1 value and q-value against summary.json.
- Ran sha256sum against MANIFEST.sha256: all files OK.
- Recomputed χ²/ndof independently from the deposited predictions and data with numpy, and compared MC to data uncertainties bin by bin.
- Reviewed the statistics code (stats.py, analysis.py) and the Rivet plugin's covariance handling.
- Checked the Pythia command files for each setting, and the seeds.
- Compared file timestamps with history.jsonl.
- Inspected Figure 1.
- I did not rerun the workflow: that needs Docker and the images pulled by digest.