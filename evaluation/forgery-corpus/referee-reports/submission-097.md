**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at the Monash default with two single-parameter variations, TimeShower:alphaSvalue = 0.130 and StringZ:aLund = 0.5. Each configuration has 20k events, compared with eight ALEPH Z-pole distributions through Rivet ALEPH_1996_I428072. Fit quality is a χ² with data and MC covariance. A second χ² between predictions, Benjamini-Hochberg corrected, tests whether each variation moves a distribution beyond MC noise. Monash ranks best (Σχ² = 394.0 over 191 bins). Lowering αs worsens the fit, mainly through x_p, N_ch, S, Y3 and C. The Lund variation mainly moves x_p and N_ch. The study was set up by an AI agent within the Shannon workflow, and a full reproduction package is deposited.

**Are the conclusions supported?** Mostly yes. Every number in Table 1, the q-values and the totals match `results/summary.json` exactly. The inputs, seeds and settings match the spec, and all files in the MANIFEST checksum correctly. The statistics code (`stats.py`, `analysis.py`) does what Section 2 describes: BH is applied per variant across the 8 observables, and the MC covariance comes from the YODA covariance. The caveats in the conclusions are appropriate. Two statements in the abstract and results go further than the numbers.

**Specific issues**

1. *"Lowering αs worsens every event shape" (abstract) is overstated.* The predictions do differ significantly for all observables, but the fit to data barely changes in two cases. For aplanarity Δχ² = +0.14 (2.96 to 2.97), and for thrust Δχ² = +2.0 on 21 bins. The authors should separate "changes the prediction" from "worsens agreement with data", or restrict the claim to S, Y3, M_h² and C.
2. *The Lund effect on thrust is marginal.* q = 0.030 sits close to the threshold, the Δχ² against data is −2.4 (a slight improvement), and the result depends on the BH family size chosen. "Moves 1 of the 6 event shapes" should carry this qualification.
3. *x_p dominates the totals.* It contributes 212 of Monash's 394, and 844 and 649 for the two variations. The total χ² ranking is therefore largely a statement about x_p. Please give totals over event shapes only. The Monash χ²/ndof of 4.6 for x_p also deserves comment (data precision vs. MC statistics, or known mismodelling).
4. *Scientific scope and novelty.* Monash was tuned partly to LEP event shapes, so it is unsurprising that it beats untuned single-parameter shifts. A one-point αs comparison cannot say which αs the data prefer, which is the question the spec asks. A short scan in αs (and a_Lund), or at least a discussion relating to the Monash tuning paper, would make the paper useful. Higher statistics would also turn the χ²/ndof values into real goodness-of-fit statements, which the authors themselves say they are not at present.
5. *Figure 1.* The figure has no caption in the manuscript, and the ratio panel shows no MC uncertainty band. At 20k events the high-S bins visibly fluctuate (Monash about 1.2 above S = 0.7), so a band is needed to read the figure honestly.
6. *Provenance gaps in the record.* The framework commit is recorded as "unknown" (no remote, `dirty: null`). `sources` are empty, so `image_matches_sources: true` holds trivially. The images are not bundled (`images_saved: false`), so reproduction depends on the registry or on rebuilding from the conda locks. The history shows `approved_by: null` for the AI-written spec. Please record the framework commit and state who reviewed the spec. The phrase "reproducible without any AI assistance" is fair for re-execution, but the AI's role in designing the study should stay clearly disclosed, as it is in Section 1.
7. Minor: give the Monash default a_Lund (0.68) in Section 2, and cite the Monash 2013 tune paper.

**Recommendation: minor revision.** The results are correct and reproducible as reported. Items 1–3 and 5 need text or figure fixes. Item 4 is strongly encouraged but would be needed only if the journal expects more than a sensitivity note.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record (READMEs, spec, config, generated Pythia inputs, claims.yaml, summary.json, report.md, provenance.json, history.jsonl, lock and pins files, Dockerfiles).
- Checked every number in Table 1, the abstract and the text against `summary.json`.
- Ran `sha256sum -c MANIFEST.sha256`: all files passed.
- Read the χ², compatibility-test, BH and covariance code and the Rivet plugin.
- Looked at Figure 1 (the sphericity plot).
- Did not rerun the event generation (no Docker or Shannon run), so reproducibility was checked from the archived outputs and code, not by re-execution.