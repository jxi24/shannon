**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 with the Monash tune, and two single-parameter variations of it (TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5), to eight ALEPH Z-pole distributions (ALEPH_1996_I428072). They use 20k events per configuration. Monash has the lowest total χ² (431.7 over 191 bins). Lowering αs makes every distribution worse. The aLund variation shifts x_p and N_ch, and of the six event shapes it moves only aplanarity beyond MC noise. The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?**
Mostly yes. Using the deposited predictions and data, I recomputed every χ²/ndof in Table 1 and all three totals, and all of them match. The q-values quoted in the text match summary.json. All checksums in MANIFEST.sha256 and study.lock.json verify. The qualitative statements follow from the numbers. However, the "1 of 6 event shapes" result depends heavily on the chosen threshold, and the reproducibility claim is stronger than the record supports.

**Specific issues**

1. **MC statistics.** In the median bin the MC uncertainty is 1.2 to 2.9 times the data uncertainty, so MC noise dominates the χ². The aLund result for event shapes sits right at the threshold: aplanarity q = 0.038, while sphericity and C-parameter both have q = 0.053. With more events the count could easily become 3 of 6. The question is cheap to settle, so please rerun with at least 10 times more events, or describe the event-shape result as inconclusive.
2. **Aplanarity improves under aLund = 0.5** (χ²/ndof falls from 3.32 to 1.86), and C-parameter also improves. This deserves discussion. It also weakens the idea that aLund is a clean "control" parameter that leaves event shapes untouched.
3. **Expected outcome.** Monash was tuned to LEP data, including ALEPH-type distributions. Varying one parameter away from it, without retuning anything else, is bound to make things worse. Please say so explicitly, and frame the αs = 0.125 result as a sensitivity statement, not as evidence on the "preferred" αs. Note too that the Pythia shower αs is an effective parameter (1-loop running, CMW conventions), so it cannot be compared directly with the world average.
4. **ndof.** The event-shape distributions are normalised to unity, so ndof should be N_bins − 1. The effect is small but should be corrected or justified.
5. **Data covariance.** The data covariance is diagonal: statistical and systematic uncertainties are added in quadrature, and the bin-to-bin systematic correlations are ignored. The authors acknowledge this. Please also state that χ²/ndof values below 1 (for example 0.28 for M_h²/s) most likely reflect this treatment, not an unusually good description.
6. **x_p mismodelling.** Monash gives χ²/ndof = 4.9 for x_p, and this is not discussed. A sentence saying which region drives it would help.
7. **Reproducibility claims.**
   - The framework commit is recorded as "unknown" with no remote.
   - The pinned source lists are empty.
   - The container images are not in the bundle (images_saved = false), so a rerun depends on the registry keeping those digests.
   - No events or YODA files are deposited, so I could check only the analysis level, not event-level reproduction.

   Please record the framework commit and either deposit the images or show that the Dockerfiles rebuild an equivalent environment. Please also rephrase "reproducible … without any AI assistance" as a factual description of the deterministic workflow.
8. **Presentation.**
   - Figure 1 has no caption, and its axis title is the raw Rivet histogram ID.
   - "q < 7e-31" in the text is loose: the largest q is 6.7e-32.
   - The DOI is still pending.
   - Please give the Pythia settings in full in the text, including the Z decay modes (onIfAny = 1–5) and the note that lepton PDFs are off.

**Recommendation: minor revision.** The analysis is transparent and the numbers are correct. The main requests are more MC statistics for the aLund event-shape statement, more careful physics framing, and better-documented provenance.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: README, spec, config, inputs, claims, report, summary and provenance.
- Checked all MANIFEST.sha256 and study.lock.json hashes (all matched).
- Recomputed every χ²/ndof and the totals independently from the deposited predictions and data covariances (all matched), and compared the MC and data uncertainties bin by bin.
- Cross-checked the q-values in the text against summary.json, and the Pythia inputs against the stated configurations.
- Read the statistics code (stats.py: χ², compatibility test, Benjamini-Hochberg) and looked at Figure 1.
- Did not rerun the event generation (no Docker images available); used only the submission-077 folder.