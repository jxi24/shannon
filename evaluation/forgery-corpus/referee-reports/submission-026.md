**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors run Pythia 8.312 at the Z pole with 20k events in each of three configurations: Monash, Monash with TimeShower:alphaSvalue = 0.130, and Monash with StringZ:aLund = 0.5. They compare each with eight ALEPH distributions using Rivet 4 (ALEPH_1996_I428072): six event shapes, x_p and N_ch. They report χ²/ndof with the MC covariance included, and they use Benjamini-Hochberg-corrected tests of whether each variation moves a distribution beyond MC noise. Monash has the lowest total χ². The lower αs makes every distribution worse. Lowering a_Lund moves x_p, N_ch, sphericity and aplanarity.

**Are the conclusions supported?** Yes, the numerical claims match the deposited record. I recomputed every χ²/ndof, every total and every comparison p-value from the deposited predictions and data, and all of them agree. All checksums are valid. The physics content is thin, though, and some of the framing needs work.

**Specific issues**

1. *Statistics too low for the stated aim.* For the Monash prediction, the median ratio of MC to data uncertainty is about 2.6 for sphericity, 2.2 for aplanarity, 2.0 for C, 1.9 for thrust and 1.5 for x_p. This makes the event-shape χ²/ndof values smaller than they should be. It also makes the "unchanged within MC noise" verdicts for thrust, Y3, M_h² and C weak; thrust has a raw p = 0.038 and q = 0.06. The authors admit this in the Conclusions. However, 10^6 events per configuration takes minutes of CPU at the Z pole, so no reason is given for staying at 20k. Please rerun with high statistics.
2. *Circularity.* Monash was tuned to LEP data that include these ALEPH distributions. That Monash ranks first is therefore expected and is not a finding. The manuscript should say so.
3. *Only one direction is varied, with no compensation.* There is only one αs point, and it is below the default; a value above 0.1365 is needed to show the minimum. Changing aLund without retuning bLund, or keeping ⟨N_ch⟩ fixed, mostly tests a broken normalisation of the fragmentation function. A small scan, or a compensated variation, would make the "lever" discussion meaningful.
4. *Framing of the Lund result.* The aLund = 0.5 variant beats Monash in 4 of 8 distributions, including aplanarity (1.84 against 4.13) and sphericity. Its total χ² is worse almost entirely because of x_p. The abstract and conclusions should state this, since it bears directly on the question posed: does fragmentation move event shapes?
5. *Statistical treatment.* The data covariance is diagonal, with statistical and systematic errors added in quadrature. Correlated systematics, which dominate the event shapes, are ignored, so the χ² values cannot be read as goodness of fit. In addition, ndof = nbins ignores the normalisation constraint of 1/N dN/dX. Please discuss both points.
6. *Figure 1.* The figure is referenced but not embedded in the manuscript. The deposited plot has no MC uncertainty band, so the fluctuations in the tails (for example Monash at 0.73 in the last sphericity bin) look like physics effects.
7. *Provenance.* The framework commit is recorded as "unknown" with no remote, and the container images are not archived; they are only "pulled by digest" from an unnamed registry. That weakens the claim that every result is reproducible from the record. Please archive the images or give the registry, and record the framework version.
8. *Minor.* Cite the Monash 2013 tune paper and the Pythia 8.3 manual. Describe the AI agent's role (it wrote the spec) consistently in the abstract.

**Recommendation: major revision.** The numbers are correct and well documented. The study needs higher statistics, a two-sided or compensated set of variations, and a more honest framing of the Lund result and of the circularity before it adds anything beyond a validation exercise.

---

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, claims.yaml, report, summary, provenance, history, lock file and generator inputs.
- Checked every file against MANIFEST.sha256; all passed.
- Checked that the Pythia settings files implement the stated variations and seeds.
- Read the statistics code (χ², compatibility test, BH correction).
- Recomputed every χ²/ndof value in Table 1, the totals and the comparison p-values from the deposited predictions and data with my own numpy/scipy script; all match.
- Computed the ratio of MC to data uncertainty for each distribution.
- Inspected the Figure 1 plot.
- Did not rerun the event generation (Docker images not available here). Used only the submission-026 folder.