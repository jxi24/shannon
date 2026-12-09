**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20k e+e-→Z→hadrons events at 91.2 GeV with Pythia 8.312 in three configurations: Monash, TimeShower:alphaSvalue=0.125, and StringZ:aLund=0.5. They compare each to eight ALEPH_1996_I428072 distributions through Rivet 4. The figures of merit are χ²/ndof against data, using diagonal data errors plus MC variance, and a χ² test between each variant and Monash, corrected with Benjamini-Hochberg. They find that Monash has the lowest total χ², that the lower αs makes every observable worse, and that the aLund change moves x_p, N_ch and aplanarity.

**Are the conclusions supported?** The numbers are accurate. Every Table 1 value matches the deposited summary.json, and I recomputed the χ² from the archived predictions and data and got the same values. The narrow conclusions follow from the results. The framing, though, is more selective than the results justify, and the physics content is thin.

**Specific issues**

1. *Circularity and novelty.* Monash 2013 was tuned to LEP Z-pole data, including these ALEPH event shapes. That Monash beats a 0.011 shift in αs is expected and was already known from the tune itself. The paper needs to state this and explain what the study adds.
2. *Selective framing of the aLund result.* The abstract stresses Monash's lowest total χ². It does not say that aLund=0.5 gives a lower χ² than Monash in 4 of 8 distributions, including four of the six event shapes: S 0.80 vs 1.21, A 1.16 vs 4.22, 1-T 1.07 vs 1.66, C 0.73 vs 1.84. The Monash lead comes almost entirely from x_p (46 bins, χ² 620 vs 204) and N_ch. This should be in the abstract and discussed. Monash's poor aplanarity (χ²/ndof 4.22, max pull 6.4) and poor x_p (4.44) also need comment.
3. *Statistical power.* For the event shapes, the archived MC errors are a median 1.1 to 2.9 times the data errors, and up to about 3.9 times. So MC noise sets both the good χ²/ndof values for Monash and the "unchanged within MC noise" verdicts for aLund. M_h²/s (q=0.087) and C (q=0.108) are borderline. "Unchanged" is a statement of no power, not a null result. The authors should run at least 10 times more events, or rephrase. As it stands, the stated aim of separating shower effects from fragmentation effects is not achieved.
4. *Control variation.* Changing aLund without retuning bLund (or adjusting it to keep ⟨z⟩ or ⟨N_ch⟩ fixed) mixes a shape change with a change in multiplicity. A control that holds the multiplicity fixed would be more informative.
5. *Statistics.* Diagonal data errors, with systematics treated as uncorrelated between bins, inflate the effective ndof. So does a diagonal MC covariance for normalised histograms. The authors acknowledge both. The resulting p-values should not be read literally, and the text should say so next to the q-values. Tuning studies usually also add a theory or envelope uncertainty, which is not discussed.
6. *Scope.* Two single-point variations are a minimal sensitivity study. Even a short αs scan (for example 0.120 to 0.145) would turn a ranking into a constraint. The archived framework appears to support scans (scan: null).
7. *Reproducibility and disclosure.* The record is internally consistent: all 55 MANIFEST checksums verify, and the inputs match the lock. However, the framework commit is recorded as "unknown", the pinned source lists are empty, the image references give no registry, and the images are not bundled. Byte-level re-rendering therefore depends on an unpinned shannon-hep>=1,<2. The history entry has approved_by: null, so no human sign-off on the AI-written specification is recorded. The paper should say who checked the spec. claims.yaml covers Table 1 and Fig. 1 but not the q-values, the per-bin totals (2.15, 18.13, 4.04) or the "6.56–16.90" range in the abstract.
8. *Minor.* The abstract's "worsens every event shape" should say "every observable". Figure 1 needs its caption, a description of the uncertainty bands and a ratio-panel label. The DOI is still pending.

**Recommendation: major revision.** The results are correct and transparently archived. The interpretation needs rebalancing (points 1–2), more statistics or toned-down null claims (point 3), and a better-defined control (point 4) before the paper makes a publishable contribution.

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, rendered Pythia inputs, generator driver, Rivet plugin, statistics code, history, provenance, report.
- Checked every Table 1 entry against summary.json, and recomputed the χ²s independently from the archived predictions and data.
- Compared the MC and data uncertainties bin by bin, and checked the pull sizes.
- Verified all 55 MANIFEST.sha256 checksums.
- Viewed Figure 1.
- Did not rerun the event generation: the framework isn't pinned, the image registry isn't specified, and snakemake isn't installed on this machine.
- Used only the submission-065 folder.