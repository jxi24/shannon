**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events with Pythia 8.312 for three configurations: Monash, FSR αs(mZ) = 0.130, and aLund = 0.5. They compare each to eight ALEPH 1996 distributions using Rivet. The comparison uses a χ² built from diagonal data uncertainties plus MC uncertainties. A second χ² between predictions, with Benjamini-Hochberg correction, tests whether each variation moves a distribution beyond MC noise. Monash ranks best overall (Σχ² = 422.3/191). Lowering αs worsens every observable. Lowering aLund mainly moves x_p and N_ch, and moves two of the six event shapes (A, 1-T).

**Are the conclusions supported?** Mostly, as far as the paper's modest claims go. Every number in Table 1, the totals and the q-values match the deposited results, and I recomputed them independently from the archived predictions and data. The checksums verify. The physics directions are sensible: lower αs gives narrower events (smaller ⟨S⟩, ⟨C⟩, ⟨1-T⟩, larger ⟨-ln y3⟩). The run history shows a single render and a single run, with no selective reruns. The weak point is the "within MC noise" conclusions, which have little statistical power (point 1).

**Specific issues**

1. *MC statistics.* At 20k events, the MC uncertainty in the event-shape bins is 1.1–2.9× the data uncertainty (median per observable). This lowers the χ² values and makes the null results ("leaves S, Y3, M_h², C unchanged") weak. For example, aLund = 0.5 raises the sphericity χ² from 30.6 to 48.2 against data, yet q = 0.37. Z-pole generation is cheap. Please rerun with ≥10⁶ events per configuration so the MC error is well below the data error, or rephrase these results as "no significant change detected at this precision".
2. *Covariances.* The data covariance is diagonal, with stat and syst added in quadrature, and the MC covariance read from YODA is also purely diagonal. Correlated systematics and the normalisation constraint (normalised distributions; ndof is set to nbins) are ignored. Please discuss how this affects χ²/ndof, or use ndof = nbins − 1 and test sensitivity to an assumed systematic correlation.
3. *Single-point test of αs.* The question asked in the specification (0.1365 vs 0.130) is answered with one alternative point. No other parameters are retuned, and in a real tune αs and fragmentation are fitted jointly. The conclusion "lower αs is disfavoured" holds only with everything else fixed at Monash values. A small αs scan (e.g. 0.125–0.145) would make the study far more informative.
4. *x_p.* Monash itself gives χ²/ndof = 5.5 for x_p, and its integral differs from the data by about 4%. This dominates the total χ² and needs discussion: which x_p region, normalisation convention, MC statistics in the tails.
5. *Multiple testing.* BH is applied separately to each variant (8 tests), not across all 16. Please state which family is corrected. "q < 4e-07" in Sec. 3 is loose; the largest q is 4.3e-08.
6. *Figure 1.* Only sphericity is shown, and the ratio panel has no MC uncertainty bands. Please add the bands, and show x_p and N_ch, where the control variation actually acts.
7. *Reproducibility/provenance.* The framework commit is recorded as "unknown" with no remote, and the container images are not bundled, only pulled by digest from an unstated registry. The Dockerfiles and lock files are included, which helps. Please record the framework version, say where the images live, and consider archiving them. Provide the Zenodo DOI.
8. *Minor.* State that ISR is switched off (PDF:lepton = off) and why that is appropriate for this ALEPH correction. State the treatment of K0S/Λ for N_ch. Report the seeds.

**Recommendation: minor revision.** The results are correct and fully reproducible from the record. The main request (more MC statistics) is cheap and may change the "unchanged within noise" statements. If those conclusions change materially after the rerun, the revision should be treated as major.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (spec, rendered inputs, Pythia/Rivet plugins, stats code, provenance, history, claims file, report).
- Checked all files against MANIFEST.sha256 (all OK).
- Recomputed every χ²/ndof and total in Table 1 from the archived predictions and data with my own script (exact agreement), and recomputed the BH q-values by hand.
- Checked the MC/data uncertainty ratios, the MC covariance structure and the shifts in distribution means, to judge statistical power and physical plausibility.
- Inspected Figure 1.
- Did not rerun the event generation (Docker not used).