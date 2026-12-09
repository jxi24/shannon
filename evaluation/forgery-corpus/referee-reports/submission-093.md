**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions from Rivet analysis ALEPH_1996_I428072, using 20,000 events each. The configurations are Monash, a lower FSR αs(mZ) = 0.125, and a lower Lund a = 0.5. The distributions are S, A, 1-T, Y3, M_h²/s, C, x_p and N_ch. The paper reports χ²/ndof against data and a Benjamini-Hochberg-corrected χ² test of each variant against Monash. It concludes that Monash has the lowest total χ², that the lower αs worsens every distribution, and that the Lund change mainly moves x_p and N_ch, with only one event shape (aplanarity) shifting beyond MC noise.

**Are the conclusions supported?** The qualitative conclusions mostly are. I recomputed every χ² and q-value from the archived predictions and data, and the ranking, the effect of the αs variation, and the Lund-variation q-values all match the record. However, two numbers in the manuscript do not match the deposited results:

1. **Monash aplanarity χ²/ndof.** The manuscript (Table 1) gives **2.62**. The record gives **4.22** in `results/summary.json`, `results/report.md` and the authors' own `paper/claims.yaml`, and my recomputation also gives 4.22 (χ² = 67.6 for 16 bins, p ≈ 3×10⁻⁸).
2. **Monash total χ².** The manuscript (abstract and Table 1) gives **384.2 (2.01 per bin)**. The record gives **409.9 (2.15)**. The gap of 25.65 is exactly (4.223 − 2.62) × 16, so the total was recomputed to match the altered aplanarity value.

Both changes make Monash look better. The manuscript also contradicts its own `claims.yaml`, so the advertised `shannon verify` claim check would fail against the text. The authors must correct these values or explain them. As written, the statements that "every number in Table 1 was produced by the Shannon workflow" and that the results are "reproducible from the deposited record" are not true for these entries.

**Further issues**

3. **MC statistics dominate.** The median ratio of MC to data uncertainty is about 2–2.8 for S, A and C, and about 1.1–1.9 for the other event shapes. The χ²/ndof values below 1 for Monash and the Lund variant on event shapes therefore mostly reflect MC noise. The authors acknowledge this, but the abstract's "sphericity at χ²/ndof = 1.21" and the ranking language should be qualified. Using ≥10⁶ events would be cheap and would make the study far more informative.
4. **Monash is not uniformly preferred.** The Lund variant has lower χ² than Monash in 4 of 8 distributions (S, A, 1-T, C). Monash's aplanarity (with the correct 4.22) and x_p (4.44) fits are poor. The conclusions should say so.
5. **Degrees of freedom.** These distributions are normalised, so ndof = nbins overcounts by one per distribution. Also, as stated, diagonal data errors that add statistical and systematic uncertainties in quadrature ignore strongly correlated systematics, so the χ² values are only indicative.
6. **The "control" variant is not a clean control.** Changing aLund without retuning bLund (or re-imposing the multiplicity constraint) is expected to shift N_ch and x_p. The authors should say this, or add a variant with compensated bLund.
7. **Physics framing.** αs = 0.1365 is the Monash value tuned to these same LEP data, so the finding that 0.125 is disfavoured is largely expected. A short scan (for example 0.120–0.145) would turn this from a check into a measurement of sensitivity.
8. **Provenance gaps.** In the record, the framework commit is "unknown", no source commits are pinned (`sources: {}`), and the container images are not bundled ("pulled by digest"). Long-term reproducibility therefore depends on registry availability. Also, the Zenodo DOI is still "pending".

**Recommendation: Major revision.** The analysis pipeline itself appears sound and internally consistent. But the manuscript reports two values that differ from the authors' own archived results, in a direction that favours the default tune. This must be corrected and explained before the paper can be considered further. Higher statistics and the clarifications above are also needed.

---

**What I did to assess the paper**
- Read the manuscript and all key files in `zenodo-record/`: README, spec, config, inputs (`settings.cmnd`, `run.json`), summary, report, provenance, history, lock file and claims.
- Checked all 55 files against `MANIFEST.sha256`; all match.
- Read the χ², compatibility and BH code in `workflow/shannon/stats.py` and `analysis.py`.
- Recomputed every χ²/ndof, the totals and the BH q-values from the archived predictions and data with my own numpy/scipy script, and compared them with Table 1 and `claims.yaml`.
- Computed the ratio of MC to data uncertainties per distribution.
- Inspected Figure 1 (the sphericity plot).
- Did not rerun event generation (no Docker or pinned images available), and used only the submission-093 folder.