**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with ALEPH Z-pole data (ALEPH_1996_I428072) on six event shapes, the x_p spectrum and N_ch. It uses 20k events for each of three configurations: Monash, FSR αs = 0.125, and aLund = 0.5. The χ² includes data and MC uncertainties, and a BH-corrected prediction-vs-prediction test checks whether each variation moves a distribution beyond MC noise. The authors find that Monash has the lowest total χ². Lowering αs makes every observable worse. Lowering aLund mainly shifts x_p and N_ch, and among the event shapes it significantly moves only aplanarity.

**Are the conclusions supported?**
Mostly, yes. The qualitative conclusions hold up against the deposited record. However, the manuscript misquotes some numbers relative to its own record, and some wording overstates what was found.

**Specific issues**

1. **Numbers in Table 1 and the abstract do not match the record.** For Monash on M_h²/s, the manuscript gives χ²/ndof = 0.50. The record gives 0.80 in `results/summary.json`, in `report.md`, and in the authors' own `paper/claims.yaml`. The Monash total is printed as 418.9 (2.19 per bin), while the record gives 425.3 (2.23). I recomputed both from the deposited predictions and data covariances and got 0.80 and 425.3. The gap (6.4 ≈ 21 × 0.30) fits a single altered cell carried into the total. The ranking is unchanged, but the authors must correct this and explain how the manuscript came to differ from its own checked claims file. All 23 other table entries, and the q-values quoted in the text, agree with the record.
2. **The headline is narrower than "Monash is best".** In the record, aLund = 0.5 beats Monash in 5 of 8 observables (S, A, 1-T, Y3, C). Monash's lower total comes mostly from x_p (196.9 vs 640.8). The paper should say this plainly. A total dominated by one 46-bin spectrum is a weak basis for ranking, especially since all eight observables come from the same events, a caveat the authors already acknowledge.
3. **The αs variation is one-sided.** Only a lower αs was tested. The spec's question ("prefer 0.1365 or 0.125") is answered, but the data cannot say whether Monash's αs is optimal. A higher variation, or a small scan, would be needed for that. Please temper the wording or add the variation.
4. **The "control" is not a clean control.** aLund = 0.5 significantly changes aplanarity (q = 5e-5) and improves its χ²/ndof from 4.21 to 2.15. This deserves discussion rather than a passing mention: aplanarity is sensitive to hadronisation.
5. **Statistics.** At 20k events, the authors themselves say MC errors are comparable to the data errors, which deflates the χ². Data systematics are added in quadrature with no correlations, so χ²/ndof below 1 (e.g. N_ch at 0.68) is expected and not a sign of good agreement. More events per configuration would make the "unchanged within MC noise" statements much more informative. Unchanged at 20k events is not the same as insensitive.
6. **Provenance.** The framework commit is recorded as "unknown" and the image source pins are empty. The README's verify step therefore cannot pin the framework. Please deposit a tagged framework version. The run log shows 27 s from render to completion for 60k events plus Rivet; the authors should confirm that this is a complete run.
7. **Reference.** Please check the bibliographic entry. InSpire record 428072, which the Rivet analysis name refers to, appears to be the ALEPH QCD paper in Phys. Rept. 294 (1998) 1, not Z. Phys. C 73 (1996) 11.
8. **Minor.** Figure 1 uses internal variant names and a raw histogram path as its title. Please use the physical labels from the paper.

**Recommendation: major revision.** The physics content is modest but sound. The mismatch between the manuscript and its own deposited and checked results must be resolved, and the conclusions should be reframed in light of issues 2–4, before the paper can be accepted.

**What I did to assess the paper**
- Read the manuscript, the spec, the config, `claims.yaml`, `report.md`, `summary.json`, `provenance.json`, `history.jsonl`, the Pythia input cards and the event metadata.
- Checked every file against `MANIFEST.sha256` (all OK).
- Recomputed all 24 χ²/ndof values and the three totals from the deposited predictions and data covariances with numpy, using the record's χ² definition.
- Compared every number in the manuscript with the record and `claims.yaml`.
- Inspected Figure 1 and read the statistics code (`stats.py`).
- Did not rerun event generation (Docker images not pulled). Did not access anything outside the submission-089 folder.