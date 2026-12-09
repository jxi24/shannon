**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch). They use three configurations: Monash, TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. Each has 20,000 events. They report χ²/ndof per observable, a total χ² used only for ranking, and BH-corrected prediction-vs-prediction tests. Monash ranks first. Lowering αs worsens every distribution. The aLund variation changes x_p and N_ch, and also changes 2 of the 6 event shapes.

**Are the conclusions supported?** The numbers are correct, and the narrowly stated conclusions follow from them. All MANIFEST checksums match. I recomputed every χ²/ndof in Table 1, the three totals (422.3, 1624.0, 853.4) and all 16 q-values from the deposited predictions and data, and every one matches. The physics trends are sensible. Lower αs gives narrower shapes and lower multiplicity. Lower a_Lund gives harder fragmentation and fewer charged particles. The generated σ ≈ 41.4 nb is right for hadronic Z decays. However, several statements claim more than 20k events can support.

**Specific issues**

1. *MC statistics.* For the event shapes, the median MC error per bin is 1.1–2.7 times the data error (sphericity 2.7×, aplanarity 2.3×). The χ² values are therefore dominated by MC noise. The authors acknowledge this, but e+e- → hadrons is cheap to generate. Please rerun with at least 10⁶ events per configuration.
2. *"Unchanged within MC noise".* The statement that a_Lund = 0.5 "leaves S, Y3, M_h²/s, C unchanged" rests on q = 0.18–0.46 at very low statistics. That is absence of evidence, not evidence of no change. The positive findings for A and 1-T (q = 0.034, 0.028) are also marginal. The abstract's "2 of 6" count may not survive more statistics. Please rephrase, or settle the point with a higher-statistics rerun.
3. *x_p dominates the total and is not discussed.* Monash gives χ²/ndof = 5.5 on x_p, about 254 of its 422 total. It falls systematically below the data at low x_p (pulls down to −7.6). Its integral is about 19.5 against 20.1 in the data, yet N_ch fits well (0.71). This internal tension needs an explanation: check the normalisation, the treatment of the decay products, and the x_p range. As it stands, the total-χ² ranking mostly reflects x_p.
4. *One-at-a-time variations.* Moving αs alone, without retuning the hadronisation parameters, and in one direction only, cannot address the question in the spec ("do event shapes prefer 0.1365 or 0.130?"). Please add a symmetric variation or a small scan, and state the limitation in the Conclusions. In the same way, a_Lund without b_Lund is not a clean "control", because it shifts ⟨n_ch⟩.
5. *Statistical details.* The distributions are normalised, so ndof = nbins overcounts by one per observable. The data covariance is diagonal, with systematics added in quadrature, while the ALEPH systematics are strongly correlated. Please discuss how this affects the χ² values. Please also explain why d04 and the other ALEPH observables were left out.
6. *Reproducibility claims.* The framework commit is recorded as "unknown", with no remote. The container images are not in the bundle and are "pulled by digest", so the authors must confirm they are publicly retrievable. No logs or event files are deposited. "Reproducible without any AI assistance" is stated, not demonstrated. Please make the images public, or deposit them, and record the framework version.
7. *Minor.* "q < 4e-07" could be "q < 5e-08". Figure 1 would benefit from MC error bands in the ratio panel.

**Recommendation: major revision.** The analysis is transparent and its numbers check out. But the main qualitative claims about the Lund control rest on too few MC events, and the largest χ² contribution (x_p) is not discussed.

**What I did**
- Read the manuscript and every text and JSON file in the Zenodo record: spec, config, inputs, lock, history, provenance, summary, report, workflow and stats code, and the Pythia driver.
- Checked all files against MANIFEST.sha256; all match.
- Used my own script to recompute every χ²/ndof, the totals and the BH q-values from the deposited predictions and data; all reproduce exactly.
- Computed per-bin pulls, the ratio of MC to data errors, and the distribution means and integrals to check that the physics is plausible.
- Looked at Figure 1.
- Did not run the official `shannon verify` (my attempt to run it was blocked in this environment), and did not regenerate any events, so I have not reproduced the generation step itself.