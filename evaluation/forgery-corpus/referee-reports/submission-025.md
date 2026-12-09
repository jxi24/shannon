**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch; 191 bins). They use three configurations at 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. Monash ranks best (Σχ² = 400.3). Lowering αs degrades every observable badly (χ²/ndof from 5 to 47). Lowering a_Lund mainly moves x_p and N_ch, and among the event shapes it changes only aplanarity beyond MC noise (BH q = 0.019). The authors present this as a sensitivity study, not a tune.

**Are the conclusions supported?** Yes. I recomputed every χ², every compatibility p-value, the Benjamini–Hochberg q-values and the totals from the deposited predictions and data, and all of them match Table 1, the abstract and the record's summary.json to rounding. The deposited files match MANIFEST.sha256 and study.lock.json. The summary and report hashes match the logged run in history.jsonl. The Pythia command files contain exactly the stated settings. The directions of the shifts make physical sense. Lower αs gives more two-jet-like events (more weight at low S and low 1-T), lower multiplicity and a harder x_p spectrum. Lower a_Lund hardens fragmentation, so there are fewer soft particles and lower N_ch. Figure 1 matches the deposited predictions. I found no sign of inconsistency or tampering.

**Specific issues**

1. **Monash's goodness of fit is presented selectively.** The abstract highlights sphericity (χ²/ndof = 1.11). Monash itself fits aplanarity poorly (χ² = 46.5/16, p ≈ 8e-5) and x_p poorly (5.11, 235/46). The abstract and conclusions should state this. For x_p, the authors should comment on whether the problem is the low-x_p normalisation (MC about 8% below data in the first bins) or a binning or definition issue.
2. **The "1 of 6 event shapes" result is fragile.** The a_Lund effect on aplanarity (p = 0.007, q = 0.019) comes from one seed per variant, and the variant's χ² against data changes by −0.4, so the data cannot tell the two apart. Please check this with more events or several seeds before stating it in the abstract.
3. **Statistics are limited.** For most event shapes the MC uncertainty is 1.5 to 2.8 times the data uncertainty. The authors acknowledge this, but 20k events is inexpensive for e+e-. Increasing it by a factor of 10 to 50 would make the χ²/ndof values meaningful as fit-quality statements and would sharpen issue 2.
4. **The data covariance is diagonal**, with systematics added in quadrature. Correlated systematics, which dominate the shape and multiplicity tails, are treated as uncorrelated. This should be discussed as a limitation, especially for N_ch, where data errors are about five times the MC errors.
5. **The design limits what the study can say.** It tests single parameters at one alternative value each, without retuning correlated parameters (for example, aLund/bLund or pTmin with αs). A coarse αs scan (for example 0.125, 0.130, 0.1365, 0.140) would turn "the lower value is disfavoured" into an actual sensitivity measurement at little cost.
6. **Provenance gaps.** The framework commit is recorded as "unknown", and the pinned source lists are empty, so `shannon verify` cannot tie the images to source commits. Only the image digests anchor the environment. Please record the framework commit and the Zenodo DOI, which is currently "[pending]".
7. **Minor points:**
   - State that the variants use different seeds (12, 1012, 2012) and are therefore statistically independent samples.
   - Define d05 (Y3) precisely, including whether it is −ln y3.
   - The "q < 3e-38" bound is correct but loose. Quote the largest value, 3.1e-39.

**Recommendation: minor revision.** The numbers are correct and reproducible from the record, and the qualitative conclusions hold. Before acceptance, the presentation should state Monash's poor fits openly, and the fragile aplanarity claim should be strengthened with more statistics or toned down.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: README, spec, config, inputs, lock, history, provenance, claims, report and summary.
- Checked every file against MANIFEST.sha256 and study.lock.json (all match), and checked the report and summary hashes against the run entry in history.jsonl.
- Reviewed the workflow statistics code (stats.py) and the Rivet plugin, checking how the data and MC covariances are built and looking for any rescaling.
- Wrote an independent script that recomputes the χ² against data, the variant-vs-Monash compatibility tests, the BH q-values and the totals from the deposited predictions and data. All of them reproduce the paper's values.
- Checked the physical direction of each variant's shifts and inspected Figure 1 against the predictions.
- Did not rerun the event generation, since the pinned container images were not available. I used only materials in the submission-025 folder plus numpy and scipy.