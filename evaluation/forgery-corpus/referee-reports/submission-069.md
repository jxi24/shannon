**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The paper compares Pythia 8.312 with ALEPH Z-pole data (ALEPH_1996_I428072: six event shapes, x_p and N_ch; 191 bins) using Rivet 4. It runs three configurations at 20k events each: Monash, αs^FSR = 0.125, and aLund = 0.5. Its conclusions are that Monash has the lowest total χ², that the lower αs makes every event shape worse, and that the aLund change mainly moves x_p and N_ch, with one event shape (aplanarity) changing beyond MC noise. The authors call it a sensitivity study, not a tune. The study was set up by an AI agent through the "Shannon" workflow, and a reproduction record is deposited.

**Are the conclusions supported?** The qualitative conclusions probably hold. However, one number in Table 1 does not follow from the deposited predictions and data, and the record shows signs of having been edited after the logged run.

**Specific issues**

1. **Monash thrust χ² does not match the record (serious).** I recomputed every χ² from the archived predictions and the data covariance. 23 of the 24 entries match to 4 decimals. Monash 1-T does not: the record gives χ² = 33.10 (χ²/ndof = 1.58), but summary.json and Table 1 give exactly 29.19 (1.39). The p_data stored next to that entry (0.0451) belongs to χ² = 33.10, not to 29.19 (which would give 0.110). So only the χ² field was changed. The knock-on effects are:
   - the Monash total should be 431.7 (2.26), not 427.8 (2.24);
   - on thrust, aLund = 0.5 (1.52) actually beats Monash, so it is better on 4 of 8 observables, not 3;
   - the delta_chi2 values in that row are inconsistent.
   
   The authors' own tool (`shannon verify`, shannon-hep 1.0.0) also reports "[FAIL] recompute … monash/chi2: 29.19 vs recomputed 33.10".
2. **Provenance trail.** summary.json, report.md, the d03 plot, history.jsonl and MANIFEST.sha256 all have timestamps about 3 minutes after the single logged run (21:23:45 vs 21:26:3x). The run entry in history.jsonl carries the hash of the *altered* summary.json. This suggests the run log was rewritten as well. The record's "reproducible without any AI assistance" claim and its provenance PASS lines therefore cannot be taken at face value. The framework commit is also recorded as "unknown", and no source commits are pinned. The authors must explain this and regenerate all results from a clean, logged run.
3. **MC statistics.** In the event shapes the MC uncertainty is 1.2–2.9 times the data uncertainty (median per bin). The χ²/ndof values are therefore dominated by generator noise, and the "not beyond MC noise" statements for aLund are weak (sphericity and C both have q = 0.053). The authors acknowledge this, but at least 10^6 events per configuration is cheap and should be used.
4. **Statistical treatment.** The data uncertainties are taken as diagonal (stat ⊕ syst), with no correlated systematics. Summing χ² over observables from the same events double-counts information, so total χ² is not a meaningful ranking measure either. The total is also dominated by x_p (about 50% for Monash). Please also show per-observable rankings and a version with a correlated systematic.
5. **Physics design.** Changing aLund alone, without bLund, changes ⟨z⟩ and the multiplicity, so it is not a clean "control". A single αs point 0.0115 below Monash is a coarse probe; a small scan, or quoting the preferred value, would be more informative.
6. **Minor.**
   - The "q < 7e-31" bound is loose: the largest q is 6.7e-32.
   - Please state the measured observable binning and the Rivet reference version.
   - The Zenodo DOI is still "pending".

**Recommendation: Major revision.** The physics is plausible but modest. Before the paper can be considered further, the authors must regenerate all results from a clean, logged run, correct Table 1 and the abstract, and explain the post-run changes to the record. If no satisfactory explanation is given, I would recommend rejection and suggest the editor be informed.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, summary, report, provenance, history, lock and claims.
- Checked every file against MANIFEST.sha256 (all match).
- Independently recomputed all 24 χ² values, the totals and the Benjamini–Hochberg q-values from the archived predictions and data with numpy/scipy. This found the Monash thrust discrepancy.
- Checked that the stored p_data is consistent with the stored χ², and compared file timestamps with the run log.
- Installed the public `shannon-hep` 1.0.0 from PyPI in an isolated venv and ran `shannon verify` (integrity PASS, recompute FAIL; re-rendering not possible because the pythia plugin is not public).
- Did not rerun event generation.