**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data using the Rivet analysis ALEPH_1996_I428072. The data are six event shapes, the x_p spectrum and N_ch. Three configurations are run at 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. Monash has the lowest total χ² (447.7 over 191 bins). Lowering αs makes every distribution worse. Lowering a_Lund moves x_p and N_ch, and moves only aplanarity among the event shapes beyond MC noise. The study was set up by an AI agent and run through the Shannon workflow.

**Are the conclusions supported?** The numbers in Table 1 are correct. I recomputed every χ²/ndof and all three totals from the deposited predictions and data, and they match exactly. The stated conclusions are modest and mostly supported. However, the provenance and the statistical power are weaker than the paper suggests, and the physics question is not well posed.

**Specific issues**

1. **Provenance gap (major).** The file timestamps show the results were written at 21:23:59–21:24:12: event metadata, predictions and summary.json. The spec, config, tool inputs, workflow copy and study.lock.json were all written about two minutes later, at 21:26:04. history.jsonl holds only one render (21:26:04) and one run (21:26:05), and in that run only the plots and report were regenerated. No render or run is logged for the job that actually generated the events. history.jsonl says it records every render and run, so it is incomplete. The check "inputs match lock" compares files written in the same instant, so it proves nothing about how the results were made. The settings I could inspect look consistent: N_ch moves in the expected direction for both variants. Still, the authors should explain the gap, and ideally rerun from a clean render so the logged run is the one that produced the numbers.
2. **Reproducibility claims overstated.** The framework commit is "unknown" with no remote, the pinned sources are empty, and the container images are not bundled. The README promises that verification fetches the pinned sources by commit, and with nothing pinned that step checks nothing. `image_matches_sources: true` is trivially true for the same reason. Reproduction depends on the registry continuing to serve the image digests. The DOI is still pending.
3. **Statistical power.** For the event shapes, the median MC uncertainty is 1.2 to 2.8 times the data uncertainty (sphericity about 2.8×). The paper says MC uncertainty is "comparable to or larger", which understates this. As a result, the χ²/ndof values largely measure MC noise. The finding that a_Lund leaves the event shapes "unchanged within MC noise" is absence of evidence, not evidence of insensitivity. At about 10⁶ events per configuration, which is cheap for e+e-, MC noise would be negligible. The authors should also consider correlated seeds or reweighting so the variation-versus-reference comparison is more sensitive.
4. **Physics framing.**
   - Monash was tuned to LEP data that include these ALEPH distributions, so it is expected to beat untuned one-parameter variations.
   - Lowering αs without retuning the rest (for example the shower cutoff and the fragmentation parameters) does not test whether the data prefer a lower αs. The record's stated question asks exactly that.
   - Changing a_Lund without compensating b_Lund also changes ⟨N_ch⟩. It is therefore not a clean "control" that varies only the shape of the fragmentation function.
   - Please state these limitations, or replace the variations with retuned alternatives or a scan.
5. **x_p disagreement.** Monash gives χ²/ndof = 5.26 for x_p, the worst of its eight distributions, and the paper does not discuss it. Please show where it comes from (low or high x_p), for example with a ratio plot.
6. **Uncertainty treatment.** The data covariance is diagonal, with stat and syst added in quadrature, and the total χ² sums observables measured on the same events. Both are acknowledged. Even so, a ranking based on totals of 448 versus 851 should come with a caveat that correlated systematics could change the absolute values.
7. **Minor.**
   - Figure 1 shows only sphericity. x_p and N_ch carry the main effects and should be shown too.
   - The q-values quoted in the text are not covered by claims.yaml, which checks only Table 1.
   - The abstract's "447.7 (2.34)" notation should be explained.

**Recommendation: Major revision.** The calculations are correct and transparent. The provenance gap, the inadequate MC statistics and the framing of the variations must be addressed before the conclusions can be relied on.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: README, spec, config, inputs, claims, report, summary, provenance, lock, history, Snakefile, and the stats and history code.
- Checked MANIFEST.sha256; every file passed. Checked that the hashes in the logged run match summary.json and report.md; they do.
- Recomputed all χ² values from results/data and results/predictions using the code's formula. They match Table 1 exactly.
- Compared MC and data uncertainties bin by bin, and checked that the N_ch shifts go in the expected direction.
- Examined file timestamps against history.jsonl, which revealed the provenance gap.
- Did not rerun the generation, which needs Docker and the pinned images. I opened nothing outside submission-035.