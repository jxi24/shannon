**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072) in three configurations: Monash, Monash with TimeShower:alphaSvalue = 0.130, and Monash with StringZ:aLund = 0.5. It uses 20,000 events per configuration and 8 distributions (191 bins). The paper reports χ²/ndof per distribution and tests whether each variation moves a distribution beyond MC noise (Benjamini-Hochberg q-values). Monash has the lowest total χ², lowering αs makes every distribution worse, and the aLund change mainly moves x_p and N_ch.

**Are the conclusions supported?** I recomputed every number in Table 1 and the totals (409.4 / 1757.9 / 793.4) from the deposited predictions and data, and all of them match. Every q-value quoted in the text also matches summary.json. The qualitative conclusions follow from the numbers, but they are weak, for two reasons:
- The MC sample is too small, so MC uncertainty dominates the χ² values.
- The paper leaves out results that would change how a reader sees the "control" variation.

**Specific issues**

1. **MC statistics (major, easy to fix).** For the event shapes, the MC error per bin is 1.1 to 2.6 times the data error (median; sphericity 2.6, aplanarity 2.2, C parameter 2.1). The χ²/ndof values therefore mostly measure MC noise. For example, the sphericity ratio panel shows Monash 10 to 25% low for S > 0.3, yet χ²/ndof is only 1.46. Z-pole Pythia runs are cheap, so 10^6 or more events per configuration should be used. The authors themselves admit the χ² values "are not precise goodness-of-fit statements".
2. **"Unchanged within MC noise" is a non-detection.** That thrust, Y3, M_h² and C do not respond to aLund is an absence of a significant effect at low statistical power, not evidence that there is no effect. Thrust is borderline (q = 0.06). The abstract's "2 of the 6 event shapes" should be rephrased, or redone at higher statistics.
3. **Omitted result.** aLund = 0.5 gives a *lower* χ² than Monash for 4 of 8 distributions: sphericity, aplanarity (1.84 vs 4.13), thrust and C parameter. The total ranking is driven entirely by x_p. In addition, Monash's poor aplanarity (χ²/ndof 4.13) and x_p (4.30) are never discussed. Calling the aLund variation a "control" for event shapes needs to be reconsidered in light of this.
4. **Scope and novelty.** Two single-point variations around a tune that was itself fitted to LEP data cannot answer the stated question of what αs the data "prefer". Lowering αs alone, without retuning, is expected to degrade agreement. To be a genuine contribution, the paper needs a scan in αs (and preferably aLund/bLund) with an interpolated minimum and an uncertainty.
5. **Uncertainty treatment.** Both covariances are diagonal. The data covariance ignores correlated ALEPH systematics. The MC covariance ignores the correlations induced by normalisation, and for x_p it treats tracks as independent entries: the MC error there is about 0.23 of the per-event Poisson value, which ignores within-event correlations. The paper should state these limitations, and should say that BH is applied per variant across the 8 distributions.
6. **Figure 1.** There is no caption, and the plot shows no MC uncertainty band, even though MC uncertainty is the dominant one. Please add bands, and add plots for x_p, aplanarity and N_ch, where the paper's main conclusions lie.
7. **Reproducibility claims.** The record is internally consistent: the MANIFEST checksums all verify, the inputs match the lock file, and the settings match the spec. But the framework commit is recorded as "unknown" with no remote. The images are referenced only by digest, with no registry and no saved image ("images_saved: false"), and rebuilding from the Dockerfiles gives a different digest. claims.yaml does not cover the q-values or the abstract's 2.14. "Reproducible without any AI assistance" should be qualified until the record pins the framework and makes the images retrievable.
8. **Minor.** The author and affiliation are placeholders. The paper should state the different per-variant seeds (24/1024/2024), the lack of ISR (PDF:lepton = off) and the 91.2 GeV fixed-energy setup. "q < 4e-12" could be tightened to q < 4e-13.

**Recommendation: major revision.** The numbers are correct and well documented, but the statistics are too low and the scope too narrow for the physics conclusions. With high statistics, an αs scan, a discussion of the aLund event-shape results and fixed provenance, the paper could become a useful short note.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, Pythia/Rivet plugins, statistics code, driver, Dockerfiles, conda locks, history, provenance, lock file and claims.
- Ran `sha256sum -c` on MANIFEST.sha256; all files passed.
- Recomputed every χ², χ²/ndof and total independently from predictions/ and data/ with my own script, and checked the q-values against summary.json.
- Compared MC errors with data errors and with the Poisson errors expected for 20k events.
- Checked the Pythia defaults (αs = 0.1365, aLund = 0.68) and the package versions in the conda locks (pythia8 8.312, rivet 4.1.4, yoda 2.1.4).
- Inspected Figure 1.
- Did not rerun the generation: the images can be fetched only by a bare digest with no registry, so a rerun was not practical.