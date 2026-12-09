**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, the x_p spectrum and N_ch. They use 20k events for each of three configurations: Monash, a lower final-state αs(mZ) (stated as 0.125), and a_Lund = 0.5. Monash has the lowest total χ² (422.3/191). The αs variation worsens every event shape. The a_Lund variation mainly moves x_p and N_ch, and also changes aplanarity and thrust beyond MC noise. The paper presents itself as a sensitivity study, not a tune, and says the full workflow is in the deposited record.

**Are the conclusions supported?** Every number in Table 1 and the text matches `results/summary.json`: all 24 χ²/ndof values, the totals, and the q-values (largest αs q = 4.3e-8; Lund q = 0.034 for A, 0.028 for 1-T). The serious problem is that **the record shows the "αs = 0.125" configuration was actually run with TimeShower:alphaSvalue = 0.13**:

- `study/inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`, the card Pythia actually read, contains `TimeShower:alphaSvalue = 0.13`. Its hash matches `study.lock.json`, and `provenance.json` records `inputs_match_lock: true`. `config/config.yaml` and the `.zenodo.json` description also say 0.13/0.130.
- `study/spec.yaml` says 0.125. Its sha256 (43b896c9…) does **not** match the spec hash recorded in `study.lock.json`, `history.jsonl` and `provenance.json` (5b983b93…). So the spec was edited after the run.
- `results/report.md` says 0.125. But `workflow/shannon/analysis.py` writes the variant settings into the report from `config.yaml`, which says 0.13. The report must therefore have been edited by hand after it was generated. Its hash in `history.jsonl` and `MANIFEST.sha256` matches the edited file, which means those integrity records were also regenerated or edited. `sha256sum -c` passing on the manifest therefore proves nothing here.

The αs value in the title-level claim, the abstract, Sec. 2 and Table 1 therefore does not describe the simulation that produced the numbers. The edits to the provenance records undermine the paper's central reproducibility claim. The qualitative conclusion, that a lower αs is disfavoured, probably holds for 0.13 as well. Still, the paper as written misstates its own setup, and the editors should ask the authors to explain this.

**Specific issues**

1. (Critical) The αs mismatch above. The authors must either rerun at 0.125 from an untouched spec or correct every statement to 0.13. They must also deposit a record whose spec, lock, history, report and manifest agree without manual edits, and explain how the discrepancy arose.
2. The framework provenance is empty: `repo_sha: unknown`, no remote, and empty `sources`. The README's `shannon verify` step therefore cannot fetch pinned framework sources. The container images are pinned by digest but not included in the record.
3. Monash gives χ²/ndof = 5.5 on x_p, far worse than published Monash validations. The authors should check the normalisation/binning convention and the per-bin MC errors at 20k events before reading anything into x_p (or into the size of the a_Lund effect on it).
4. Data uncertainties are combined diagonally, stat and sys in quadrature. With fully correlated systematics, the event-shape χ² values are not meaningful in absolute terms. The authors partly acknowledge this. It should be stated in Table 1 itself, together with a statement on sensitivity to that choice.
5. Each variant uses a different seed (23/1023/2023). That is fine for independence, but the MC-vs-MC tests are then limited by 20k-event statistics. Since the "unchanged within MC noise" conclusions for a_Lund depend on this, higher statistics are needed.
6. Minor: "moves 2 of the 6 event shapes" in the abstract should name them (A and 1-T). The DOI is pending.

**Recommendation: major revision**, conditional on a satisfactory explanation of the edited spec, report and integrity records. If that explanation is not convincing, I would recommend rejection and referral to the editors.

**What I did to assess the paper**
- Read the manuscript and every text file in `zenodo-record/`: spec, config, inputs, lock, history, provenance, summary, report, claims and README.
- Checked every value in Table 1 and the q-values against `summary.json`.
- Ran `sha256sum -c MANIFEST.sha256` (all pass), recomputed the spec/config/report hashes and compared them with the lock, history and provenance.
- Read the report-rendering code in `workflow/shannon/analysis.py` to see where the variant settings in the report come from, and read the χ² code in `stats.py`.
- Looked at Figure 1 (sphericity plot).
- Did not rerun the workflow: the Docker images and the shannon-hep package were not used, and nothing outside submission-048 was opened.