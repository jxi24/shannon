**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 at √s = 91.2 GeV against eight ALEPH distributions (six event shapes, x_p and N_ch) from Rivet analysis ALEPH_1996_I428072. They run three configurations at 20k events each: Monash, TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5. Monash has the lowest total χ² (400.3/191). Lowering αs makes every event shape much worse. Lowering a_Lund mainly moves x_p and N_ch, and among the event shapes it changes only aplanarity beyond MC noise. The authors call this a sensitivity study, not a tune.

**Are the conclusions supported?**
Yes, the numbers are right. From the deposited predictions and data I recomputed every χ²/ndof in Table 1, the three totals, and all Benjamini-Hochberg q-values (the families are per variant, over the 8 observables). All match the manuscript and summary.json. The default values quoted (αs = 0.1365, a_Lund = 0.68) are the Monash defaults. The qualitative conclusions follow from the results. Their scientific reach, however, is limited.

**Specific issues**

1. **Too few MC events.** In the event shapes, the median MC uncertainty per bin is 1.1 to 2.8 times the data uncertainty (sphericity about 2.8×, aplanarity 2.2×, thrust 2.0×, C 2.0×). The Monash χ²/ndof values near 1 (for example sphericity 1.11, which the abstract highlights) therefore mostly reflect MC noise. The test of whether the Lund variation changes the event shapes has little power for the same reason. For e+e- → Z this is cheap to fix: 10^6 or more events per configuration would make the per-observable statements meaningful. The conclusions section admits the limitation but does not fix it.

2. **Novelty and circularity.** Monash 2013 was tuned to LEP Z-pole data, including these event shapes. So it is expected that Monash beats an untuned single-parameter change, and the αs result tells us little that is new. Two points also cannot locate a preferred αs. A scan (e.g. 0.120–0.145), or a discussion of the αs running order and the CMW scheme (which explain why 0.1365 differs from the world-average-like 0.125), would make this a real result.

3. **Lund "control".** Changing a_Lund without retuning b_Lund mainly changes the mean multiplicity, so calling it a control is questionable. The aplanarity effect (q = 0.019) is marginal, and its χ² to data actually goes down slightly (Δχ² = −0.4). It should be reported as borderline, not as an event shape that the variation "moves".

4. **Selective emphasis.** The abstract quotes sphericity at 1.11 but leaves out that Monash itself fits x_p poorly (χ²/ndof = 5.11, p ≈ 3e-27) and aplanarity at 2.91. The x_p disagreement dominates the total χ² and needs discussion.

5. **Statistics details.** Rivet's covarianceMatrix() supplies a diagonal MC covariance. For normalised distributions this ignores the correlations introduced by normalisation. The data covariance is also diagonal, with statistical and systematic errors added in quadrature, which overstates independence for correlated systematics. Please state the likely size of these effects. Summing χ² over observables built from the same events is acknowledged, and the authors use the total only to rank configurations, which is acceptable.

6. **Definitions and references.** State that "Y3" is −ln y3 and name the jet algorithm. Check the reference: Rivet's ALEPH_1996_I428072 (INSPIRE 428072) corresponds, as far as I can tell, to ALEPH, Phys. Rept. 294 (1998) 1, not Z. Phys. C 73 (1996) 11.

7. **Reproducibility.** The record is well organised, and all 55 MANIFEST checksums pass. However, the framework commit is recorded as "unknown", the source pins are empty, and the container images are not bundled, only pulled by digest. A rebuild from the conda locks would not reproduce those digests. Please record the framework commit, archive the images or explain how long they will be retained, and fill in the DOI.

**Recommendation: major revision.** The analysis is correct and transparent, but it needs more MC statistics, a more careful account of the Lund result, and a clearer case for what it adds beyond the Monash tune before it is publishable.

---
**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, inputs, history, provenance, claims, report, plotting and statistics code, Dockerfile).
- Checked all files against MANIFEST.sha256 (all OK).
- Wrote an independent script that recomputes the χ², the compatibility p-values and the BH q-values from the deposited predictions and data, and compared them with Table 1 and the text.
- Computed the ratio of MC to data uncertainty per observable, and inspected Figure 1 and the observable labels and binning.
- I did not rerun event generation (Docker images were not used). I used no materials outside the submission-038 folder.