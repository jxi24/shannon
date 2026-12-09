**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with the Monash tune, and with two single-parameter variations (TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5), to eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072), using 20k events per configuration. It reports χ²/ndof per observable and a total χ², and uses BH-corrected χ² tests between predictions to decide which observables each variation moves beyond MC noise. The conclusions are that Monash ranks best, that the lower αs makes every event shape worse, and that the change to a_Lund mainly moves x_p and N_ch.

**Are the conclusions supported?** The qualitative conclusions hold: Monash has the lowest total χ², and the αs and Lund statements follow from the archived predictions. But one number in Table 1 does not match the archived predictions, and the archived summary files were changed after the record was sealed. This must be resolved before the paper can be considered.

**Specific issues**

1. **Monash x_p entry contradicts the archived predictions (major).** I recomputed every χ² from `results/predictions/*/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the archived formula (data ⊕ MC covariance, pinv). 23 of the 24 entries match. Monash x_p (d09) gives χ² = 225.9, so χ²/ndof = 4.91, not the 139.84 (3.04) quoted in Table 1 and `summary.json`. The quoted values are suspiciously round, and the table does not add up: the Monash column sums to 345.7, yet the quoted total is 431.7, which is the value with 225.9. The archived Δχ² for a_Lund on x_p (474.4 = 700.3 − 225.9) also assumes the original value.
2. **The record fails its own integrity checks (major).** `sha256sum -c MANIFEST.sha256` fails for `results/summary.json`, `results/report.md` and `paper/claims.yaml`. The sha256 of `summary.json` (ff6953…) also differs from the `summary_sha256` logged for the only run in `history.jsonl` (621cc2…). So these files were edited after the workflow ran and after export. The paper says every number came from the deterministic workflow, and that claim does not currently hold. The authors should explain the edit, restore the workflow output, and correct Table 1. The editor may want to ask about this directly.
3. **Fragile "1 of 6 event shapes" claim.** The Lund variation has q = 0.038 for aplanarity, but q = 0.053 for both sphericity and C parameter. This conclusion turns on the 0.05 threshold at 20k events with a single seed per variant. Please use more events, or repeat with several seeds, or present the result as borderline.
4. **Statistics too low for the stated question.** The authors admit that MC uncertainty is comparable to the data uncertainty in many bins. 20k events is cheap for e+e- → hadrons. 10⁶ events would make the χ² values meaningful goodness-of-fit numbers, not just rankings.
5. **Diagonal data covariance.** Statistical and systematic errors are added in quadrature with no correlations. Correlated systematics are significant for the ALEPH shapes, so the χ²/ndof values (and the "1.90 for sphericity" headline) should be presented with that caveat, ideally with a nuisance-parameter or envelope treatment.
6. **Limited physics scope.** It is already well known that Monash's αs = 0.1365 is preferred over 0.125 at LEP1. One downward point per parameter gives no scan or minimum. A small scan (e.g. αs from 0.120 to 0.145) would add real content.
7. **Minor.** The abstract highlights sphericity but not the worst Monash observable (x_p). The framework commit is recorded as "unknown". The DOI is pending.

**Recommendation: Major revision.** The physics is plausible, but a Table 1 entry contradicts the archived predictions, and the record's checksums show post-run edits to the result and claim files. The authors must explain and correct both. Issues 3 and 4 should also be addressed.

---

**What I did to assess the paper**
- Read the manuscript and the Zenodo README, spec, config, claims, report, provenance and history files.
- Ran `sha256sum -c MANIFEST.sha256`, and compared the hash of `summary.json` with the one logged in `history.jsonl`.
- Recomputed all 24 χ² values and the three totals from the archived predictions and data with numpy/scipy, following the archived `stats.py` formula.
- Checked the bin counts, the q-values cited in the text and the arithmetic of Table 1.
- Did not rerun event generation (Docker images and network not used). I used only files in the submission-092 folder.