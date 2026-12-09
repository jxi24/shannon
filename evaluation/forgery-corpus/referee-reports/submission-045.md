**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The author compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch. Three configurations are used: Monash, FSR αs = 0.125, and aLund = 0.5. Each has 20k events. The χ² includes data errors plus MC covariance, and a χ² test between predictions (BH-corrected) checks whether a variation moves a distribution beyond MC noise. Main findings: Monash has the lowest total χ² (400.3/191). Lowering αs worsens every observable. Lowering aLund moves x_p, N_ch and aplanarity, but not the other five shapes.

**Are the conclusions supported?** Mostly, as far as the narrow claims go. Every number in Table 1, the totals and the q-values match `summary.json`. I recomputed all 24 χ²/ndof values independently from the archived predictions and data and they agree. The paper is careful to call this a sensitivity study, not a tune. Still, the statistical power is too low for some of its statements, and the framing of the αs question overstates what the study can show.

**Specific issues**

1. **MC statistics dominate the uncertainty.** From the archived covariances, the median ratio σ_MC/σ_data in each bin is 2.8 (S), 2.2 (A), 2.0 (1-T, C), 1.5 (x_p), 1.3 (Y3) and 1.1 (M_h²). Only N_ch is below 1 (0.2). So the Monash χ²/ndof ≈ 1 for sphericity, which the abstract highlights, mostly reflects inflated MC errors, not agreement with ALEPH precision. The abstract should drop the sphericity claim or qualify it. The conclusion's phrase "comparable to or larger" understates the problem: the MC error is larger in nearly every event-shape bin. 20k events is very cheap for e+e-. I ask for ≥10⁶ events per configuration, which would make the paper much more informative.
2. **"Unchanged within MC noise" is a weak null.** Saying that aLund leaves S, 1-T, Y3, M_h² and C unchanged is a statement about test power at 20k events, not about physics. Please quantify the size of shift that could have been detected, or rerun with more statistics. This matters because the paper's own control question is whether aLund moves event shapes.
3. **What the αs comparison means.** Monash fitted αs = 0.1365 jointly with the fragmentation and cutoff parameters. If αs alone is moved to 0.125 without retuning anything else, a worse result is expected and says little about which αs the data prefer. The question in the archived spec ("do the data prefer 0.1365 or 0.125?") cannot be answered by this design. Either rephrase it as one-at-a-time sensitivity, or include a scan or a retuned αs = 0.125 point. Please also state the αs running order and the CMW treatment, since the effective value depends on them.
4. **Data uncertainties.** Stat and syst are added in quadrature with no correlations. ALEPH systematics are strongly correlated between bins. The χ²/ndof values of 0.46 (Y3) and 0.54 (M_h²) suggest that errors are overestimated. Please discuss this, and consider showing a stat-only χ² or a nuisance-parameter treatment.
5. **Unaddressed mismodelling.** Monash gives χ²/ndof = 5.1 for x_p, and this dominates the total. This deserves comment (which x_p region? a known Monash feature?).
6. **Clarity.** Specify the BH family. I confirmed from the q-values that the correction is applied per variant over 8 tests. Figure 1 should show MC uncertainty bands and data error bands in the ratio panel.
7. **Reproducibility claims.** The record is well organised, and all 55 checksums in MANIFEST.sha256 verify. However, the framework commit is recorded as "unknown" with no remote. The image references (`shannon-pythia@sha256:…`) name no registry, so it is unclear that they can be pulled, and an image rebuilt from the Dockerfiles will not have the same digest. The claim "reproducible … without any AI assistance" should be toned down until the framework is pinned and the images are deposited or pullable. The Zenodo DOI is still pending.

**Recommendation: Major revision.** The analysis is transparent and the numbers are internally consistent. Its main limitation is low MC statistics, together with how the αs result is interpreted. Both are easy to fix.

**What I did to assess the paper**
- Read the manuscript and all of the Zenodo record: spec, config, inputs, lock and provenance files, history, the statistics and workflow code, and the Dockerfiles.
- Verified every file against MANIFEST.sha256 (all OK).
- Checked every value in Table 1, the totals and the q-values against `summary.json` and `claims.yaml`.
- Recomputed all χ²/ndof values from the archived predictions and data with numpy/scipy, and calculated the ratio of MC to data uncertainty for each observable.
- Confirmed that the BH family has 8 tests per variant by reconstructing the q-values.
- Looked at Figure 1.
- Did not rerun the generation: no Docker daemon was available, and the images are not in the bundle.
- Used only the submission-045 folder.