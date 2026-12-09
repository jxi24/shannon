**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The paper compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch; 191 bins) for three configurations at 20k events each: the Monash default, FSR αs(mZ) lowered to 0.125, and Lund a lowered to 0.5. It reports per-observable χ²/ndof including the MC covariance, and Benjamini-Hochberg-corrected tests of whether each variation changes a distribution beyond MC noise. Monash ranks best (Σχ² = 396.8). Lowering αs makes every observable worse. Lowering a_Lund mainly moves x_p and N_ch, and also moves 5 of the 6 event shapes at q < 0.05.

**Are the conclusions supported?**
Mostly yes. Every value in Table 1, the totals, and the q-values quoted in the text match the deposited `summary.json`. I recomputed all χ² values and the compatibility p-values myself from the deposited predictions and data covariances, and they agree. The record's internal checks are consistent: all MANIFEST checksums pass, all study.lock hashes match the files, and the canonical spec hash I recomputed equals the one in the lock, the provenance and the run history. The rendered Pythia inputs carry exactly the stated settings and seeds. The direction of the αs effect, shown in Fig. 1 (fewer high-S events), is physically sensible. The conclusions are modest and correctly framed as a ranking at limited statistics.

**Specific issues**
1. **The C-parameter claim is overstated.** The text says the Lund variation "leaves C parameter unchanged within MC noise", but q = 0.051, right at the threshold. Aplanarity and Y3 are only marginally significant (q = 0.042). Please report these as borderline rather than as a clean 5-vs-1 split. The abstract's "5 of the 6" depends on an arbitrary cut.
2. **The "control" framing needs discussion.** Lowering a_Lund *improves* χ² in 5 of 6 event shapes (S, A, 1-T, Y3, C) and is worse only in M_h²/s. The paper does not mention this. If a fragmentation parameter shifts event shapes noticeably, it is not a clean control for an αs study. The authors should discuss hadronisation sensitivity, and ideally the αs–a_Lund correlation.
3. **The statistics are too low for the stated question.** MC errors are comparable to the data errors, so the χ²/ndof values for the Monash and a_Lund configurations do not support goodness-of-fit statements, as the authors acknowledge. Using roughly 10⁶ events would make the event-shape comparisons meaningful at little cost.
4. **The data covariance treatment is crude.** ALEPH systematics are strongly correlated across bins. Adding stat and sys in quadrature on the diagonal inflates or deflates χ² in uncontrolled ways. At minimum, give results with stat-only errors, or with a correlated-systematic model, as a check.
5. **Only one alternative αs value is tested.** A single point at 0.125 cannot say which αs the data prefer. A short scan, e.g. 0.120–0.145, would answer the question posed in `spec.yaml` far better than one point.
6. **The record has provenance gaps.** The framework commit is recorded as "unknown" and the source pins are empty, so the claimed reproducibility rests entirely on container digests. HepMC event files are not deposited (only metadata), so a full rerun requires regenerating events. Please record the framework commit, and state clearly that the images must stay publicly pullable.
7. **The abstract has minor wording problems.** "Without any AI assistance" sits awkwardly next to Sec. 1, which says an AI agent wrote the specification. Rephrase it as "the deposited workflow reproduces all numbers without an AI in the loop."

**Recommendation: minor revision.** The numbers are correct and reproducible from the record. The revisions needed are in interpretation (issues 1–2) and in strengthening the study (issues 3–5).

**What I did to assess the paper**
- Read the manuscript and all documentation in the Zenodo record (README, spec, config, claims, report, provenance, history, lock).
- Checked every MANIFEST.sha256 entry and every study.lock.json file hash: all match.
- Recomputed the canonical spec hash from `spec.yaml`: it matches the lock, the provenance and the history.
- Checked that the rendered Pythia inputs and seeds match the stated configurations.
- Recomputed all 24 χ²/ndof values, the three totals and the 16 prediction-compatibility p-values from the deposited predictions and data, using the formulae in the record's `stats.py`: all agree with Table 1 and the text.
- Inspected Figure 1.
- Did not regenerate events or rerun the containers (no Docker or image access), and did not check the deposited reference data against HEPData.