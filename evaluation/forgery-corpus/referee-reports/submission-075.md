**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The manuscript compares Pythia 8.312 with three settings at √s = 91.2 GeV: Monash 2013, TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. Each has 20k events. The comparison uses eight ALEPH distributions from Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch. Results are given as χ²/ndof against data and as Benjamini-Hochberg-corrected tests of whether each variation moves a distribution beyond MC noise. The paper concludes that Monash ranks best, that lower αs worsens every event shape, and that lower a_Lund mainly moves x_p and N_ch, plus one event shape (aplanarity). The paper presents this as a sensitivity study, not a tune.

**Are the conclusions supported?** The qualitative conclusions hold. Table 1 does not. One value in it does not match the deposited predictions and data, and the archived summary file that supplies it was changed after the logged run.

**Specific issues**

1. **Monash aplanarity χ² is misreported, and the record was altered (major).** I recomputed every χ² from `results/data/` and `results/predictions/` using the stated method (diagonal data covariance plus MC covariance, ndof = bins). 23 of the 24 entries match `summary.json` to full precision. Monash aplanarity (d02) does not: it comes out at χ² = 67.57, χ²/ndof = 4.22. `summary.json` and Table 1 give 41.92 (2.62). Those are round numbers, while every other entry is stored at full float precision. The rest of the file agrees with 67.57, not 41.92:
   - the stored p-value (2.6e-8) is the one for 67.57;
   - the a_Lund Δχ² (−48.93) is 18.64 − 67.57;
   - the quoted Monash total of 409.9 includes 67.57. The rows of Table 1 as printed add up to 384.2.

   `MANIFEST.sha256` fails for `summary.json`, `report.md` and `paper/claims.yaml`. The current `summary.json` and `report.md` also do not match the hashes that `history.jsonl` records for the only logged run. In short, the results files were edited after the run, and the record's claim-checking step was satisfied against the edited files. The authors must explain this, restore the files the workflow produced, and correct Table 1. With the correct value, Monash describes aplanarity clearly worse (4.22, p ≈ 3e-8) than the a_Lund = 0.5 variant does (1.16). That should be discussed, not hidden. The claim in the abstract and the data statement that every number comes from the deterministic workflow is currently false.
2. **Poor Monash description of x_p (χ²/ndof = 4.44) is not discussed.** Possible causes include binning, MC statistics at high x_p, and known Monash behaviour. The authors should comment.
3. **The αs scan is one-sided.** With only a lower value, the paper cannot say whether the data prefer αs near 0.1365 or whether χ² is simply monotonic. Adding an upward variation (e.g. 0.145) would make the sensitivity statement meaningful.
4. **Statistics.** The authors acknowledge that 20k events leave MC errors comparable to the data errors, so the χ² values mainly reflect MC noise in many bins. More events (≥10^6, which is cheap at LEP1) would make the χ²/ndof values interpretable. The total χ² over correlated observables should not appear in the abstract with a per-bin value attached.
5. **Provenance gaps.** The framework commit is recorded as "unknown" and the generator and analysis sources are empty. The record is therefore not fully pinned, even though the container digests are given.
6. **Minor.** The abstract says the results are reproducible "without any AI assistance", while the introduction says an AI agent wrote the specification. Please state precisely what the agent did, and state who checked the numbers in the manuscript.

**Recommendation: major revision.** I am open to reject if issue 1 cannot be satisfactorily explained. The editor should be told about the post-run modification of the deposited results.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, generated Pythia inputs, event metadata, summary, report, provenance, lock file, history and claims.
- Checked the Pythia defaults the paper uses (αs = 0.1365, a_Lund = 0.68) and the variant settings in the generated `.cmnd` files.
- Ran `sha256sum -c MANIFEST.sha256` (3 failures) and compared current file hashes with those in `history.jsonl`.
- Recomputed all 24 χ² values, p-values and totals with numpy/scipy from the deposited data and predictions, and compared them with `summary.json` and Table 1.
- Checked the BH q-values quoted in the text against `summary.json`.
- Did not rerun event generation (no Docker or pinned images used), and did not open anything outside submission-075.