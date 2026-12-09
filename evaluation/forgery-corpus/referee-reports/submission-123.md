**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072) in three configurations: Monash, Monash with the final-state shower αs lowered from 0.1365 to 0.125, and Monash with the Lund a parameter lowered from 0.68 to 0.5. They use 20k events per configuration and 8 distributions (191 bins). Monash has the lowest total χ² (396.8). Lowering αs makes every distribution worse. Lowering a_Lund moves x_p and N_ch strongly and 5 of the 6 event shapes beyond MC noise. The paper is framed as a sensitivity study, not a tune.

**Are the conclusions supported?**
Mostly, and the numbers check out. I recomputed every χ²/ndof in Table 1 and all three totals from the deposited predictions and data, and they match. The q-values quoted in the text match `summary.json`, and the record's checksums verify. But the paper's physics content is thin, and one result is under-reported.

**Specific issues**

1. **MC statistics are the dominant uncertainty, and this is self-inflicted.** In the event shapes, the median ratio of MC variance to data variance is about 8 for sphericity, 4–5 for aplanarity, thrust and C, and 1.3–1.7 for Y3 and M_h². Monash's χ²/ndof values near 1 (e.g. M_h² at 0.67, C at 1.39) therefore mostly reflect MC dilution, not agreement with data. At the Z pole, 10^6 events per configuration is cheap. The authors should rerun at much higher statistics, so the χ² values mean something as goodness-of-fit measures and not only as a ranking.

2. **The a_Lund result is under-discussed.** The a_Lund = 0.5 variant beats Monash in 5 of 8 distributions, including S, A, 1-T, Y3 and C. Monash wins on the total only because of x_p (and N_ch). The spec in the record calls this variant a "control" that was expected to leave event shapes unchanged. That expectation failed, and the manuscript should say so and discuss the physics: hadronization corrections to event shapes at low values, and the a–b correlation. Lowering a without retuning b, or without constraining ⟨N_ch⟩, mixes several effects.

3. **The αs variation is not physically motivated.** In Pythia's one-loop CMW-like scheme, 0.1365 is an effective value. Lowering it to 0.125 without changing the running order or the shower cutoff is expected to fail. Please motivate the choice (for example, by comparison with two-loop running at about 0.118–0.120) or present a scan. With three points, "Monash is preferred" is a trivial statement.

4. **The statistical treatment needs clarifying.**
   - The distributions are normalised, so ndof should arguably be the number of bins minus 1.
   - The data covariance is diagonal (stat ⊕ sys), so correlated systematics are ignored and the χ² is probably overestimated in the tails. Please state this as a limitation.
   - The "beyond MC noise" test depends entirely on the sample size, so it should be reported together with an effect size.

5. **Figure 1 needs improvement.** It has no MC uncertainty bands, and the peak region is unreadable on a linear scale. Please add bands and a log axis or inset, and show at least x_p and N_ch, which drive the conclusions.

6. **The reproducibility claim is overstated.** The abstract says the results are reproducible "without any AI assistance". The record does pin the container images by digest and does lock the inputs. However, the framework commit is recorded as "unknown" with no remote, the "pinned sources" are empty, and `history.jsonl` shows `approved_by: null` for the AI-written spec. Please either pin the framework version or soften the claim. The Zenodo DOI is also still "[pending]".

7. **Minor points.**
   - No references are given for the Monash tune, Pythia or Rivet.
   - There is no discussion of how the event-shape definitions treat ISR, or of the γ*/Z setup (ISR is off, quarks only).
   - `claims.yaml` covers Table 1 but not the q-values quoted in the text.

**Recommendation: major revision.** The numbers are correct and the record is unusually transparent. However, the main results are limited by needlessly low MC statistics, and the paper adds little physics interpretation beyond the obvious ranking. A higher-statistics rerun, an αs scan (or at least a motivated choice), and a proper discussion of the a_Lund outcome would make this a useful short note.

---
**What I did to assess the paper**
- Read the manuscript and the Zenodo record's README, spec, config, inputs (`.cmnd` files), run metadata, provenance, lock file, history, `claims.yaml`, `summary.json` and `report.md`.
- Checked every file against `MANIFEST.sha256`; all match.
- Reviewed the χ², compatibility and Benjamini–Hochberg code in `workflow/shannon/stats.py`, and the Snakefile.
- Independently recomputed all per-observable χ²/ndof and total χ² from the deposited predictions and data with my own script; all reproduce. Also computed the ratio of MC variance to data variance per observable.
- Cross-checked the q-values quoted in the manuscript against `summary.json`.
- Inspected Figure 1 (the sphericity plot).
- Did not rerun the event generation: that needs Docker plus pulling the images.