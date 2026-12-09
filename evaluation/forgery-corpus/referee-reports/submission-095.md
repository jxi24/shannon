**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors run Pythia 8.312 in three configurations: Monash 2013, a lower final-state shower αs(mZ), and a lower Lund a (0.5). Each has 20k events. They compare these with eight ALEPH 1996 distributions in Rivet: six event shapes, x_p and N_ch. χ²/ndof is computed against data with the MC covariance included, and a prediction-vs-prediction χ² with Benjamini-Hochberg correction tests whether each variation moves each observable beyond MC noise. The conclusions are that Monash ranks best, that lower αs worsens every event shape, and that lower a_Lund moves x_p, N_ch and 2 of the 6 event shapes. The work was set up by an AI agent inside the "Shannon" framework and comes with a Zenodo reproduction package.

**Are the conclusions supported?** Only partly. Every number in Table 1 and every q-value claim in the text matches `results/summary.json`. However, the record shows that the "αs = 0.125" configuration was not run at 0.125.

**Specific issues**

1. **Wrong αs value (major).** The Pythia input actually used, `study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`, sets `TimeShower:alphaSvalue = 0.13`. The expanded `config/config.yaml` agrees: it gives 0.13, and its question text says "a lower value of 0.130". Both files are hash-locked in `study.lock.json`. Only `spec.yaml`, `report.md` and the manuscript say 0.125. On top of that, the sha256 of the deposited `spec.yaml` (4436…) does not match the spec hash recorded in `study.lock.json`, `history.jsonl` and the report provenance (0f8d…). The most likely explanation is that the spec was edited after the run. The archive manifest was evidently regenerated afterwards, so `MANIFEST.sha256` still checks out and does not reveal the change. As a result, the abstract, Sec. 2, Table 1's column header and the conclusions about "0.125" describe a configuration that was never simulated. The authors must either rerun at 0.125 or relabel everything as 0.130, and explain how the mismatch arose. The record's claim of "byte for byte" verification did not catch this, so the "reproducible without AI assistance" statement should be qualified.

2. **Interpretation of the αs result.** Even at 0.130, a shift of about 0.0065 producing χ²/ndof of 23.5 for x_p and 7.7 for Y3 deserves physics discussion. Coherent retuning of other parameters (e.g. pT,min and the fragmentation parameters) is ignored, so "lower αs is disfavoured" holds only with everything else fixed at Monash. Please say so explicitly.

3. **Statistics.** The MC uncertainty is said to be comparable to the data uncertainty in many bins. 20k events per point is very cheap for e+e-, so please increase the statistics substantially (≥10⁶) so that the χ² values become meaningful goodness-of-fit numbers rather than only a ranking. The diagonal data covariance, with systematics added in quadrature, also inflates the significance for x_p. Please discuss this, or add a correlated-systematics or nuisance treatment.

4. **Observable mapping.** Please confirm the d-number-to-observable assignment (e.g. d01 = sphericity, d05 = Y3, d18 = N_ch) against the Rivet analysis/HEPData, and state the x_p range used.

5. **Monash fit quality.** Aplanarity (4.13) and x_p (4.30) are poorly described even by Monash. A brief comment, e.g. comparing with the Monash paper, would help.

6. **Minor.** The DOI is "[pending]". The framework commit is recorded as "unknown", so the framework is not actually pinned. Figure 1 should show ratio panels and include all three variants, which the deposited plot does.

**Recommendation: major revision.** The analysis machinery is sound and transparent, but a headline parameter value in the paper differs from what was actually simulated. That must be corrected and the provenance chain repaired before the paper can be assessed further.

---

**What I did to assess the paper**
- Read the manuscript and all text files in the Zenodo record: the READMEs, spec, config, inputs, lock, history, provenance, report, summary and claims.
- Checked every Table 1 value and every q-value statement against `summary.json` and `claims.yaml`.
- Ran `sha256sum -c MANIFEST.sha256` (it passes) and recomputed the hashes of the spec, config, inputs and results, comparing them with `study.lock.json` and `history.jsonl`. This revealed the spec-hash mismatch and the 0.13 vs 0.125 discrepancy.
- Tried hashing variants of `spec.yaml` with 0.13 restored. None reproduced the recorded hash, so the exact original spec could not be recovered.
- Did not rerun Pythia/Rivet: the pinned images were not available offline and Shannon was not installed. I used only the submission-095 folder.