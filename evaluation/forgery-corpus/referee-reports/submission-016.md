**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 at 20k events per configuration to ALEPH Z-pole data (ALEPH_1996_I428072: S, A, 1-T, Y3, M_h²/s, C, x_p, N_ch). They use three configurations: Monash, FSR αs = 0.125, and a_Lund = 0.5. Monash ranks best overall (Σχ² = 398.9/191). Lowering αs degrades every distribution. Lowering a_Lund mainly moves x_p and N_ch, plus two event shapes (A and M_h²/s). The authors correctly present this as a low-statistics sensitivity study, not a tune.

**Are the conclusions supported?**
The qualitative conclusions are supported by the deposited predictions. However, one number in Table 1 does not match the archived predictions, and the record shows that the results files were changed after the logged run. This has to be resolved before the paper can be considered.

**Specific issues**

1. **Table 1 value that cannot be reproduced (main issue).** I recomputed every χ² from the deposited predictions and data with the record's own `stats.py` method (data ⊕ MC covariance, pinv).
   - 23 of the 24 entries match to every digit.
   - The exception is Monash N_ch (d18). The deposited predictions give χ² = 18.57 (χ²/ndof = 0.71). The paper and `summary.json` give 16.38 (0.63).
   - In `summary.json` this entry is the only round number (16.38 / 0.63) among full-precision floats.
   - Its own `p_data` (0.854) matches χ² = 18.57, not 16.38.
   - The quoted Monash total of 398.9 is only correct if the term is 18.57, so the table does not add up with its own entry.
2. **The record's integrity checks fail.** `MANIFEST.sha256` fails for `results/summary.json`, `results/report.md` and `paper/claims.yaml`. The hashes in the manifest equal the `summary_sha256`/`report_sha256` recorded for the single successful run in `history.jsonl`. So the files now in the record are not the ones that run produced; they were edited afterwards, and no later run is logged. The authors must explain this and deposit the unaltered outputs. I am bringing this to the editor's attention as a possible data-integrity matter. I cannot rule out an innocent explanation, but the pattern (a single hand-rounded value, a stale p-value, a broken manifest) needs an explanation.
3. **Reproducibility claims are overstated.** The framework commit is recorded as "unknown" with no remote. Generator and analysis `sources` are empty. The images are pinned only by digest. The abstract's "reproducible … without any AI assistance" also sits awkwardly with Sec. 1, which says an AI agent wrote the specification. Please reword: the rerun needs no AI, but the study design was AI-authored.
4. **Statistics.**
   - The ALEPH errors are treated as uncorrelated, and summing χ² over observables from the same events double-counts information. The authors acknowledge this, but the abstract still quotes 2.09 per bin as if it were a fit quality.
   - At 20k events the MC error is often comparable to the data error, which inflates the apparent agreement of Monash. More events (≥10⁶) would be cheap and would make the χ²/ndof values meaningful.
   - Using "ndof = bins" ignores the normalisation constraint on normalised distributions.
5. **Physics content.**
   - Monash fits x_p (4.86) and aplanarity (2.83) poorly. This deserves discussion, as does whether αs = 0.125 combined with a retuned a_Lund/σ_pT could compete.
   - One-parameter variations without retuning correlated parameters limit what the study can say about which αs the data prefer.
6. **Minor.** Figure 1 is referenced but not embedded in the manuscript. The Zenodo DOI is pending.

**Recommendation: Reject in current form.** The paper could be reconsidered as a new submission once the authors deposit the original run outputs, correct Table 1 (Monash N_ch χ²/ndof = 0.71 from their own predictions), and give a satisfactory explanation of the post-run modification. If they do, the science would merit major revision (issues 3–5).

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, lock file, history, provenance, report, summary and claims.
- Ran `sha256sum -c MANIFEST.sha256`: three files fail. Compared the manifest hashes with the run hashes in `history.jsonl`.
- Independently recomputed all 24 χ² values, the p-values and the totals from `predictions/*` and `data/*` with numpy/scipy, using the record's `stats.py` formula.
- Checked every number in the text (the q-values, the "2 of 6 event shapes", the αs range) against `summary.json`.
- Checked the Pythia settings files against the stated variants.
- Did not rerun event generation (the Docker images were not pulled), and did not open anything outside the submission-016 folder.