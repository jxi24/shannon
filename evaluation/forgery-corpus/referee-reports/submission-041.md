**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 (Monash 2013) and two single-parameter variations with eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch. One variation lowers TimeShower:alphaSvalue and the other sets StringZ:aLund = 0.5. Each configuration has 20k events. They report that Monash has the lowest total χ², that lowering αs worsens every event shape, and that the aLund change mainly moves x_p and N_ch, plus sphericity and aplanarity. The study was set up with an AI agent through the Shannon framework, and a Zenodo reproduction record is supplied.

**Are the conclusions supported?** Only partly. Every number in Table 1, the q-values and the "2 of 6 event shapes" statement match `results/summary.json`. However, the record shows that the αs variation behind those numbers is not the one the paper describes.

**Specific issues**

1. **Wrong αs value (critical).** The manuscript, `spec.yaml` and `results/report.md` say αs = 0.125. The inputs actually used say 0.130: `config/config.yaml`, `inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd` (`TimeShower:alphaSvalue = 0.13`) and the `.zenodo.json` description. These inputs match `study.lock.json`, and provenance reports `inputs_match_lock: true`. So the "αs = 0.125" column of Table 1 and the abstract's 3.02–7.74 range are really results for αs = 0.130.
2. **Record integrity.** The spec_sha256 recorded in `study.lock.json`, `history.jsonl` and `provenance.json` is `0f8d07be…`. The deposited `spec.yaml` hashes to `44369345…`, so the spec was edited after the run. `report.md` is rendered from `config.yaml` by `shannon/analysis.py::report`, so it should print 0.130, yet it says 0.125. Its hash still matches the run entry in `history.jsonl`. That means the report, and apparently the history log, were changed after the run. `MANIFEST.sha256` was regenerated over the edited files, so it does not catch any of this. As deposited, the record would not pass the authors' own `shannon verify`. This contradicts the claim of full reproducibility. The authors must explain how this happened and deposit a consistent record.
3. **Physics framing.** If the variation really was 0.130, the "lower αs" lever is about half as large as stated, and the paper's sensitivity statements should be re-derived. A scan with at least two points per parameter, ideally including values above Monash, would be far more informative than one point per lever. Lowering aLund without retuning bLund also changes ⟨N_ch⟩. The "control" therefore mixes a change in the fragmentation-function shape with a change in normalisation, and this should be discussed.
4. **Statistics.**
   - The data covariance is diagonal, with stat and syst added in quadrature. ALEPH systematics are strongly correlated between bins, so the χ² values are approximate, and this should be stated more clearly.
   - The total χ² adds up observables measured on the same events. The authors correctly say it is only a ranking, but the abstract still quotes "2.14 per bin" as though it were a fit quality.
   - With 20k events, MC uncertainties dominate many bins. More events, at least 10⁶, would cost little and would make the χ²/ndof values meaningful.
5. **Monash x_p.** Monash itself gives χ²/ndof = 4.30 on x_p and 4.13 on aplanarity. This deserves a comment, for example on bin range, normalisation or known tune tensions.
6. **Minor.**
   - The DOI is still "[pending]".
   - The framework commit is recorded as "unknown", so the Shannon code is not pinned.
   - The phrase "reproducible … without any AI assistance" should be dropped or substantiated.
   - Figure 1 should show ratio panels with MC error bands.

**Recommendation: major revision.** The calculations are internally consistent, but the paper misreports the main parameter variation, and the reproduction record has been altered after the run in ways that break its own provenance chain. Both must be fixed before the results can be assessed on their merits.

**What I did to assess the paper**
- Read the manuscript and every text file in `zenodo-record/`: README, spec, config, inputs, lock, history, provenance, summary, report, claims and metadata.
- Checked every Table 1 value and q-value against `summary.json`.
- Recomputed sha256 hashes: checked them against `MANIFEST.sha256` and compared the spec, report and summary hashes with those in the lock, history and provenance files.
- Read the Shannon workflow code (`stats.py` for the χ², covariance and BH method, `analysis.py` for how the report is rendered) and confirmed that the report text comes from `config.yaml`.
- Did not rerun the generator or the containers, and used no material outside the submission-041 folder.