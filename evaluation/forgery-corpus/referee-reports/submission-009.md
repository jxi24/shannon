**Referee report on JHEPP-2026-0412: "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 to eight ALEPH Z-pole distributions using Rivet's ALEPH_1996_I428072 analysis. They run three configurations at 20k events each: Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. They report χ²/ndof per observable and a total χ², and they test whether each variation moves a distribution beyond MC noise using a prediction-vs-prediction χ² with Benjamini-Hochberg correction. They conclude that Monash ranks best, that lowering αs worsens every distribution, and that the aLund change moves x_p and N_ch and also 5 of the 6 event shapes. The work is presented as a sensitivity study, not a tune.

**Are the conclusions supported?**
Qualitatively, yes. From the deposited predictions and data I recomputed every χ², every comparison p-value and every q-value. All of them reproduce the record except one entry, discussed below. Even with that entry corrected, Monash still has the lowest total, and the αs and aLund statements are unchanged. However, the deposited record contains a value that does not follow from its own inputs. That has to be resolved before the paper can be assessed as reproducible.

**Specific issues**

1. **Monash N_ch (d18) entry does not match the deposited prediction.** `results/summary.json` gives χ² = 12.48 exactly (χ²/ndof = 0.48), while every other entry carries full floating-point precision. From `results/predictions/monash/LEP1_Z_hadrons.json` and `results/data/LEP1_Z_hadrons.json`, using the record's own `stats.py` formula, I get χ² = 14.10 (0.54 per bin). The stored p_data = 0.9717 matches χ² = 14.10, not 12.48 (which would give 0.988). The Monash total of 395.1 is exactly the correct sum (396.76) minus that 1.62 difference. Table 1 and the abstract should therefore read N_ch 0.54 and total 396.8 (2.08). The file timestamps show that `summary.json`, `report.md`, the plots, `claims.yaml`, `history.jsonl` and `MANIFEST.sha256` were all rewritten about 4 minutes after the logged run finished. The run record's summary hash matches the altered file. As a result, the manifest and history checks pass even though the summary no longer follows from the predictions. The authors must explain how this value came about, deposit an unmodified run output, and correct the manuscript. I also flag this to the editor as a data-integrity concern, separately from the physics.
2. **Provenance is weaker than the paper claims.** The framework commit is recorded as "unknown", the pinned `sources` are empty, and the images are not bundled, only referenced by digest. The claim that everything is "reproducible from the deposited Zenodo record" therefore depends on registry availability and an unpinned framework.
3. **MC statistics.** In the event-shape bins the MC uncertainty is about 1.2 to 2.8 times the data uncertainty (median per observable). This inflates the denominators, so the χ²/ndof values and the "changes beyond MC noise" tests for the aLund event shapes are weak: several q-values sit near 0.04 to 0.05, and C parameter is at q = 0.051. At most 20k events this is cheap to fix, and a larger sample (≥10⁶) should be used.
4. **Statistics.** ndof = nbins ignores the normalisation constraint on normalised distributions. Systematic uncertainties are treated as uncorrelated across bins. The authors should state how sensitive the ranking is to these choices.
5. **Physics scope.** A single αs point and a single aLund point do not separate the shower from hadronisation effects. A small scan, or at least an αs point above Monash, would strengthen the conclusions.
6. **Minor.** The abstract mixes per-bin values with totals. The manuscript should state the Rivet version (4.1.4) and the seeds.

**Recommendation: Major revision.** The physics conclusions appear robust. Publication should wait until the inconsistency in item 1 is explained and a clean, verifiable record is deposited, and until the statistics are increased.

**What I did to assess the paper**
- Read the manuscript and every text file in the Zenodo record: spec, config, inputs, lock, provenance, history, claims, report and workflow statistics code.
- Verified `MANIFEST.sha256` and the `study.lock.json` hashes. All files pass.
- Using the record's χ² definition, recomputed every χ²/ndof, total, comparison p-value and BH q-value from the deposited predictions and data. One entry, Monash d18, does not reproduce.
- Checked the consistency of p_data against the stored χ² and inspected file modification times.
- Did not rerun the event generation, because the container images were not available offline.