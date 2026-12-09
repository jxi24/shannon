**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 with the Monash tune, plus two one-parameter variations (TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5), to ALEPH Z-pole data. The data are six event shapes, x_p and N_ch, taken through Rivet ALEPH_1996_I428072, with 20k events per configuration. They report χ²/ndof per observable and a total χ² that is used only as a ranking. Between-prediction χ² tests with Benjamini–Hochberg correction decide whether a variation moves an observable beyond MC noise. The study was set up with an AI agent through the "Shannon" workflow, and a reproduction record is deposited.

**Are the conclusions supported?**
Only in part. Every number in Table 1 matches the deposited results. I recomputed all 24 χ² values, the totals (458.0 / 3551.3 / 885.6) and the comparison p-values from the archived predictions and data, and they agree. The qualitative findings are robust and as expected: Monash ranks first overall, and αs = 0.125 is strongly disfavoured. However, the MC statistics are too low for several of the statements as written.

**Specific issues**
1. **MC noise dominates the χ².** For the event shapes, the MC uncertainty is larger than the data uncertainty in 57–96% of bins. The median ratio is 2.9 for sphericity and 1.1–2.3 for the others. If only data errors are used, Monash sphericity gives χ²/ndof ≈ 9.7, not 1.15. Thrust gives 14.5 and x_p 13.7. The abstract's "sphericity at χ²/ndof = 1.15" therefore reads as a good fit, but it largely reflects MC fluctuations. The conclusions state this caveat; the abstract must state it too. Better still, increase the statistics to at least 10⁶ events. That is cheap for e+e⁻ and would make the table meaningful as goodness of fit.
2. **"Unchanged within MC noise" lacks power.** For the a_Lund variation, sphericity and Y3 are reported as unchanged (q = 0.13). With MC errors this large, a non-significant result is weak evidence of no effect. Please quantify the sensitivity, or rephrase.
3. **Monash is not best everywhere.** a_Lund = 0.5 beats Monash on aplanarity (1.57 vs 3.52), thrust (1.06 vs 2.75) and the C parameter (0.81 vs 1.99). The paper does not discuss this. It matters for the claim that the Lund parameter is a "control", and it suggests that hadronisation affects event shapes at this level. Please discuss it, and consider a compensating bLund change so the variation keeps multiplicity fixed.
4. **Statistical treatment.**
   - ndof = nbins ignores the normalisation constraint on normalised distributions.
   - Bins are treated as uncorrelated, including systematics, so the χ² values are only indicative.
   - The x_p χ² (4.95 even for Monash) depends heavily on the region where the fit is poor. A plot or a bin range would help.
   - Only one αs value is tested. A small scan, even 3–4 points, would turn this into an actual sensitivity statement.
5. **Reproducibility claim is overstated.** The abstract says results are "reproducible … without any AI assistance".
   - The record leaves the framework unpinned: the commit is "unknown" and no remote is recorded in PINS.json, provenance.json and study.lock.json.
   - The images are not bundled. They are referenced by digest, with no registry named.
   - The Dockerfiles and conda locks do allow a rebuild, but the rebuilt digest would need checking.
   - The DOI is still "[pending]".

   Please pin the framework version, name the image registry or bundle the images, and soften the claim until an independent rerun has been done. I did not rerun the generation.
6. **Minor points.**
   - Only Figure 1 (sphericity) is shown. Plots exist for all eight observables; include at least x_p and N_ch.
   - Name which Rivet/YODA reference version was used.
   - The run history shows a single successful run. Please confirm that no other configurations were tried and then dropped.

**Recommendation: major revision.** The numbers are correct and traceable. The required changes are higher MC statistics, a reworded abstract, a discussion of where a_Lund beats Monash, and a clearer reproducibility statement.

---
**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, the rendered Pythia inputs, the event metadata, history, lock file, provenance, PINS, claims.yaml, report and summary.
- Verified every file in MANIFEST.sha256 (all OK) and re-hashed the study files against study.lock.json (all match).
- Read the χ² / BH code (stats.py) and the Rivet plugin's covariance handling. I checked by hand that the MC errors in a sample bin are consistent with Poisson counts for 20k events.
- Independently recomputed every χ²/ndof, the totals and the comparison p-values from the archived predictions and data. I also computed χ² with data errors only, and the ratio of MC to data uncertainty in each bin.
- Did not rerun event generation (no Docker), and used only the submission-106 folder.