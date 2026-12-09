**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at the Z pole with eight ALEPH distributions (ALEPH_1996_I428072: S, A, 1-T, Y3, M_h²/s, C, x_p, N_ch). They use three configurations: Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. Each has 20k events. The χ² includes the data uncertainties (diagonal) and the MC covariance. A χ² test between predictions, with Benjamini-Hochberg correction, decides whether a variation moves an observable beyond MC noise. Monash ranks best (Σχ² = 412.5/191). Lowering αs makes every distribution worse. Lowering a_Lund mainly moves x_p and N_ch, plus aplanarity.

**Are the conclusions supported?** Mostly yes, as stated, and the stated conclusions are modest. I reproduced every number in Table 1, the totals and the q-values from the archived predictions and data. The text matches the archive. But the study is thin for a journal paper, and several statements need qualifying.

**Specific issues**

1. *MC statistics dominate the χ².* From the archived covariances, the median MC/data uncertainty ratio is 2.8 (S), 2.3 (A), 1.8 (1-T), 2.0 (C) and 1.5 (x_p). The MC uncertainty is not just "comparable" to the data uncertainty: it dominates for most event shapes. Values such as Monash S at χ²/ndof = 0.91 or M_h²/s at 0.80 are therefore driven by MC noise, not by the model's quality. The same applies to the "unchanged within MC noise" verdicts for a_Lund. Generating 20k events at the Z pole is cheap, so the authors should use at least 10⁶ events per configuration. Otherwise the event-shape conclusions are underpowered.

2. *Physics design of the αs variation.* Monash's 0.1365 is an effective one-loop value with no CMW rescaling. Lowering it to 0.125 alone, with no compensating change in alphaSorder or CMW and no retune, is bound to under-produce radiation. The result that "lower αs worsens every event shape" is therefore expected and has little physics content. A scan (for example 0.120 to 0.145), including values above Monash, would actually test which αs the data prefer. That is the question posed in the spec, and the paper currently cannot answer it.

3. *a_Lund is not a clean "control".* Changing a without b changes ⟨z⟩, and hence the multiplicity and the x_p spectrum. A control that keeps ⟨N_ch⟩ fixed, by co-varying b_Lund, would separate fragmentation-shape effects from multiplicity effects. The aplanarity shift (q = 5e-5) deserves a physical comment.

4. *Monash fits poorly in x_p (χ²/ndof = 4.28) and aplanarity (4.21).* These two observables supply most of the total χ². The summed x_p prediction is about 3.4% below the data, while N_ch agrees. The authors should check the charged-particle definition (treatment of K0S/Λ decay products) and the normalisation before interpreting this.

5. *Correlations.* The data covariance is diagonal (a stated limitation of the Rivet reference file). The MC covariance is also strictly diagonal, although the histograms are normalised. This should be stated. The use of Σχ² for ranking only is appropriate.

6. *Figure 1* shows no MC uncertainty bands. Given point 1, it should. Showing x_p and aplanarity, which carry the result, would be more informative than sphericity.

7. *Reproducibility claim.* The archive is well organised. All checksums in MANIFEST.sha256 verify, and the inputs match the lock file. However, the framework commit is recorded as "unknown" with no remote, no source commits are pinned, and the images are referenced by digest without a registry and are not included. The claim "reproducible ... without any AI assistance" therefore depends on (a) obtaining a matching shannon-hep release and (b) rebuilding the images from the conda locks, which may not reproduce the recorded digests. Please pin the framework version and deposit the images, or soften the claim.

8. *Minor.* The authorship and affiliation are placeholders, and the DOI is pending. The paper should state the conclusion of the study's own question (which αs is preferred) or explicitly decline to draw one.

**Recommendation: major revision.** The analysis is correct and transparently archived. However, the statistics are too low for the event-shape conclusions, and the single one-sided αs variation does not yet support a physics result.

**What I did**
- Read the manuscript and the full Zenodo record (spec, config, inputs, Snakefile, the stats, analysis and Rivet plugin code, provenance, history, Dockerfiles).
- Verified all files against MANIFEST.sha256 (all OK).
- Checked every Table 1 value against summary.json and claims.yaml.
- Recomputed all χ²/ndof independently from the archived predictions and data (all agree), and checked the q-value bounds quoted in the text.
- Computed MC/data uncertainty ratios, covariance structure and normalisations.
- Inspected Figure 1.
- I did not rerun the event generation (no Docker and no pinned images available).