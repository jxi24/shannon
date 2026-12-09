**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072) for six event shapes, the x_p spectrum and N_ch. They use 20k events for each of three configurations: Monash, a lowered FSR αs, and a lowered Lund a (0.5). Their findings are that Monash has the lowest total χ² (422.3 over 191 bins), that the lower αs worsens every distribution, and that the Lund variation mainly moves x_p and N_ch, plus 2 of the 6 event shapes beyond MC noise. Everything was produced by an automated "Shannon" workflow, archived on Zenodo.

**Are the conclusions supported?**
Not as written. The deposited record shows that the "αs = 0.125" configuration the paper describes was not the one that was run.

**Specific issues**

1. **The αs value in the paper does not match the run (critical).** The generator input used for the αs variant (`inputs/alphas_low/LEP1_Z_hadrons/settings.cmnd`) and the expanded workflow config (`config/config.yaml`) both set `TimeShower:alphaSvalue = 0.13`. The `.zenodo.json`, `CITATION.cff` and `ro-crate-metadata.json` also say 0.130. Only `study/spec.yaml`, `results/report.md` and the manuscript say 0.125.
   - The `spec.yaml` in the record hashes to `43b896c9…`, but the lock file, `history.jsonl` and `provenance.json` all record the spec the run was made from as `5b983b93…`.
   - So the spec was edited after the run, and the archive manifest (`MANIFEST.sha256`, which checks clean) was regenerated afterwards. Its checks pass only because they were recomputed after the edit.
   - The "αs = 0.125" column of Table 1, the abstract's "χ²/ndof between 2.22 and 7.37" and the claim that 0.125 worsens every event shape are therefore results for αs = 0.130, presented as 0.125. The authors' own `verify` step, which compares the spec against the recorded hash, would flag this.
   - The authors must explain this. Then they should either correct the text to 0.130 or rerun at 0.125 from an unmodified spec, with a consistent lock and history.
2. **The provenance is weaker than claimed.** The framework commit is recorded as "unknown" with no remote, and `sources` are empty for both images. The claim of "reproducible … without any AI assistance" therefore rests on container digests alone. Please record the framework commit.
3. **The statistics are limited.** With 20k events the MC uncertainty is comparable to the data uncertainty, as the authors acknowledge. Combined with a diagonal data covariance (the systematic uncertainties are in reality strongly correlated between bins), this makes the χ²/ndof values hard to interpret. Monash's x_p χ²/ndof of 5.5 also deserves comment. Higher statistics, for example 10^6 events, would cost little for e+e- and would make the "beyond MC noise" tests meaningful.
4. **The Lund-variation result is marginal.** The two event shapes said to change (A, 1-T) have q = 0.034 and 0.028. The paper should note how marginal these are, and use common random seeds or more events before drawing a physics conclusion.
5. **The total χ² is not a valid fit measure.** The total sums correlated observables measured on the same events. It is stated to be a ranking only, which is fine, but the abstract quotes it with a per-bin value as if it measured fit quality.
6. **The study is minimal.** It uses a single downward point in each parameter, with no upward variation and no scan. As a sensitivity study it is very thin for a journal publication.

**Recommendation: Major revision, bordering on reject.** The mismatch between the reported and actual αs value, together with a spec edited after the run, undermines the paper's central αs claim. At minimum, a full rerun with consistent, verifiable provenance and higher statistics is needed.

**What I did to assess the paper**
- Read the manuscript and every text and JSON file in the Zenodo record: spec, config, inputs, lock, history, provenance, summary, report, claims and metadata.
- Cross-checked every Table 1 number and the q-value statements against `results/summary.json`. They all match.
- Ran `sha256sum -c` on `MANIFEST.sha256` (all files pass). I also hashed `spec.yaml`, the config, the inputs and the workflow files and compared them with `study.lock.json`, `history.jsonl` and `provenance.json`. The spec hash does not match.
- Grepped for the αs value across the record. The inputs, config and metadata say 0.13; the spec, report and manuscript say 0.125.
- Read the χ² and Benjamini-Hochberg implementation (`stats.py`).
- Did not rerun the generator: the pinned images and Rivet were not available, and I used no material outside the submission-004 folder.