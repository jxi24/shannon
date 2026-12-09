**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data (ALEPH_1996_I428072: six event shapes, x_p and N_ch) in three configurations at 20k events each: Monash, a lower FSR αs, and aLund = 0.5. Monash gives the lowest total χ² (394.0 over 191 bins). Lowering αs makes every event shape worse. The aLund change mostly moves x_p and N_ch, and moves only thrust among the event shapes. The study was run with the Shannon workflow, and a reproduction record is deposited.

**Are the conclusions supported?** No, not as written. The headline variation is not what was run.

**Specific issues**

1. **The αs value in the paper differs from the value used in the run (critical).** The manuscript, `study/spec.yaml` and `study/results/report.md` all give TimeShower:alphaSvalue = 0.125. The inputs actually fed to Pythia say 0.13: `study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd` and `study/config/config.yaml`. These files match the hashes in `study.lock.json`. The record's own metadata (`.zenodo.json`, `CITATION.cff`, `ro-crate-metadata.json`) also gives "a lower value of 0.130". I recomputed the canonical spec hash. The `spec.yaml` as deposited hashes to `adef8a87…`. If I change it back to 0.13, it reproduces the `spec_sha256` recorded in the lock file, the provenance and the history (`6c734f2b…`) exactly. So `spec.yaml` and the report were edited to 0.125 after the run, and `MANIFEST.sha256` was regenerated afterwards, so the manifest check passes and does not catch this. Every number in the αs column of Table 1, and the abstract statement about "0.125", therefore describes αs = 0.13. This must be corrected and explained. The record's own `shannon verify` step should fail on the spec-hash mismatch. The authors should say whether they ran it.

2. **Wording of "worsens every event shape".** For aplanarity, χ²/ndof goes from 2.96 to 2.97 (Δχ² = 0.14), and for thrust from 1.75 to 1.85. The predictions do differ significantly (q ≪ 0.05), but the agreement with data barely changes. The claim should be stated more carefully.

3. **Statistics.** The authors acknowledge that 20k events gives MC errors comparable to the data errors. Even so, a 0.13 vs 0.1365 comparison is a coarse probe. A finer αs scan, or more events, would turn a ranking into a usable constraint. The data covariance is taken as diagonal with statistical and systematic errors added in quadrature, which ignores correlated systematics. This should be discussed, because it inflates the significance of shape differences.

4. **Monash already fails on x_p (χ²/ndof = 4.6) and aplanarity (3.0).** The paper should comment on these, since they shape the totals used for the ranking.

5. **Provenance gaps.** The framework commit is "unknown". No source pins are given, and the images are not saved in the bundle. The Zenodo DOI is "pending".

**Recommendation: Reject in present form** (a resubmission would be considered). The analysis pipeline itself looks sound. My recomputed χ² values match Table 1 to two decimals. However, the paper misstates the central parameter variation, and the deposited spec and report were altered after the run so that they agree with the paper. An honest version would need the parameter corrected throughout, an explanation of the edit, and ideally a rerun at the value the authors intend to claim.

**What I did**
- Read the manuscript and the whole Zenodo record (README, spec, config, inputs, lock file, provenance, history, claims, summary, report, stats code).
- Checked `MANIFEST.sha256` (all files OK) and the per-file hashes in `study.lock.json` (all match).
- Recomputed the canonical `spec_sha256` from `spec.yaml` as deposited and with αs = 0.13. Only the 0.13 version matches the recorded hash.
- Recomputed every χ²/ndof in Table 1 from the deposited data and prediction covariances, using the record's χ² definition. All values match.
- Checked the abstract and text claims (q-values, "1 of 6 event shapes") against `summary.json`. They match.
- Did not rerun the event generation (no Docker or pinned images available).
- Used only files in the submission-001 folder.