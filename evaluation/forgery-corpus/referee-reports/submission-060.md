**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at √s = 91.2 GeV with ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch, 191 bins in total. They run three configurations of 20k events each: Monash, TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. They report that Monash has the lowest total χ², that lowering αs makes every event shape worse, and that lowering a_Lund shifts x_p and N_ch but only one of the six event shapes beyond MC noise. The study was set up by an AI agent and run through a containerised workflow (Shannon).

**Are the conclusions supported?** Mostly, and they are stated modestly. Every Table 1 entry and every q-value statement I checked matches the deposited `summary.json`. The input cards apply exactly the stated parameter changes. However, the event-shape conclusions are limited by MC statistics, and the abstract's framing overstates how informative the χ² ranking is.

**Specific issues**

1. **MC statistics dominate the event shapes.** From the deposited predictions, the median ratio of MC to data uncertainty per bin is 2.8 (S), 2.2 (A), 1.9 (1-T), 1.2 (Y3), 1.2 (M_h²/s), 2.0 (C) and 1.5 (x_p). MC errors exceed data errors in 57–96% of bins. So the event-shape χ² values mostly measure generator noise. The statement that a_Lund "leaves five event shapes unchanged within MC noise" is a low-power null result, not evidence of insensitivity. e+e- → hadrons is cheap to generate, and ≥10⁶ events per configuration should be used. Conclusion 2 should be rewritten once this is done.

2. **The total χ² is driven by x_p.** x_p contributes 242 of 448 (Monash) and 656 of 851 (a_Lund = 0.5) to the totals. Leaving out x_p, a_Lund = 0.5 fits better than Monash in 5 of the 8 observables, including five of the six event shapes. The abstract should say this rather than only that "Monash gives the lowest total χ²".

3. **The Monash x_p fit is poor (χ²/ndof = 5.26).** The MC integral of x_p is about 3.5% below the data integral (5.12×10³ vs 5.30×10³). Please check the normalisation convention and the Rivet finalisation for this histogram before reading the result as model tension.

4. **The αs test is one-sided.** Only a lower value (0.130) is tested. That shows 0.130 is disfavoured, not that ALEPH "prefers" 0.1365. A bracketing value (e.g. 0.140) or a small scan is needed to answer the question stated in the spec.

5. **The a_Lund variation is not a clean control.** Changing aLund without retuning bLund also changes ⟨N_ch⟩, and multiplicity feeds into some shapes. Please acknowledge this.

6. **Statistical treatment.** Data uncertainties are diagonal: stat ⊕ sys added in quadrature, with asymmetric errors symmetrised to the larger side. Correlated systematics are ignored, and the MC covariance is diagonal. This is acknowledged, but p_data values should not be quoted or used beyond ranking. Please also state that ndof = nbins even though the normalised distributions carry a constraint.

7. **Provenance gaps in the record.** The framework commit is "unknown" with no remote, `sources` is empty, and the images are not in the bundle. They are referenced by digest with no registry host, though Dockerfiles and lock files are included. The claim that everything is "reproducible without any AI assistance" therefore depends on unarchived images. The DOI is still "[pending]". `claims.yaml` covers Table 1 and Figure 1 but not the q-values or the "1 of 6" statement in the text.

8. **Figure 1** shows no MC uncertainty bands, although these are the dominant uncertainties. Please add them, especially in the ratio panel.

**Recommendation: minor revision.** The analysis is transparent and its numbers check out. Issues 1–4 matter, but they are inexpensive to address. The abstract and conclusions should be reworded in line with them.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, input cards, run metadata, history, provenance, lock file and claims file.
- Ran `sha256sum -c MANIFEST.sha256`: all 55 files pass.
- Checked every Table 1 value and quoted q-value against `results/summary.json`.
- Read the χ², compatibility and Benjamini–Hochberg code (`stats.py`, `analysis.py`) and the Rivet plugin, covering how covariances are built.
- Recomputed MC-to-data uncertainty ratios and histogram integrals from the deposited predictions and data with a short Python script.
- Inspected Figure 1.
- Did not rerun the workflow, and did not run `shannon verify`: Docker and the images were not used.