**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 (Monash 2013) and two single-parameter variations, a lower FSR αs(mZ) and a lower Lund a, with ALEPH Z-pole event shapes, the x_p spectrum and N_ch (Rivet ALEPH_1996_I428072). There are 20k events per configuration. The paper reports χ²/ndof per observable and a χ² test of whether each variation differs from Monash beyond MC noise, with Benjamini-Hochberg correction. Its conclusions are that Monash ranks best, that lowering αs worsens every observable, and that the Lund variation moves x_p, N_ch and only aplanarity among the event shapes. It is framed as a modest-statistics sensitivity study, not a tune.

**Are the conclusions supported?** The numbers in Table 1, the q-values and the rankings match `results/summary.json` exactly. The problem is the αs variation itself. The deposited record shows the simulation did not use αs = 0.125, as the paper states.

**Specific issues**

1. **The αs value that was simulated differs from the one reported (critical).**
   - The Pythia input actually used, `study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`, contains `TimeShower:alphaSvalue = 0.13`. So does the expanded `config/config.yaml`.
   - Both files match the hashes in `study.lock.json`, and `provenance.json` records `inputs_match_lock: true`. The events were therefore generated with 0.13.
   - `.zenodo.json`, `CITATION.cff` and `ro-crate-metadata.json` all describe the study as "a lower value of 0.130".
   - Only `study/spec.yaml`, `results/report.md` and the manuscript say 0.125.
   - The "αs = 0.125" column of Table 1 and the abstract's "from 0.1365 to 0.125" therefore describe a configuration that was not run.

2. **The record was edited after the run (serious).**
   - The sha256 of the current `study/spec.yaml` is 4dce24e4…. The `spec_sha256` recorded in `study.lock.json`, `history.jsonl` and `provenance.json` is 81cd6a87….
   - `spec.yaml` and `history.jsonl` were modified at 21:26:17, about two minutes after the logged run (21:24:15) and after export.
   - `MANIFEST.sha256` was regenerated over the edited files, so a plain checksum check still passes. Only the internal spec hash shows the change.
   - The claim that "all results are reproducible from the deposited record" fails as things stand. Re-rendering from the deposited spec would produce αs = 0.125 inputs that differ from the locked ones.
   - The authors must explain the edit. They should either rerun at 0.125 or correct the paper to 0.13, and deposit an unaltered record whose spec hash matches the lock.

3. **The framework provenance is not pinned.** `framework repo_sha` is "unknown" and no remote is recorded. As a result, `shannon verify` cannot fetch the exact framework, despite the README's claim.

4. **The statistics are limited.**
   - At 20k events the MC uncertainty dominates many bins, as the authors themselves say.
   - The "unchanged within MC noise" statements for the Lund variation are therefore weak null results. They should be stated as limits on the size of a shift, or redone with more statistics.
   - Treating data errors as diagonal, with statistical and systematic uncertainties added in quadrature, ignores correlated systematics. This should be discussed, because it inflates the effective ndof.

5. **The physics interpretation is thin.**
   - Lowering aLund without retuning bLund also changes ⟨z⟩, so the "control" is not a clean fragmentation-shape probe.
   - Monash's poor x_p description (χ²/ndof = 5.26) deserves comment.
   - With only one αs point, the paper cannot say which αs the data prefer. It can only say that one lower value is disfavoured.

6. **Minor points.**
   - Figure 1's legend uses internal labels (`alphas_low`, `alund_0p5`) rather than physical parameter values. This is exactly where the 0.125 vs 0.13 ambiguity should have been visible.
   - The DOI is still "[pending]".

**Recommendation: major revision.** This verdict holds only if the authors give a satisfactory account of issue 2. As submitted, the central αs result is attributed to a value that was not simulated, and the deposited record has been altered after the run. The rest of the analysis is consistent with the record. Once the record is consistent and correct, the study would be a reasonable short sensitivity note.

---

**What I did to assess the paper**
- Read the manuscript and every text file in `zenodo-record/`: spec, config, inputs, lock, history, provenance, summary, report, claims and metadata.
- Checked every Table 1 value and q-value against `results/summary.json`.
- Computed sha256 of the files with `sha256sum`. I compared them with `study.lock.json`, the recorded `spec_sha256` and `MANIFEST.sha256` (all manifest entries pass; spec.yaml does not match the lock).
- Compared file modification times with the run time logged in history.
- Viewed Figure 1.
- I did not rerun the containers: there was no Docker access, and the images were not bundled.