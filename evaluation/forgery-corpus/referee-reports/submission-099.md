**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with the Monash tune, and with two single-parameter variations (TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5), against eight ALEPH Z-pole distributions from Rivet analysis ALEPH_1996_I428072, using 20k events per configuration. The paper reports χ²/ndof against data and a two-sample χ² that asks whether each variation changes each distribution beyond MC noise, with Benjamini-Hochberg correction. It concludes that Monash has the lowest total χ², that the lower αs makes every event shape worse, and that the aLund change mostly moves x_p and N_ch.

**Are the conclusions supported?** The numbers are, but the physics conclusions are only partly supported. Every value in Table 1, the totals and the q-values quoted in the text match `results/summary.json`. The bundled verifier also recomputes the summary from the stored predictions and data, and it agrees. The limits are statistical power and how the result is framed, not the arithmetic.

**Specific issues**

1. **MC statistics limit the conclusions.** I compared the MC and data uncertainties bin by bin. For the six event shapes, the median ratio of MC to data uncertainty is 1.2 to 2.8 (2.8 for sphericity). So the finding that aLund "leaves S, 1-T, Y3, M_h², C unchanged within MC noise" (q ≈ 0.78) mostly reflects too few events, and does not show that the event shapes are insensitive. The same applies to the Monash goodness of fit. e+e- events are cheap to generate. The authors should rerun with at least 10^6 events per configuration before drawing a "spectra vs. shapes" conclusion.
2. **The abstract leaves out an important result.** The aLund = 0.5 variant has a lower χ² than Monash in 5 of 8 distributions, including aplanarity (2.15 vs 4.21). Its higher total comes almost entirely from x_p (640.8 of 835). The abstract highlights the Monash sphericity value (1.46), but Monash fits aplanarity (4.21) and x_p (4.28) poorly. The integral of the Monash x_p prediction is about 2.5% below data (19.57 vs 20.06). This misfit needs to be discussed.
3. **The variations are not clean probes.** The Monash αs value is an effective value tied to its running and tune. Lowering it without retuning anything else is expected to fail, so the result shows sensitivity, not a preference for one αs. Changing aLund without bLund shifts ⟨z⟩, and therefore the multiplicity, so it is not a pure "control". Please state this, or vary aLund and bLund together at fixed ⟨z⟩.
4. **Covariances are diagonal.** Both covariances are diagonal. For the data this is acknowledged. For the MC, the Rivet covariance matrices have zero off-diagonal elements, even though the histograms are normalised, which induces correlations between bins. Correlated systematics are also treated as uncorrelated. The paper should say plainly that the χ² values are not goodness-of-fit measures. It partly does, but the abstract does not.
5. **Figure choice.** Figure 1 shows sphericity, the distribution least affected by the aLund change. Please add x_p, aplanarity and N_ch, and show MC uncertainty bands in the ratio panel.
6. **The reproducibility claim is overstated.** "Reproducible ... without any AI assistance" is not fully supported as deposited:
   - The framework commit is recorded as "unknown" and there is no remote.
   - The pinned source lists are empty.
   - The images are not included and are "pulled by digest" with no registry named.
   - The pythia/rivet plugins are not in public shannon-hep 1.0.0, so the verifier's re-render check (`derivation`) fails out of the box.
   - Only Table 1 is registered in `claims.yaml`. The q-values and other numbers in the text are not; I checked those by hand.
   - The history records no plan approval.

   Please pin the framework commit, publish the images or a registry location, and register all quoted numbers in `claims.yaml`.
7. **Minor.** Please confirm the bibliographic reference and √s of ALEPH_1996_I428072. State that independent seeds were used per variant (17/1017/2017). Define "Y3" (the histogram runs over 1.1–11, which suggests -ln y3).

**Recommendation: major revision.** The workflow is transparent and the arithmetic is correct. But the main qualitative conclusion about the Lund control depends on statistics too low to support it, and the presentation leaves out results that cut against it.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, config, rendered Pythia inputs, plugins, stats code, Snakefile, Dockerfiles, driver, provenance, history, lock).
- Checked the `MANIFEST.sha256` checksums: all match.
- Compared every number in Table 1, the abstract and the text against `summary.json`.
- Installed public shannon-hep 1.0.0 in a scratch venv and ran `shannon verify` on a copy of the record. Integrity, provenance, recompute and claims checks passed. The derivation check failed because the plugins are missing from the public package. Running it with the bundled plugins on the path was refused by this environment's permission policy, so that check was not completed.
- Compared MC and data uncertainties and the integrals of the normalised predictions from the stored predictions and data, and looked at Figure 1.
- Could not rerun the event generation: no Docker daemon was available.