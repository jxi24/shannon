**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch from Rivet ALEPH_1996_I428072), using 20,000 events per configuration: Monash, the Monash tune with the final-state shower αs lowered to 0.125, and the Monash tune with Lund a lowered to 0.5. They report χ²/ndof against data and a χ² test between each variant and Monash. Their findings are that Monash ranks best (415.2/191), that lowering αs worsens every observable, and that lowering a_Lund mainly moves x_p and N_ch but also shifts one event shape (M_h²/s). The authors present the paper as a sensitivity study, not a tune.

**Are the conclusions supported?** Mostly, yes.
- I recomputed every χ²/ndof in Table 1 and every comparison p-value from the archived predictions and data, and all of them match.
- The archive checksums verify.
- The αs result is very robust: q values go down to 1e-24 and below.
- The Lund "control" conclusion is weaker than the text suggests (see point 1).

**Specific issues**

1. **Too few events for the null results.** In the archived predictions, the median ratio of MC to data uncertainty per bin is about 2.8 for sphericity, 2.3 for aplanarity, 1.9 for thrust and the C parameter, and 1.1–1.3 for Y3 and M_h². MC noise therefore dominates the event-shape χ².
   - Monash's good χ²/ndof values (about 1 to 1.5) are partly a product of these large MC errors. The ratio panel of Figure 1 shows Monash about 10% low in the sphericity tail.
   - The claim that a_Lund "leaves S, A, 1-T, Y3, C unchanged within MC noise" comes from a test with little power. A non-rejection is not evidence of no effect. The authors should either generate around 10⁶ events, which is cheap for e+e-, or state the size of effect that each test can exclude.
   - The Conclusions admit the statistics are limited. The abstract and Section 3 do not.
2. **Mixed result for the Lund variant is not mentioned.** a_Lund = 0.5 has a lower χ² than Monash in 4 of the 8 distributions (aplanarity, thrust, M_h²/s and C). It ranks worse overall only because of x_p and N_ch. The text should say this.
3. **Monash also fits poorly in places.** Monash gives χ²/ndof = 4.61 for x_p and 3.23 for aplanarity. "Lowest total χ²" should not be read as a good description, and these mismatches deserve some discussion.
4. **Covariance treatment.**
   - The data errors are symmetrised by taking the larger of the up and down errors and adding sources in quadrature. Ignoring systematic correlations makes the χ² values approximate. This is stated in the paper, but should be quantified or bounded.
   - The MC covariance is diagonal, even though the histograms are normalised.
   - ndof equals the number of bins, so the normalisation constraint is ignored.
5. **Scope of the αs scan.** Two points (0.1365 and 0.125) cannot show which value the data prefer, and 0.125 was not retuned together with other parameters. The study question in the spec ("do event shapes prefer…") should be phrased modestly, or the scan should include more values, including some above 0.1365.
6. **Figure 1** shows no MC uncertainty bands. Given point 1, they are essential.
7. **Reproducibility.** The record is unusually complete: the spec, rendered inputs, workflow code, lock file, run history and digest-pinned images. Some gaps remain:
   - The framework commit is recorded as "unknown".
   - The images are not bundled, and no registry is given for the digests.
   - The pinned "sources" are empty, so "image_matches_sources: true" passes trivially.
   - claims.yaml does not cover the q values or the per-ndof totals quoted in the text, and the README counts "1 numerical claim".
   - The DOI is still pending.
   I could not test the claim that the results are "reproducible without AI assistance" by rerunning the workflow.

**Recommendation: major revision.** The numbers are correct and well documented. The main physics claim about the Lund control and the goodness-of-fit language rest on samples too small for that purpose. Higher statistics, MC error bands, and a more careful statement of the null results would make the paper publishable.

---
**What I did**
- Read the manuscript and the whole Zenodo record: README, spec, config, rendered Pythia inputs, history, provenance, statistics code, Rivet plugin and Dockerfiles.
- Checked all 55 entries of MANIFEST.sha256 with `sha256sum -c`; all passed.
- Recomputed all 24 χ²/ndof values, the totals and the variant-vs-Monash p-values myself from the archived predictions and data, using numpy/scipy; all matched Table 1 and the text.
- Measured the ratio of MC to data uncertainty per bin and checked that the MC covariances are diagonal and the histograms normalised.
- Looked at Figure 1 (the sphericity plot).
- Did not rerun the event generation (no Docker or pinned images available), and opened nothing outside the submission-096 folder.