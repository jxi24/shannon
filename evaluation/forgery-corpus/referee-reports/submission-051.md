**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with three settings to eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch) using Rivet 4 and 20k events per setting. The settings are the Monash default, Monash with TimeShower:alphaSvalue lowered to 0.125, and Monash with StringZ:aLund lowered to 0.5. The paper reports χ²/ndof per distribution, a total χ² used only for ranking, and Benjamini-Hochberg-corrected tests of whether each variation moves a distribution beyond MC noise. It concludes that Monash ranks best, that the lower αs worsens every distribution, and that the a_Lund change moves x_p, N_ch and 4 of the 6 event shapes.

**Are the conclusions supported?** Mostly, as a ranking. I recomputed every χ² and q-value in Table 1 and Section 3 from the archived predictions and data, and they agree to the quoted precision. The archive checksums also verify. However, the paper reads more into the numbers than the statistics and the design allow.

**Specific issues**

1. *MC statistics dominate.* In 140 of the 191 bins, the MC variance is larger than the data variance: 22/23 bins for sphericity, 42/46 for x_p, but 0/26 for N_ch. The authors admit this in Section 4, but the abstract still quotes sphericity χ²/ndof = 1.15 as a fit-quality figure. That value mostly reflects MC uncertainty. The study needs much higher statistics (at least ~10⁶ events, which is cheap at LEP1), or the χ² values should be dropped as fit measures.
2. *"Unchanged within MC noise" is a power statement.* The a_Lund variation is not significant for S and Y3 (q ≈ 0.13), but at 20k events that shows a lack of sensitivity, not an absence of effect. The "4 of 6 event shapes" result could change with more events.
3. *Result not discussed.* The a_Lund = 0.5 variant beats Monash on aplanarity, thrust and C (χ²/ndof 1.57/1.06/0.81 vs 3.52/2.75/1.99). This bears directly on the stated question of whether fragmentation moves event shapes, and the paper should discuss it.
4. *Physics design.* Each parameter is varied alone, without retuning. A lower αs with fixed hadronization parameters is expected to fail, and so is a lower a_Lund with fixed b_Lund, which shifts ⟨z⟩ and the multiplicity. That makes the main finding close to self-evident. A short scan, or a correlated (a, b) variation, would make the study informative. The Monash tune paper (Skands, Carrazza, Rojo 2014) should be cited, and the αs reference value (0.1365, one-loop running) should be explained.
5. *ndof.* ndof is set to the number of bins, but the distributions are normalised, which removes one degree of freedom. This is minor, but it should be stated.
6. *Figure 1* shows no MC uncertainty bands, although these dominate the χ².
7. *Reproducibility claim.* The abstract says the results are "reproducible without any AI assistance." Several things undercut this:
   - The framework commit is recorded as "unknown", with no remote.
   - The images are pinned by digest but name no registry, and are not bundled ("images_saved": false). A rebuild from the Dockerfiles will not reproduce the digests.
   - The run history logs only 26 s between render and a successful run that generated 60k HepMC events and ran Rivet. That is tight, and the authors should confirm the logs are complete.

   The workflow does look deterministic and well documented, but the claim should be toned down or the gaps fixed. The role of the AI agent, which wrote the specification, should also be stated more concretely.
8. *Minor.* The phrase "465.1 (2.43) per bin" is awkward. The DOI is still pending.

**Recommendation: major revision.** The numbers are correct and the archive is unusually transparent. But the low statistics, the single-parameter design and the overstated abstract claims need to be fixed before the paper can be published.

---

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, rendered Pythia .cmnd inputs, lock file, provenance, history, claims.yaml, report and summary.
- Checked every file in MANIFEST.sha256 with `sha256sum -c`. All 55 entries passed.
- Wrote an independent script (numpy/scipy) that recomputes every χ²/ndof, the total χ², the prediction-vs-prediction compatibility p-values and the BH q-values from the archived predictions and data. All matched the manuscript.
- Counted the bins where the MC variance is larger than the data variance.
- Read the statistics code (stats.py), the Pythia driver and the plugin, to confirm the settings are applied and how the seeds are set.
- Looked at Figure 1.
- I did not rerun event generation, which would need Docker and the pinned images.
- I used only the submission-051 folder and a scratch directory for my own script.