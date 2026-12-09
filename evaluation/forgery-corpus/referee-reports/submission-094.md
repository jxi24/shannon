**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at its default (Monash 2013) settings with two single-parameter variations to eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072). The variations are a lower FSR αs (0.125 instead of 0.1365) and a lower Lund a (0.5 instead of 0.68). Each configuration has 20,000 events. The χ² includes the MC covariance, and BH-corrected prediction-vs-prediction tests decide which distributions each variation moves. Monash ranks first by total χ². Lowering αs worsens every distribution. Lowering a_Lund moves x_p, N_ch and, among the event shapes, only aplanarity.

**Are the conclusions supported?** The numbers are, exactly. Every value in Table 1 and every q-value quoted in the text matches the deposited `summary.json`, and I recomputed all χ²/ndof values independently from the deposited predictions and data. The physics conclusions are weaker than the abstract suggests. They are a ranking of three points at low statistics, which the Conclusions section admits but the abstract does not.

**Specific issues**

1. *MC statistics dominate.* For S, A, 1-T and C, the median MC uncertainty per bin is 1.9 to 2.8 times the data uncertainty. For Y3 and M_h²/s it is about 1.1 to 1.2 times. So the χ² mostly measures generator noise, not how well the model describes the data. The "unchanged within MC noise" statements for the Lund variation (S, 1-T, Y3, M_h²/s, C) are statements about 20k events, not about the physics. Absence of a significant change is not evidence of no effect. The authors should use at least 10⁶ events per configuration (cheap for e+e-→Z) or remove the null-result claims.
2. *The ranking hides mixed per-observable results.* a_Lund = 0.5 gives a lower χ² than Monash for S, A, 1-T and C (4 of 8). Monash wins overall only because of x_p and N_ch. The abstract highlights sphericity (1.21) but leaves out that Monash fits aplanarity (4.22, p ≈ 3e-8) and x_p (4.44) poorly. Please report this balance.
3. *The αs test is one-sided and confounded.* Only a lower value is tried, so the study cannot say the data "prefer" 0.1365. Changing αs alone, without retuning the shower cutoff or fragmentation, also shifts N_ch and x_p strongly. A scan, or at least a value above 0.1365, would make the statement meaningful. The result also adds little to the original Monash tuning, which used these same data. That should be acknowledged.
4. *Statistical treatment.* The data covariance is diagonal (stat ⊕ syst, no correlations), and the MC covariance from YODA is diagonal even for normalised distributions. Both choices affect χ² values and p-values, so χ²/ndof should not be read as goodness of fit. p_data values such as 1e-101 should not be quoted or used. The BH family (8 tests per variant) should be stated.
5. *Reproducibility claim.* The record is internally consistent: checksums pass, the summary recomputes, and the claims check passes. But the framework commit is "unknown", no source commits are pinned, the container images are not included and are referenced without a registry, and the public `shannon-hep` 1.0.0 lacks the pythia/rivet plugins, so the record's own `verify` fails its re-derivation step. "Reproducible … without any AI assistance" is therefore not shown. It should be softened, or the images and framework revision should be deposited.
6. Minor: Figure 1 draws no MC error bands, although MC errors dominate. The cross-section uncertainty is recorded as 0.

**Recommendation: major revision.** The bookkeeping is correct and transparent. The statistical power is too low for the null-effect claims, and the αs conclusion needs a two-sided variation or a scan.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, rendered Pythia inputs, provenance, history, lock, workflow, `stats.py`, Rivet plugin, Dockerfiles).
- Checked all files against `MANIFEST.sha256` (all pass).
- Recomputed every χ²/ndof and the Monash-vs-Lund compatibility χ² from the deposited predictions and data with numpy/scipy (all agree), and compared MC and data uncertainties bin by bin.
- Checked every number in the text and abstract against `summary.json` by hand, including the ones `claims.yaml` does not cover.
- Installed the public `shannon-hep` 1.0.0 in a scratch virtualenv and ran `python -m shannon verify` on the record. Integrity, provenance, recompute and claims passed; re-derivation failed because the pythia plugin is not available.
- Looked at Figure 1.
- Did not rerun event generation: the images are referenced by digest with no registry, and rebuilding them from the conda locks was beyond the scope of this review.