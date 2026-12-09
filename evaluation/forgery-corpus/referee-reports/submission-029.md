**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors run Pythia 8.312 at the Z pole with 20k events per configuration. They compare three configurations: the default Monash tune, the shower coupling TimeShower:alphaSvalue lowered from 0.1365 to 0.130, and the Lund parameter StringZ:aLund lowered from 0.68 to 0.5. The comparison uses eight ALEPH distributions through Rivet (ALEPH_1996_I428072): six event shapes, the scaled momentum x_p and the charged multiplicity N_ch. Agreement is measured with χ² using diagonal data errors plus the MC errors. A χ² between two predictions, with Benjamini-Hochberg correction, tests whether a variation moves a distribution beyond MC noise. Their conclusions are that Monash ranks best, that the lower αs makes every distribution worse, and that the Lund change mainly moves x_p and N_ch.

**Are the conclusions supported?** The numbers are, as far as I can check. Every value in Table 1 matches `results/summary.json`. I recomputed all 24 χ²/ndof values and the three totals (447.7 / 1450.0 / 851.4) from the deposited predictions and data, and they agree. The MANIFEST checksums all pass, and the generator inputs match the spec. The qualitative statements are correct as narrow statements about these samples. Their physics content is limited, however, and the statistical power is too low for some of the wording.

**Specific issues**

1. *Circularity and novelty.* Monash 2013 was tuned to LEP event shapes, x_p and multiplicity, ALEPH included. Changing one tuned parameter and leaving the others fixed can only be expected to make things worse. So "Monash has the lowest χ²" and "αs = 0.130 worsens every shape" add little information. A meaningful αs sensitivity study needs a value above Monash as well as below it, or a scan. It should also re-adjust the parameters that compensate (aLund/bLund, pTmin) at each αs point. Please motivate what the reader learns beyond the Monash tuning paper.

2. *MC statistics dominate.* For the event shapes, the MC error is larger than the data error in most bins: 22/23 bins for sphericity, 19/21 for thrust and 21/24 for C, with median ratios of 1.2 to 2.8. Only N_ch is data-dominated. This lowers all χ² values and weakens the prediction-to-prediction test. The statement that the Lund change leaves five of six event shapes "unchanged within MC noise" is therefore a low-power non-detection, not evidence of insensitivity. aLund = 0.5 actually gives a lower χ² than Monash for 5 of 6 event shapes. 20k events is far too few for the conclusions in the abstract. Rerunning with 10^6 or more events per point would be cheap and should be done. Using the same seed for every variant would also increase the power of the comparison test.

3. *Correlations.* The data covariance is diagonal (stat and syst added in quadrature), so correlated systematics are ignored. The authors acknowledge this, but the abstract still quotes χ²/ndof values as if they were meaningful. The MC covariance ignores the bin-to-bin correlations that normalisation introduces. The total χ² adds up observables from the same events. Ranking by it is acceptable, but the abstract should not report "2.34 per bin" without this caveat.

4. *x_p.* Monash gives χ²/ndof = 5.26 for x_p. The deviations are in the high-x_p bins and in the lowest bins. Please discuss whether this comes from the analysis, the binning or the physics, since Monash is generally considered to describe x_p well.

5. *Wording.* "Worsens every event shape" covers aplanarity, which goes from 3.05 to 3.27, a Δχ² of 3.6. That is not a significant worsening, even though the predictions differ significantly.

6. *Presentation.* Figure 1 is cited but not included in the manuscript. The ratio panels in the deposited plots show no MC uncertainty bands. Please add them, and show x_p and N_ch as well.

7. *Reproducibility record.* The record is unusually complete: pinned image digests, rendered inputs, a lock file, the run history and claims linked to source files. Gaps remain. The framework commit and remote are recorded as "unknown". The verify instructions accept any `shannon-hep>=1,<2`. The container images are not archived, only pulled by digest. `claims.yaml` covers Table 1 but not the q-values or the "2.34" quoted in the text and abstract. The record holds one render and one successful run. Please pin the framework version and consider depositing the images.

**Recommendation: major revision.** The computation is correct and transparently documented. In its current form, though, the study mostly confirms that the default tune is near-optimal, and its low MC statistics limit the robustness claims. More statistics, a bracketing αs scan with re-adjusted compensating parameters, and toned-down claims would be needed for publication.

**What I did to assess the paper**
- Read the manuscript and the Zenodo README, `spec.yaml`, config, `claims.yaml`, report, `summary.json`, provenance, history and the generator input cards.
- Verified all file checksums against `MANIFEST.sha256`; all pass.
- Read the χ², compatibility and BH code (`workflow/shannon/stats.py`).
- Wrote an independent script that recomputed every χ²/ndof and total from the deposited predictions and data; all match Table 1. The script also compared MC errors with data errors bin by bin.
- Inspected the sphericity and x_p plots.
- Did not rerun the event generation (Docker images not pulled), and opened nothing outside submission-029.