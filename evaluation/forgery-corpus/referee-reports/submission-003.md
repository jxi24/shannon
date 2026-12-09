**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors generate 20,000 Z→hadrons events with Pythia 8.312 in three configurations: Monash, FSR αs = 0.125, and a_Lund = 0.5. They compare each with eight ALEPH distributions (ALEPH_1996_I428072, d01–d18) using Rivet 4. Monash has the lowest total χ² (409.4 over 191 bins). Lowering αs makes every event shape worse. Lowering a_Lund mainly moves x_p and N_ch, and changes sphericity and aplanarity beyond MC noise. The study was run through the "Shannon" workflow, with an AI agent writing the specification.

**Are the conclusions supported?**
Numerically, yes, and the paper is careful to call this a sensitivity study, not a tune. Every value in Table 1, the totals and the quoted q-values match `results/summary.json`. I recomputed all 24 χ² values, the three totals and the comparison p-values from the deposited predictions and data, and they agree exactly. The physics trends also make sense. With lower αs, mean S, 1-T, C and M_h² go down, Y3 goes up, x_p gets harder and N_ch goes down. With lower a_Lund, fragmentation is harder and N_ch is lower. The MC covariances match 20k events (Poisson scaling).

However, the provenance record does not show that these results came from the deposited specification. This undercuts the paper's central reproducibility claim.

**Specific issues**

1. **Provenance timeline (major).** In the record:
   - The results were written between 21:25:16 and 21:25:39: `data`, `images`, `events/*.meta.json`, `predictions/*`, `summary.json`.
   - `spec.yaml`, `config.yaml`, all `inputs/`, all `workflow/` code and `study.lock.json` were written later, at 21:25:59. That is the only render event in `history.jsonl`.
   - The Snakefile makes `generate`, `predict` and `compare` depend on the code and inputs. A run after that render should therefore have regenerated everything. Instead, only `provenance.json`, the plots and `report.md` were rewritten (21:25:59–21:26:01).
   - The earlier run that actually produced `summary.json` is not in `history.jsonl`, although the history claims to record every render and run.
   - `provenance.json` reports "inputs match lock: yes", but it was written after the re-render, so it does not certify the inputs used to make the predictions.

   The spec's canonical hash is internally consistent, but that cannot show the earlier run used the same spec. The timestamps might be a packaging artefact. Either way, the authors should explain the sequence, deposit the complete history, and ideally provide a fresh `shannon verify --rerun` showing that the results are reproduced.

2. **Framework and image provenance (moderate).** The framework commit is "unknown" with no remote. The images carry no pinned source commits (`sources: {}`), so "image_matches_sources: true" is satisfied trivially. The README's verify step therefore cannot tie the code to a known release.

3. **Statistics (minor).**
   - ndof = nbins ignores the normalisation constraint on the 1/N-normalised distributions.
   - The data covariance is diagonal, with statistical and systematic errors added in quadrature, which inflates χ² for observables dominated by systematics. Please say how this affects x_p (χ²/ndof = 4.3 for Monash). Note that the MC integral (19.56) is about 2.5% below the data (20.06).
   - Thrust under the Lund variation is borderline (q = 0.06). The "2 of 6" statement depends on the threshold and should be worded that way.

4. **Framing (minor).**
   - The a_Lund variation is called a "control", but a is changed without retuning b, so multiplicity shifts as well. The paper should state this.
   - The a_Lund variation describes S, A, 1-T and C better than Monash (4 of 8 observables). This deserves a sentence.
   - A single αs point with 20k events cannot locate a preferred αs. A small scan would make the conclusion more informative.

5. **Figure 1.** The ratio panel shows no MC uncertainty bands. At 20k events these matter in the tails.

6. **Claims file.** `claims.yaml` checks Table 1 only. The q-values and the abstract's ranges are not machine-checked.

**Recommendation: Major revision.** The analysis is sensible and internally consistent. But the deposited record does not establish that the reported results were produced by the deposited specification and workflow, and this must be resolved (item 1) before the paper is published.

**What I did**
- Read the manuscript and every text file in the Zenodo record: README, spec, config, inputs, lock, history, provenance, Snakefile, the stats, spec and history modules, and claims.
- Checked the record against `MANIFEST.sha256` and `study.lock.json`: all files match.
- Recomputed the canonical spec hash, which matches the lock.
- Independently recomputed all χ², totals and compatibility p-values from the deposited predictions, data and covariances.
- Checked the physics trends of the variants and the MC-variance scaling against N = 20,000.
- Compared file timestamps with `history.jsonl` and the Snakefile's dependency graph.
- Inspected Figure 1.
- Did not rerun Pythia or Rivet; the containers were not pulled.