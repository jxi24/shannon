**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 (Monash 2013) and two single-parameter variations, a lower FSR αs and aLund = 0.5, with ALEPH Z-pole event shapes, the x_p spectrum and N_ch. They use Rivet ALEPH_1996_I428072 with 20k events per configuration and fixed seeds. Fits are judged by χ² with data ⊕ MC covariance, and changes between predictions by a χ² test with BH-corrected q-values. They report that Monash gives the lowest total χ² (447.7/191), that the αs variation worsens every event shape, and that the aLund variation mainly moves x_p and N_ch, with only aplanarity changing among the event shapes.

**Are the conclusions supported?** Only in part. Every number in Table 1 and every q-value matches `results/summary.json`. But the deposited record shows that the "αs = 0.125" configuration was not run at αs = 0.125.

**Major issues**

1. **The αs value in the paper differs from the value used to generate events.** The input actually given to Pythia (`inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`) contains `TimeShower:alphaSvalue = 0.13`. The expanded `config/config.yaml` agrees: its question text says "0.130" and its setting is 0.13. Both files match the hashes in `study.lock.json`, and the inputs are recorded as matching the lock. The Zenodo metadata (`.zenodo.json`, `CITATION.cff`, `ro-crate-metadata.json`) also says 0.130. Only `spec.yaml`, `report.md` and the manuscript say 0.125. The paper therefore misstates the parameter of one of its three configurations. This affects the abstract, Sec. 2, Table 1 and the αs conclusions.

2. **The provenance record has been altered after the run.** The sha256 of `spec.yaml` is 4dce24e4…. The `spec_sha256` recorded in `history.jsonl`, `study.lock.json`, `provenance.json` and `report.md` is 81cd6a87…. So the spec was edited after rendering. `report.md` is generated from `config.yaml` (see `report()` in `workflow/shannon/analysis.py`), so it should read 0.13. It reads 0.125, but its hash still matches the `report_sha256` in the run record. The top-level `MANIFEST.sha256` verifies cleanly, which means it was regenerated after these edits. The `shannon verify` re-render check in the README would most likely flag this. The claim that "all results are reproducible from the deposited record" does not hold for the record as deposited. The authors must explain the discrepancy and deposit a consistent record: either rerun at 0.125 or relabel everything as 0.130.

**Minor issues**

3. The comparison is with a fixed Monash tune at 20k events, and the MC errors are large. The statement that MC uncertainty is "comparable to or larger than" the data uncertainty should be quantified, for example with per-observable median ratios. Larger samples would make the χ²/ndof values meaningful.
4. Monash itself describes x_p poorly (χ²/ndof = 5.26), and aplanarity at 3.05. The diagonal data covariance (stat ⊕ syst, no correlations) probably distorts these values. This deserves discussion rather than only the closing caveat.
5. The manuscript omits that aLund = 0.5 gives a lower χ²/ndof than Monash for 5 of 8 observables, all of them event shapes. Its total is worse only because of x_p and N_ch. Since the aLund variation does not significantly change those event shapes (q > 0.05), these improvements are consistent with MC noise. This should be stated explicitly.
6. Sphericity is highlighted in the abstract with no physics reason given. Figure 1 shows 0.8–0.9 MC/data ratios at S > 0.2 even for Monash, and this should be discussed.
7. The framework commit is recorded as "unknown", and the images are not bundled. Long-term reproducibility therefore depends on registry availability.
8. The DOI is still "[pending]".

**Recommendation: major revision.** The physics question is modest but reasonable, and the statistical treatment is adequate for a sensitivity study. However, the main αs variation is mislabelled, and the record's provenance chain has been edited after the run. Both must be resolved before the paper can be considered.

---

**What I did to assess the paper**
- Read the manuscript and the record's README, spec, config, inputs, lock, history, provenance, report, summary and claims files.
- Checked every Table 1 value and q-value against `summary.json`, and checked the abstract statements against the table.
- Ran `sha256sum -c MANIFEST.sha256` (all files OK) and recomputed every hash in `study.lock.json` (all match).
- Recomputed the `spec.yaml` hash and found it does not match the recorded `spec_sha256`.
- Compared the αs value across the spec, config, generator input cards and metadata, and read the report-generation code in `analysis.py`.
- Looked at Figure 1 (the d01 plot).
- Did not rerun the workflow: no docker or pinned images were used.