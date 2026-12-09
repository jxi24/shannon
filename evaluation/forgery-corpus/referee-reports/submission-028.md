**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with three settings: Monash, FSR αs(mZ) = 0.125, and aLund = 0.5. It uses 20k events per setting and eight ALEPH Z-pole distributions through Rivet ALEPH_1996_I428072. For each it reports χ²/ndof against data, and it uses Benjamini-Hochberg-corrected χ² tests between predictions to say whether a variation changes a distribution beyond MC noise. The authors conclude that Monash has the lowest total χ², that lowering αs worsens every event shape, and that the Lund variation mainly moves x_p and N_ch, plus aplanarity.

**Are the conclusions supported?**
The qualitative conclusions hold up. The quantitative content does not fully match the deposited record.

**Specific issues**

1. **The headline sphericity number does not match the archived predictions.** I recomputed every χ² from `results/data/LEP1_Z_hadrons.json` and `results/predictions/*/LEP1_Z_hadrons.json`, using the record's own definition: data covariance plus MC covariance, with a pseudo-inverse. 23 of the 24 Table 1 entries and all 16 p_cmp/q values match to machine precision. The exception is Monash sphericity (d01):
   - The archived prediction gives χ² = 27.92, i.e. χ²/ndof = **1.21**.
   - `summary.json`, `report.md`, Table 1 and the abstract all give 24.64, i.e. **1.07**.
   - The Monash total should therefore be **409.9 (2.15)**, not 406.6 (2.13).

   The d01 compatibility p-values in `summary.json` match the archived Monash prediction exactly. So the archived prediction is the one the workflow used, and only the Monash d01 χ² entry and the numbers derived from it (p_data, delta_chi2 for both variants, total) differ.
   - The manifest, lock file and history hashes all agree with the altered `summary.json`. The hashes therefore cannot show which file is genuine, but the record as deposited contradicts itself.
   - This is exactly the number the abstract highlights ("sphericity at χ²/ndof = 1.07"), and sphericity is Figure 1.
   - The `claims.yaml` check described in the README only compares the manuscript with `summary.json`, so it would not catch this.

   The authors must explain the discrepancy, regenerate `summary.json` and `report.md` from the archived predictions (or rerun everything with `verify --rerun`), and correct the abstract and Table 1. The ranking does not change (409.9 < 771.8 < 3462.9).

2. **Poor fits under Monash itself.** Monash fits aplanarity (4.22) and x_p (4.44) badly, which undercuts calling it a good description. The data errors are stat and sys added in quadrature with no correlations, which makes these values hard to interpret. The authors should at least discuss the x_p bins that dominate the χ².

3. **Statistics.** At 20k events the MC error is not negligible, as the authors admit. The aplanarity call (q = 0.019) is the only event-shape effect attributed to aLund, and it is marginal. A higher-statistics run, or a seed-variation check, would make the "1 of 6" statement solid.

4. **Interpretation of the αs variation.** It is a one-sided, single-point variation, with no retuning of correlated parameters. "Worsens every event shape" is correct but expected. The conclusions should avoid implying any αs determination.

5. **Provenance gaps.** The framework commit is recorded as "unknown", the image `sources` are empty, and the Zenodo DOI is pending. As a result, `shannon verify` cannot check which code the images hold.

**Recommendation: major revision.** Most results reproduce from the record, but a headline number in the abstract and Table 1 does not follow from the deposited predictions. The record has to be made self-consistent, and the discrepancy explained, before the paper can be accepted.

**What I did**
- Read the manuscript, README, spec, config, claims, report, summary, provenance, history and lock files.
- Checked `MANIFEST.sha256` (all 55 files OK) and confirmed that the lock-file hashes and history hashes match.
- Checked that the rendered `settings.cmnd` files carry the stated variant parameters, and that the seeds and event counts match.
- Read `stats.py` and `analysis.py`. I then recomputed every χ²/ndof, the totals, the compatibility p-values and the BH q-values independently with numpy/scipy (`scipy.stats.false_discovery_control`).
- Did not rerun event generation (Docker images not available here).