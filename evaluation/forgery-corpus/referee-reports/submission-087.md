**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072: S, A, 1-T, Y3, M_h²/s, C, x_p, N_ch), using 20,000 events per configuration. The configurations are Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. Monash has the lowest total χ² (465.1/191). Lowering αs makes every distribution worse. Changing a_Lund shifts x_p and N_ch, and also moves four of the six event shapes beyond MC noise. The study was set up with an AI agent and run by a deterministic workflow in containers pinned by digest.

**Are the conclusions supported?** Mostly. Every number in Table 1, including the totals and the q-values quoted in the text, matches the deposited `summary.json`. I recomputed all 24 χ²/ndof values and the three totals from the deposited predictions and data, and they agree. The ranking and the "4 of 6" statement are correct. The main conclusion is cautious and fits the evidence. The issues below are mainly about presentation and interpretation.

**Specific issues**

1. **The MC uncertainty is the dominant uncertainty, so the size of this problem should be stated.** From the deposited covariances, the median ratio of MC to data uncertainty is 2.9 for sphericity, 2.2 for A, 1.9 for 1-T, 2.0 for C and 1.5 for x_p. MC exceeds data in 90–96% of bins for S, A, 1-T and x_p. Only N_ch is data-dominated (ratio about 0.25). As a result, the χ²/ndof values for the event shapes are strongly diluted. The abstract's highlight, "sphericity at χ²/ndof = 1.15", says more about the 20k-event sample than about how well Monash describes the data. Please either raise the statistics substantially (10⁶ events at the Z pole is cheap) or drop the goodness-of-fit wording from the abstract. The non-significant a_Lund results for S and Y3 should also be described as low power, not as "unchanged".

2. **The "control" is not a clean control.** a_Lund = 0.5 is better than Monash for A, 1-T and C (Δχ² of −31, −35 and −28), and better in 3 of 8 distributions overall. The manuscript does not mention this. It matters for the paper's own question, because it shows that event shapes built from charged particles are sensitive to hadronisation. Varying a_Lund with b_Lund fixed also changes ⟨N_ch⟩, which is presumably what drives much of this. Please discuss this, or vary a and b together along the line of constant multiplicity.

3. **The αs probe is one-sided.** Only a lower value is tested, so the data cannot show that 0.1365 is preferred over higher values. The result is also expected given how Monash was tuned. A small scan, for example 0.125, 0.130, 0.1365, 0.140 and 0.145, would turn this into an informative sensitivity statement.

4. **The χ² definition needs two fixes.** Several distributions are normalised (N_ch and Y3 sum to 1), so ndof = nbins overcounts by one. The data covariance is also diagonal, with statistical and systematic uncertainties added in quadrature. The manuscript acknowledges this, but should state that correlated systematics make the per-observable χ² unreliable in absolute terms, not just the total.

5. **Figure 1 shows no MC uncertainty band**, even though MC is the dominant uncertainty. Please add one. The ratio panel shows Monash 10–18% low for S > 0.4, which deserves a comment.

6. **The seeds differ between variants (16, 1016, 2016).** This is valid, but using common seeds or more events would sharpen the comparison test between predictions.

7. **Reproducibility.** The record is well organised, and all 55 manifest checksums verify. However, the framework commit is recorded as "unknown" with no remote. The images are referenced by digest without a registry and are not included in the record (Dockerfiles and conda locks are provided). The claim "reproducible without any AI assistance" therefore depends on artefacts the record does not fully pin. Please pin the framework version and state where the images are hosted.

**Recommendation: minor revision.** The numbers are correct and the main claim is modest and supported. However, the statistics should be increased or the abstract's wording revised, and the a_Lund result and the one-sided αs probe need proper discussion.

---

**What I did to assess the paper**
- Read the manuscript and the README, spec, config, claims, history, provenance, run inputs and event metadata in the Zenodo record.
- Ran `sha256sum -c` on MANIFEST.sha256: all 55 files passed.
- Checked every Table 1 value and the q-values quoted in the text against `summary.json`.
- Recomputed all χ² values independently from the deposited predictions, data and covariances with my own Python script, and computed the ratio of MC to data uncertainty for each observable.
- Checked that the Pythia settings files match the stated variants, and that the generated cross-section (41.4 nb) is consistent with the hadronic Z peak.
- Inspected Figure 1.
- I did not rerun the event generation, because no pinned images were available. I used only files in the submission-087 folder.