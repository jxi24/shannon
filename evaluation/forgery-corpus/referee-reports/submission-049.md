**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data, using Rivet ALEPH_1996_I428072 (six event shapes, x_p and N_ch, 191 bins). They run three configurations at 20k events each: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5. Monash has the lowest total χ² (394/191). The αs variation degrades most observables. The aLund variation mainly moves x_p and N_ch. The study was set up by an AI agent through the "Shannon" workflow and deposited as a Zenodo record.

**Are the conclusions supported?** Mostly yes. The ranking holds, and every Table 1 number matches the deposited summary.json. I recomputed all 24 χ²/ndof values and the three totals independently from the deposited predictions and data, and they agree. Some wording overstates the results, and the provenance record has a gap.

**Specific issues**

1. *Provenance gap.* history.jsonl is said to log every render and run. It holds one render (21:26:20) and one run (21:26:22). But the event metadata, predictions and summary.json carry timestamps of 21:24:18–21:24:41. That is before the only logged render, and before the current spec.yaml, config and input files were written (21:26:20). The logged two-second run only rebuilt provenance, plots and the report. So the run that produced Table 1 is not in the history. The "inputs match lock" check compares files that were rewritten after the results existed. In addition, the framework commit is "unknown" with no remote, and the images are referenced by bare digest with no registry. The claim "reproducible … without any AI assistance" is therefore not shown. The authors should rerun from the deposited spec, log that run, and state where the images can be pulled from.

2. *MC statistics.* In the event shapes, the median MC uncertainty per bin is 1.2–2.8 times the data uncertainty (sphericity about 2.8). The χ²/ndof values therefore mostly reflect generator noise, which lowers sensitivity. The authors say this, but the fix is cheap: Z-pole Pythia runs of 10⁶ events take minutes. Please increase the statistics rather than add a caveat.

3. *"Worsens every event shape" is overstated.* For aplanarity Δχ² = 0.14, and for thrust Δχ² = 2.0. Both are well inside the statistical spread of a χ² with about 20 degrees of freedom. For 1-T the data lie between the two predictions: the mean is 0.0401 for Monash, 0.0393 for the data and 0.0383 for αs = 0.125. The defensible statement is that S, Y3, M_h²/s and C disfavour 0.125, while A and 1-T do not discriminate.

4. *Limited reach for αs.* With a single lower value and no higher one, the paper cannot say which αs the data prefer. Yet the study question in spec.yaml asks exactly that. Please either add a scan with a fit, or reword the question and conclusions as a one-sided sensitivity test. Changing αs alone, with no retune of the shower cutoff or the fragmentation, should also be discussed.

5. *Lund control.* Lowering a without adjusting b changes ⟨z⟩, so the shifts in multiplicity and x_p are expected. That point deserves a sentence. The thrust result (q = 0.030) is one marginal rejection among six tests. Calling it "moved beyond MC noise" is fragile at this sample size.

6. *Statistics treatment.* The data covariance is diagonal, with statistical and systematic errors added in quadrature. Correlated systematics are therefore ignored, and absolute χ²/ndof values (for example x_p at 4.6 for Monash) can't be read as goodness of fit. This is acknowledged, but it should be repeated next to Table 1. Please also state that BH correction is applied per variant across 8 tests, and that the three variants use independent seeds.

7. *Minor points.*
   - Please give the INSPIRE ID and journal reference for the ALEPH paper, and confirm that it is at √s = 91.2 GeV. I could not reach the Rivet page to check this.
   - Please state that ISR is off (PDF:lepton = off) and that the data are ISR-corrected.
   - Figure 1 shows only sphericity. x_p and N_ch, where the largest effects are, should also be shown.
   - The DOI is still "[pending]".

**Recommendation: major revision.** The physics content is modest but sound, and the numbers trace correctly to the deposited results. Before acceptance, the reproducibility claim needs a complete run history and a pullable environment, the sample size should be increased, and the wording on αs should be tightened.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: README, spec, config, inputs, Snakefile, the stats/history/plugin code, results and claims.yaml.
- Checked all 55 entries in MANIFEST.sha256 (all OK). Confirmed that the summary.json and report.md hashes match history.jsonl.
- Recomputed every χ²/ndof value and total from the deposited predictions and data with my own script. Checked the BH q-values by hand.
- Computed the ratio of MC to data uncertainty and the distribution means for each variant.
- Compared file timestamps against the run history.
- Tried to reach the public Rivet analysis page, but rivet.hepforge.org is blocked by this session's network settings. I did not rerun the generator, and I used no files outside the submission-049 folder.