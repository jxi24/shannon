**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at 20k events per configuration with eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch. They use three configurations: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They report χ²/ndof per observable, a total χ² used as a ranking, and BH-corrected tests of whether each variation moves a distribution beyond MC noise. They conclude that Monash ranks best, that the lower αs worsens every event shape, and that the aLund change moves x_p, N_ch and one of the six event shapes.

**Are the conclusions supported?** Mostly, in qualitative terms. But one headline number is not reproduced by the deposited record.

**Specific issues**

1. **The Monash sphericity χ² does not follow from the deposited data and predictions.** I recomputed χ² = Δᵀ(C_data + C_MC)⁺Δ from `results/data/LEP1_Z_hadrons.json` and `results/predictions/*/LEP1_Z_hadrons.json`, following the method in `workflow/shannon/stats.py`. 23 of the 24 Table 1 entries match `summary.json` to the quoted precision. The exception is Monash/sphericity (d01): it comes out at **χ² = 43.7 (χ²/ndof = 1.90)**, not 27.19 (1.18). Monash then totals **431.7 (2.26)**, not 415.2 (2.17).
   - The deposited Figure 1 agrees with the deposited predictions, not with the summary. Its ratio panel shows Monash about 15-20% low at S ≈ 0.4-0.7, where the per-bin pulls are -2.7 and -2.8.
   - Other entries in `summary.json` are consistent with the inflated value instead: Monash d01 p_data, and the alund_0p5 d01 Δχ² of 20.2 (it should be about 3.7).
   - `summary.json` matches the hash recorded in `history.jsonl`, so the record's own checks do not flag this.
   - The abstract's "sphericity at χ²/ndof = 1.18" and the Monash total in Table 1 and the abstract are therefore unsupported. The authors must explain this discrepancy and regenerate the summary from an actual run. The ranking (Monash < aLund < αs-low) is unchanged.
2. **The "1 of 6 event shapes" claim is fragile.** Sphericity and C-parameter sit at q = 0.053 against a 0.05 threshold, with one seed and 20k events. Please increase statistics or add seed replicas before stating how many event shapes the aLund variation moves.
3. **Statistics.** The data covariance is diagonal with systematics added in quadrature, so the χ² values are not goodness-of-fit measures. The authors acknowledge this, but the abstract should not present χ²/ndof = 1.18 (or 1.90) as a quality statement. MC errors are comparable to the data errors, so 20k events is low for a paper whose results are χ² values. Please use at least 10⁵–10⁶ events.
4. **Physics interpretation.** Lowering αs or aLund without retuning correlated parameters (e.g. pTmin, bLund, σ) is a sensitivity probe, not a test of whether "data prefer" a value. The manuscript says this in the Introduction, but the abstract and Conclusions should say it too. Monash's poor x_p description (χ²/ndof = 4.9) deserves comment.
5. **Provenance gaps.** The framework commit is recorded as "unknown" and no generator or analysis source pins are given. Only image digests anchor the software. Please record the framework commit.
6. **Reference.** Please check the citation: the Rivet analysis ALEPH_1996_I428072 appears to correspond to the ALEPH QCD studies paper (Phys. Rept. 294 (1998) 1), not to Z. Phys. C 73 (1996) 11.

**Recommendation: major revision.** The study is simple and largely sound, and the record mostly checks out. However, a headline number in the abstract and Table 1 cannot be reproduced from the authors' own deposited predictions and data, and the record is internally inconsistent on it. This must be resolved, preferably with higher statistics, before the paper can be considered.

**What I did to assess the paper**
- Read the manuscript and all documentation in `zenodo-record/`: the READMEs, spec, config, claims, report, summary, provenance, history, lock file and pins.
- Checked every file against `MANIFEST.sha256` (all OK, no missing or extra files) and the workflow and input files against `study.lock.json` (all OK).
- Recomputed the spec hash with the bundled canonical-JSON method; it matches the recorded value. Checked that the hashes of `summary.json` and `report.md` match `history.jsonl`.
- Checked that the Pythia settings files match the stated variations.
- Independently recomputed all 24 χ² values, the totals and the variant-vs-Monash compatibility p-values from the deposited data and prediction files with numpy/scipy. All matched except Monash d01.
- Looked at Figure 1 and checked it against the recomputed per-bin pulls.
- Checked the abstract's q-value statements against `summary.json`.
- Did not rerun event generation (pinned images not pulled).