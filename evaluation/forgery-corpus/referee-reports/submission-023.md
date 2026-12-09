**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at e+e- → Z → hadrons (√s = 91.2 GeV, 20k events per configuration) with eight ALEPH 1996 distributions in Rivet 4.1.4: six event shapes, x_p and N_ch. They use three configurations: Monash, FSR αs = 0.125, and aLund = 0.5. The χ² includes data and MC covariance. Changes between configurations are tested with a prediction-vs-prediction χ² and Benjamini-Hochberg correction. Monash ranks best (Σχ² = 398.9 over 191 bins). Lowering αs worsens every distribution. Lowering aLund mainly moves x_p and N_ch, and 2 of the 6 event shapes shift with marginal significance.

**Are the conclusions supported?** Yes, within the paper's stated limited scope. Every number in Table 1, in the abstract and in Section 3 matches `results/summary.json`. I recomputed every χ² and every comparison p-value myself from the deposited predictions and data, and they agree. The archive's checksums, lock file and canonical spec hash all verify. The rendered Pythia inputs contain exactly the stated parameter changes, and the job seeds are independent (11, 1011, 2011). Figure 1 looks physically sensible: lower αs gives a more two-jet-like (narrower) sphericity distribution.

**Specific issues**

1. **Statistical power.** Median MC/data error ratios are about 1.1–2.9 for the event shapes. So MC noise dominates the χ², and the Lund comparisons have low power. Statements that aLund "leaves S, 1-T, Y3, C unchanged within MC noise" are non-detections, not evidence of no effect. The two "changed" shapes (q = 0.033, 0.013) are marginal. Please either increase statistics substantially (≥10⁶ events is cheap for e+e-), or rephrase and state the minimum detectable shift.
2. **Degrees of freedom.** The distributions are normalised, so ndof = nbins overstates the dof by about one per distribution, and the per-bin errors are uncorrelated only approximately. This is minor at this precision, but please state it.
3. **Total χ².** The authors correctly say the total is a ranking only. Since the eight observables come from the same events, I suggest the abstract not quote "398.9 (2.09)" as if it were a fit quality.
4. **Monash tension unaddressed.** Monash gives χ²/ndof = 4.86 for x_p and 2.83 for aplanarity. These deserve a sentence: are they known Monash features, or an artefact of the diagonal data covariance?
5. **One-at-a-time variations.** αs and aLund are correlated with other tune parameters (bLund, pTmin, σ_pT), and a single αs point does not support conclusions about "the" preferred αs. The paper says it is not a tune. Mentioning Monash's own tuning to these same data would put the expected outcome in context. The novelty is modest.
6. **Provenance gaps.** The framework commit is recorded as "unknown". The container images are not bundled, only pulled by digest, so long-term reproducibility depends on an external registry. Please record the framework commit and consider depositing the images. The DOI is still "[pending]".
7. **Minor.** Give the ALEPH paper's full title and the HEPData record. Note that ISR is off (`PDF:lepton = off`) and justify that against the corrected data.

**Recommendation: minor revision.** The results are correct and reproducible from the deposit as provided. The revisions concern how the conclusions are framed (statistical power, χ² interpretation) and filling the provenance gaps. They do not change the main findings.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (README, spec, config, inputs, claims, summary, report, provenance, history, plugin and stats code, Dockerfile driver).
- Checked all 55 files against MANIFEST.sha256 (all OK), checked the study.lock.json hashes (all match) and recomputed the canonical spec hash (matches the history and provenance).
- Recomputed all 24 χ² values and 16 comparison p-values independently with numpy/scipy from the deposited predictions and data. All agree with summary.json.
- Checked every number in the manuscript against summary.json and claims.yaml, and looked at Figure 1.
- Did not rerun event generation, because the pinned images and Docker were not available here. My reproduction is therefore of the statistics stage only.
- Used only the submission-023 folder and standard Python packages.