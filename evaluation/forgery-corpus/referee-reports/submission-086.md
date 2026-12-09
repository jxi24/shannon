**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares three Pythia 8.312 configurations with ALEPH Z-pole data (Rivet ALEPH_1996_I428072, 8 distributions, 191 bins, 20k events each): the default Monash tune, a lowered final-state shower αs (stated as 0.125), and a lowered Lund a (0.5). Monash has the lowest total χ². The paper says the αs variation makes every event shape worse, and that the Lund variation moves x_p, N_ch and 2 of the 6 event shapes beyond MC noise. Everything was produced with the Shannon workflow, and the paper says all results can be reproduced from the Zenodo record.

**Are the conclusions supported?**
Not as written. The numbers in Table 1 match `results/summary.json` exactly. But the record shows that the "αs = 0.125" sample was actually generated with **TimeShower:alphaSvalue = 0.13**:
- `study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd` (the input Pythia actually read) contains `TimeShower:alphaSvalue = 0.13`. `study/config/config.yaml` has the same value. Both files are hash-locked in `study.lock.json`, and `provenance.json` says `inputs_match_lock: true`.
- The spec hash recorded in `study.lock.json`, `history.jsonl` and `provenance.json` (5b983b93…) is reproduced only by a spec with αs = 0.13 and a question text reading "0.130". I recomputed it with the record's own canonical-JSON method. The deposited `spec.yaml` (αs = 0.125) does not reproduce it.
- `.zenodo.json`, `CITATION.cff` and `ro-crate-metadata.json` all say "0.130". Only `spec.yaml`, `results/report.md` and the manuscript say 0.125.

So `spec.yaml` and `report.md` were changed after the run, and `MANIFEST.sha256` was regenerated afterwards (it verifies cleanly, so it does not catch the change). Whatever the cause, the paper describes a variation that was not run. The qualitative conclusion (lower αs fits worse) probably still holds for 0.13. But every number in the αs column, the "2.22–7.37" range in the abstract, and the stated size of the variation (−0.0115 rather than the actual −0.0065) are attributed to the wrong setting. The claim of reproducibility "without any AI assistance" also fails: re-rendering from the deposited spec would produce inputs that do not match the locked ones. I could not run `shannon verify` myself.

**Specific issues**
1. **(Critical)** The αs value is inconsistent, as described above. Regenerate at 0.125, or relabel everything as 0.13. Explain how `spec.yaml`/`report.md` came to differ from the locked inputs, and deposit a consistent record.
2. The provenance is weak: the framework commit is "unknown" and no remote is recorded, the generator/analysis `sources` are empty, and the images are not in the bundle. Pulling them by digest depends on a registry that is not named.
3. Monash itself describes x_p poorly (χ²/ndof = 5.52). This should be stated and discussed, since x_p dominates the total χ².
4. The total χ² adds observables measured on the same events, and the data covariance is diagonal. The authors acknowledge both, but then "2.21 per bin" in the abstract should not be presented as a goodness of fit.
5. 20k events is low. As the conclusions admit, MC uncertainty is comparable to the data uncertainty in many bins. The lack of significance for several Lund event-shape shifts (q = 0.18–0.46) may simply reflect low statistics, so "unchanged" is too strong. Higher statistics, or a reported minimum detectable shift, would help.
6. The paper needs a scan or at least two αs points to support any statement about preferred αs. A single variation can only show sensitivity.
7. Minor: "q < 4e-07" is loose, since the largest q is 4.3e-08. The DOI is still pending.

**Recommendation: major revision.** The analysis method is reasonable and the record is otherwise well organised. However, the main αs result is attributed to a parameter value that the deposited inputs show was not used, and the record was altered after the run. This must be resolved before the paper can be considered.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (README files, spec, config, inputs, lock, history, provenance, summary/report, claims, stats code).
- Checked every Table 1 value against `summary.json` and checked the q-value statements.
- Verified `MANIFEST.sha256` with sha256sum (all OK).
- Recomputed the canonical spec hash for the αs = 0.125 and 0.13 variants of the spec. Only 0.13 matches the recorded hash.
- Grepped the record for the αs value and inspected Figure 1.
- Did not rerun generation (needs docker and the pinned images), and did not run `shannon verify`.