**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The author compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072, eight distributions, 191 bins) using three configurations: the Monash 2013 default, TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. Each configuration has 20k events. Monash ranks best (Σχ² = 398.9). Lowering αs worsens every distribution. Lowering a_Lund mainly shifts x_p and N_ch, and also moves aplanarity and M_h²/s beyond MC noise (q < 0.05). The study was set up by an AI agent through the "Shannon" framework and comes with a Zenodo reproduction package.

**Are the conclusions supported?** The numbers are, but the paper says little. Every value in Table 1 and every q-value in Sec. 3 matches the deposited `summary.json`. The settings files contain exactly the stated parameter changes, each variant has 20,000 accepted events with independent seeds, and the file checksums verify. The conclusion that Monash ranks first is correct, but it is close to guaranteed by construction (point 1). The statement about the Lund "control" rests on marginal significances at low statistics (point 3).

**Specific issues**

1. *Circularity.* Monash 2013 was tuned partly to LEP event shapes and spectra of this kind, including ALEPH data. Moving one parameter of a jointly tuned set, without retuning the others (e.g. TimeShower:pTmin, StringZ:bLund, StringPT:sigma), is bound to make the agreement worse. The paper should say this and cite the Monash paper. A more informative study would retune the correlated parameters at αs = 0.125, or scan αs.
2. *Choice of αs = 0.125.* The paper should give a physics reason for this value, e.g. a 2-loop or CMW-scheme argument, or values used in other tunes. Otherwise the "lower αs" alternative is a straw man.
3. *Statistics.* The author admits that the MC uncertainty is comparable to or larger than the data uncertainty in many bins. That weakens both the χ² ranking and the claim that a_Lund changes "2 of 6 event shapes". Those two q-values are 0.033 and 0.013, and Y3 sits at q = 0.066. Generating e+e- → hadrons is cheap, so ≥10⁶ events per configuration should be used. That would turn the main claim into a robust one.
4. *Data correlations.* ALEPH systematic uncertainties are strongly correlated between bins, but they are treated as uncorrelated. This, and the summing of χ² over observables taken from the same events, should be discussed in a sentence or two, not just noted. Also, the distributions are normalised, so ndof = nbins overcounts by one per distribution. This is minor, but it should be stated.
5. *x_p.* Monash gives χ²/ndof = 4.86 for x_p. The paper should say where the disagreement sits (which x_p region) and whether it is known from the Monash paper.
6. *Figure 1.* It shows no MC uncertainty bands, and the legend uses internal variant labels ("alphas_low", "alund_0p5"). Please add bands and use physics labels. Figures for the other distributions, at least x_p and N_ch, would help.
7. *Reproducibility claims.* The Docker images are referenced by digest but are not in the record, and no registry is given. The framework commit is recorded as "unknown" and the source pins are empty, so the README's "fetches the pinned sources by commit" check cannot work as described. The phrase "reproducible … without any AI assistance" should be qualified until the images are archived or a full rebuild path is shown to work.
8. *References.* Pythia 8.3, Monash 2013, Rivet 4 and the ALEPH paper's full author list/DOI should be cited properly. The paper should also state that Rivet 4.1.4 was used.

**Recommendation: major revision.** The analysis is transparent, and the archived numbers are internally consistent. However, the main conclusion is expected from how the study was built, and the secondary claim rests on low statistics. A revision with much higher statistics, a justified or scanned αs, and a discussion of tuning circularity and correlations could make this a useful short note.

**What I did to assess the paper**
- Read the manuscript and the Zenodo README, spec, config, claims.yaml, report.md, summary.json, provenance.json and history.jsonl.
- Checked every Table 1 value and every q-value quoted in the text against `results/summary.json`.
- Ran `sha256sum -c MANIFEST.sha256`; all 55 files verified.
- Checked the generated Pythia `settings.cmnd` files and the event metadata: parameter changes, seeds, accepted-event counts.
- Read the statistics code (`shannon/stats.py`, BH correction in `analysis.py`) and the Rivet plugin's covariance handling.
- Looked at Figure 1 (sphericity plot).
- Did not rerun the workflow: the images are not in the bundle, and I used only the submission folder.