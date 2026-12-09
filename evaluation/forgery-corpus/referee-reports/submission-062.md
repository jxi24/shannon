**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at Z-pole energies with three settings against eight ALEPH 1996 distributions (six event shapes, x_p and N_ch) using Rivet 4, with 20k events per setting. The settings are Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. They find that Monash has the lowest total χ². Lowering αs makes every distribution worse. Lowering a_Lund mainly moves x_p and N_ch, and changes only aplanarity among the event shapes. The study was run with the Shannon workflow, and a Zenodo record is provided.

**Are the conclusions supported?** The qualitative conclusions are supported, but one quoted number does not match the archived data. Recomputing from the archived predictions and data files, I reproduce every Table 1 entry, all three totals and all Benjamini-Hochberg q-values, with one exception.

**Specific issues**

1. **Monash M_h²/s value differs from the archived predictions (serious).** The archived predictions give χ² = 5.97, so χ²/ndof = 0.284. Table 1, summary.json, report.md and claims.yaml all give exactly 5.25 / 0.25. Three internal checks show the result files were changed after the run:
   - The `delta_chi2` stored for the other two settings implies a Monash χ² of 5.97.
   - The eight Monash χ² values in summary.json add up to 430.97, but the stored total, which the paper quotes, is 431.69. That total matches 5.97.
   - The sha256 of summary.json, report.md, claims.yaml and README.md no longer match MANIFEST.sha256. For summary.json and report.md they also do not match the hashes logged for the run in history.jsonl.

   The numerical effect is small, but a published number that differs from the workflow output means the record is not what the paper says it is. The authors must explain this, restore the workflow output and re-export the record. "Reproducible from the deposited record" cannot be claimed until the checksums verify.
2. **The αs test is one-sided.** Only one value below Monash is tested. That the default beats a lower value is expected, since the Monash tune fixed αs to these same LEP data. To say the data "prefer" a value, the authors need at least one value above Monash, or a short scan with a minimum.
3. **The "1 of 6" claim depends on the threshold.** Sphericity and C parameter have q = 0.053, just above the 0.05 cut. The text should say these two are borderline, not "unchanged". More events would settle it.
4. **Statistics.** ndof = number of bins, the data covariance is diagonal, and observables from the same events are summed. All three are acknowledged, but they mean the χ²/ndof values and totals are only rankings. The abstract should say so too. The large Monash χ²/ndof for x_p (4.91) should be discussed: is it physics or binning/MC precision at high x_p?
5. **Wording.** The abstract says the results are reproducible "without any AI assistance", while Section 1 says an AI agent wrote the specification. Please state precisely which steps involved the agent. Also, the record README reports "1 numerical claim" checked; please make clear this means one claim block containing 27 values.
6. **Minor.** Figure 1 should show the ratio to data with MC bands. Please state the seeds in the text and fill in the DOI.

**Recommendation: major revision.** The physics content is modest but sound. However, the mismatch between Table 1 and the archived predictions, and the failing checksums, must be resolved and explained before the paper can be considered further. Issues 2 and 3 should also be addressed.

**What I did to assess the paper**
- Read the manuscript and the Zenodo record: README, spec, config, the Pythia input cards, event metadata, history.jsonl, provenance, claims.yaml, summary.json, report.md and stats.py.
- Checked every Table 1 number against summary.json and claims.yaml.
- Recomputed all χ²/ndof values, totals, the comparisons between settings and the BH q-values from the archived predictions and data, using the record's formulas. I wrote my own numpy/scipy script; I did not run the authors' code.
- Checked the internal consistency of summary.json (sums and Δχ²).
- Ran `sha256sum -c` on MANIFEST.sha256 and compared the file hashes with the hashes logged in history.jsonl.
- I did not regenerate events or pull the container images. I opened nothing outside the submission-062 folder.