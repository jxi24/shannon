**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch) using Rivet 4.1.4, with 20,000 events per configuration. The configurations are default Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. Monash has the lowest total χ² (392.8 over 191 bins). Lowering αs makes every distribution worse. Lowering a_Lund mainly shifts x_p and N_ch, and also moves aplanarity and M_h²/s (q < 0.05). The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?** In the narrow sense, yes. Every number in Table 1, the totals and every q-value quoted in the text agree with the deposited results. I recomputed them independently from the deposited predictions and data, and the record's checksums and provenance are consistent. The qualitative findings are expected: Monash was tuned to these data, and lowering αs or a_Lund without retuning should make things worse. The question is how much the paper adds. Two conclusions are weaker than they are presented, as explained below.

**Specific issues**

1. **MC statistics limit the power of the study.** At 20k events, my check of the record shows the median MC uncertainty per bin is 1.1–2.9 times the data uncertainty for every event shape (2.9 times for sphericity). It is below the data uncertainty only for N_ch (0.23 times). Consequences:
   - Monash's "χ²/ndof = 1.05 for sphericity", highlighted in the abstract, mostly reflects MC noise rather than agreement with data.
   - The statement that the Lund variation "leaves sphericity, thrust, Y3 and C unchanged within MC noise" is a null result from a low-power test.

   Z-pole generation is cheap. The authors should rerun with at least 10^6 events per configuration and report how the conclusions change. The conclusions section admits the limitation, but the abstract does not.
2. **The figures show no MC uncertainty.** Figure 1 and the other plots show only central values for the predictions. Since the MC error dominates, error bands are needed to judge the ratio panels, for example the deviations above S > 0.25.
3. **Data uncertainties are treated as uncorrelated.** Statistical and systematic errors are added in quadrature with no correlations. Correlated systematics are significant for ALEPH event shapes, so the absolute χ² values (and the χ²/ndof of about 1) are not meaningful goodness-of-fit numbers. The paper should say this in the abstract, or test the effect of a simple correlated-systematic model. Treating the total χ² only as a ranking is appropriate and is stated.
4. **Multiple-testing definition.** The Benjamini-Hochberg correction is applied separately to each variant's 8 tests, not jointly over all 16. This should be stated. It does not change any conclusion.
5. **The physics scope is thin.** Single-parameter variations made without retuning compensating parameters (for example bLund, or pTmin for αs) give limited insight. Calling a_Lund a "control" is misleading, because the paper itself shows it affects event shapes. A short scan, or a discussion of the known αs–a_Lund correlations from the Monash tune, would add value.
6. **The reproducibility claim is overstated.** The abstract says all results are "reproducible ... without any AI assistance". Running the record's own `shannon verify` with the public shannon-hep 1.0.0:
   - integrity, provenance, recomputation of summary.json and the claims checks all pass;
   - the derivation check **fails**, because that release has no `pythia` plugin.

   In addition, the framework commit is recorded as "unknown". The container images are referenced without a registry and are not included in the deposit, so a rerun requires rebuilding them from the Dockerfiles and conda locks, and there is no guarantee that reproduces the digests. The authors should pin the framework version and commit, publish the images or include them in the deposit, and reword the claim.
7. **Minor points.**
   - The run history does not record who approved the AI-written spec.
   - The abstract's "(2.06) per bin" is ambiguous; write χ²/ndof.
   - Add the full ALEPH reference (authors and title).

**Recommendation: major revision.** The numbers are correct and traceable. However, the main qualitative statements (good agreement for sphericity, event shapes unaffected by a_Lund) are limited by MC statistics, and the reproducibility statement does not hold for the public toolchain as deposited.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: spec, config, inputs, Snakefile, the stats code, results, provenance and history.
- Checked MANIFEST.sha256 and the study.lock file hashes, and recomputed the canonical spec hash, which matches the lock and history.
- Independently recomputed every χ², every compatibility p-value and the BH q-values from the deposited predictions and data; all agree with summary.json and Table 1.
- Computed the ratio of MC to data uncertainty for each observable.
- Ran `shannon verify` from public shannon-hep 1.0.0 in an isolated venv. A full rerun was not possible: the Docker daemon was unavailable here, and the images are not in the deposit.
- Inspected the plots (Fig. 1 and x_p) and the Dockerfiles.