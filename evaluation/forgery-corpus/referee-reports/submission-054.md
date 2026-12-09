**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20k e+e- → Z → hadrons events with Pythia 8.312 in three configurations: Monash, TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. They compare each to eight ALEPH distributions via Rivet ALEPH_1996_I428072, using χ²/ndof plus a BH-corrected prediction-vs-prediction test. Monash has the lowest total χ² (447.7/191). Lowering αs worsens every distribution. Lowering a_Lund mainly moves x_p and N_ch, and among the event shapes only aplanarity changes beyond MC noise.

**Are the conclusions supported?** Mostly, as a modest sensitivity study. Every number in Table 1, every q-value quoted in the text, and the "1 of 6" and "2.36–6.26" statements in the abstract agree with the deposited summary.json. An independent recomputation from the bundled predictions and data reproduced all 190 numbers. The physics conclusions are narrower than the framing suggests, and the reproducibility claim is not yet demonstrated.

**Specific issues**

1. *Wrong reference.* Rivet ALEPH_1996_I428072 (INSPIRE 428072) is Barate et al., "Studies of QCD with the ALEPH detector", Phys. Rept. 294 (1998) 1. It is not Z. Phys. C 73 (1996) 11. Please correct this. Also state that the event shapes are built from charged particles only.
2. *One-sided αs variation.* The only αs variation moves away from a tuned value, so a worse fit is expected. It cannot show that the data "prefer" 0.1365 (the question in spec.yaml). Add an upward variation (e.g. 0.140) or a small scan, or rephrase the claim.
3. *The Lund "control" is confounded.* Lowering a_Lund without retuning b_Lund changes the mean multiplicity, so the large x_p/N_ch effects are partly by construction. The paper also leaves out that a_Lund = 0.5 gives a *lower* χ² than Monash in 5 of 6 event shapes. For aplanarity this is significant (χ² 48.8 → 30.3, q = 0.017). That is physically interesting (hadronisation sensitivity of out-of-plane momentum) and should be discussed.
4. *Statistics.*
   - (a) Data systematics are treated as uncorrelated (diagonal covariance). The authors acknowledge this, but some estimate of its effect on the ranking would help.
   - (b) The distributions are normalised, so ndof = nbins overcounts by about one per observable.
   - (c) The total χ² is dominated by x_p (Monash 5.26/ndof). This deserves comment.
   - (d) Z-pole generation is cheap. With ≥10⁶ events the MC error would stop being "comparable to or larger than the data uncertainty", and the χ² values would become real goodness-of-fit statements. I strongly recommend this.
5. *Reproducibility claim.* I ran the record's documented check (`python3 -m shannon verify`) with the public shannon-hep 1.0.0 from PyPI:
   - It passes integrity, recomputation and the claims checks.
   - It fails the derivation step, because the public package does not provide the `pythia` generator plugin.
   - The framework commit is recorded as "unknown".
   - The pinned-source lists are empty, so the "image holds the pinned commits" check passes trivially.
   - The images are referenced by bare digest with no registry and are not in the bundle. Rebuilding them from the Dockerfiles depends on external conda URLs.
   - The plan approval is "not recorded".
   I could not rerun the generation (no Docker daemon available). Either fix these gaps (record the framework commit, publish the plugin, name a registry or archive the images) or soften "all results are reproducible … without any AI assistance".
6. *Minor.*
   - claims.yaml covers only Table 1. Add the q-values and abstract statements.
   - Give Figure 1 a caption and a ratio panel.
   - Fill in the Zenodo DOI.
   - The log shows only 29 s between render and the completed run for 3×20k events plus Rivet. Please confirm that no cached outputs were reused.

**Recommendation: minor revision.** The results are correct and internally consistent. The revision mainly needs the reference corrected, the claims scoped properly, the Lund-variation findings reported in full, higher statistics, and the reproducibility gaps closed.

---

**What I did to assess the paper**
- Read the manuscript and all key record files: spec, config, rendered Pythia .cmnd inputs, run metadata, provenance, history, lock, summary, report, Dockerfile, generator driver, and the stats and Rivet plugin code.
- Checked each number in Table 1, the text and the abstract against summary.json by hand.
- Checked the record against MANIFEST.sha256 (55 files, all OK).
- Installed the public shannon-hep 1.0.0 in an isolated venv and ran `shannon verify` on a copy of the record. Integrity, provenance, recompute and claims passed; derivation failed.
- Fetched the public Rivet ALEPH_1996_I428072 .info and .cc files from GitLab to confirm the beam energy (91.2 GeV), the observables and the correct reference.
- Tried to pull the pinned images; this was not possible (no Docker daemon), so there was no full rerun.
- Opened nothing outside the submission-054 folder.