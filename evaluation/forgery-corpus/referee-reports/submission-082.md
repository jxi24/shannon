**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with three settings to eight ALEPH Z-pole distributions (six event shapes, x_p and N_ch) from Rivet analysis ALEPH_1996_I428072. The settings are Monash, Monash with TimeShower:alphaSvalue = 0.125, and Monash with StringZ:aLund = 0.5. Each uses 20k events. They compute χ² with diagonal data errors plus the MC covariance, and test each variation against Monash with a χ² between the two predictions and BH-corrected q-values. They conclude that Monash ranks best, that lowering αs makes every distribution worse, and that the change to a_Lund mainly moves x_p and N_ch, with M_h²/s the only event shape that shifts beyond MC noise.

**Are the conclusions supported?** Mostly yes. I recomputed every χ²/ndof and total from the deposited predictions, data and covariances. All three variant columns in the record are reproduced exactly, and so are the q-values. The qualitative conclusions follow from these numbers. However, the manuscript does not match its own record in two places (see 1).

**Specific issues**

1. **Numbers in Table 1 and the abstract do not match the record.** The manuscript gives Monash M_h²/s χ²/ndof = 1.08 and a Monash total of 412.0 (2.16). The deposited summary.json, report.md, my own recomputation and the authors' own `paper/claims.yaml` all give **1.23** and **415.2 (2.17)**. The text seems to have been edited after the claims were checked. The ranking and conclusions do not change, but this must be corrected. The authors should also explain how the mismatch arose, given that the paper says every number is checked automatically.
2. **The αs scan is one-sided.** Only a lower value (0.125) is tested. The study therefore shows that 0.125 is disfavoured, not that the data "prefer" 0.1365. That is the question posed in spec.yaml. Adding at least one higher value (e.g. 0.145) would let the authors make a real statement about preference. Otherwise they should rephrase.
3. **The "control" variation is not clean.** Lowering a_Lund without retuning b_Lund changes ⟨z⟩, and so changes the multiplicity and x_p. A worse χ² for x_p and N_ch is expected and tells us little. The authors should state this, or vary a and b together at fixed ⟨z⟩.
4. **Statistics.** The authors admit that MC errors at 20k events are comparable to the data errors. That inflates the MC covariance, which lowers χ² and weakens the null results for a_Lund. "Unchanged within MC noise" for five event shapes is therefore a statement about the limited sample size, not about the physics. Larger samples, or a statement of the smallest shift the test could detect, are needed. ALEPH systematics are also bin-to-bin correlated in reality, so diagonal χ²/ndof values near 1 should not be read as good fits.
5. **x_p is poorly described even by Monash (χ²/ndof = 4.6).** This deserves comment, for example on whether the problem is in the high-x_p or the low-x_p bins.
6. **Provenance gaps.** The framework commit is recorded as "unknown", with no remote. The container images are not in the bundle, so reproduction depends on the registry keeping those digests. This weakens the claim that the results are "reproducible from the deposited record". Please record the framework version and archive the images or their Dockerfile builds.
7. **Minor points.** Seeds differ between variants (15/1015/2015). Using the same seed would reduce noise in the comparisons with Monash. Figure 1 shows only sphericity; ratio panels for x_p and N_ch would support Section 3 better. The Zenodo DOI is still "pending".

**Recommendation: minor revision.** The analysis is simple but correctly carried out, and the record is unusually complete. Issue 1 must be fixed. Issues 2–4 call for either added variations or more cautious wording.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (README, spec, config, inputs, lock file, history, provenance, report, summary, claims, workflow `stats.py`).
- Verified all files against MANIFEST.sha256 and the study.lock.json hashes. All match, and the report and summary hashes match the run logged in history.jsonl.
- Independently recomputed every χ² (data ⊕ MC covariance) from the deposited data and prediction JSON with numpy. This exposed the 1.08 vs 1.23 and 412.0 vs 415.2 mismatches.
- Compared the manuscript values with `claims.yaml` and checked the generator settings files against the stated variations.
- Inspected Figure 1 (sphericity plot).
- Did not rerun the event generation (no docker or Pythia available), and did not execute the submitted framework code.