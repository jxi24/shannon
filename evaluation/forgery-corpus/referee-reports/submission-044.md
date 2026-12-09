**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors compare three Pythia 8.312 configurations with eight ALEPH Z-pole distributions from Rivet ALEPH_1996_I428072, at 20k events each. The configurations are Monash; Monash with TimeShower:alphaSvalue = 0.125; and Monash with StringZ:aLund = 0.5. The distributions are six event shapes, x_p and N_ch. They report χ²/ndof with data and MC uncertainties combined, and BH-corrected tests of whether each variation moves a distribution beyond MC noise. Monash ranks first. Lowering αs degrades most distributions. The aLund change mainly moves x_p and N_ch, and moves one event shape (thrust).

**Are the conclusions supported?**
Mostly yes, as a modest sensitivity study. I recomputed every χ²/ndof in Table 1, the three totals and all q-values from the deposited predictions and data, and they match. The record's checksums verify. Several statements need tightening, and the provenance claims are stronger than the record supports.

**Specific issues**

1. *MC statistics.* For S, A, 1−T and C, the median MC uncertainty per bin is 1.9 to 2.9 times the data uncertainty. For Y3 and M_h²/s it is about 1.2 times. The event-shape χ² values therefore mostly measure MC noise. Generating 10⁶ events per configuration is cheap and should be done. The paper's caveat in Sec. 4 does not replace this.
2. *"Lowering αs worsens every event shape" (abstract).* For aplanarity, Δχ² = 0.14 over 16 bins. For thrust, Δχ² = 2.0 over 21 bins. The predictions do change (q ≈ 1e-9), but at this precision the data do not discriminate. Please rephrase.
3. *Interpretation.* Monash was tuned to LEP data, ALEPH included, so Monash ranking first is expected. Each variation is a single point with nothing re-tuned. αs and the fragmentation parameters are correlated through multiplicity and x_p, so αs = 0.125 without re-tuning aLund/bLund is not a fair alternative. No value above 0.1365 is tested either. The study's question asks whether the data "prefer" one αs; the results answer it only as a ranking. Please say so explicitly, or add a scan.
4. *x_p dominates the totals.* It contributes 54%, 67% and 74% of the three total χ² values. The totals should be shown with and without x_p.
5. *Diagonal data covariance.* ALEPH systematics are correlated from bin to bin. Please discuss how this affects the χ² values, or use the published correlations if they exist.
6. *BH family.* The correction is applied per variant (8 tests each). This should be stated. I checked that correcting all 16 tests jointly changes no conclusion (thrust q = 0.016).
7. *Figure 1* is referenced but not included in the manuscript, and it has no caption.
8. *Provenance and reproducibility claims:*
   - The framework commit is recorded as "unknown" with no remote, and the source pins are empty. The record's "fetches pinned sources by commit" and "image matches sources" checks are therefore vacuous.
   - The images are referenced only by digest, with no registry, and are not bundled. Rebuilding from the Dockerfiles will not reproduce those digests.
   - The record says history.jsonl logs every render and run. It actually holds one render (21:26:20) and one 2-second run, while the event metadata files are dated 21:24. The run that generated the events is therefore not in the history.
   - claims.yaml covers Table 1 but not the q-values or the textual claims.

   Please fix these, or soften the sentence "reproducible ... without any AI assistance."
9. *Minor:*
   - The N_ch (d18) entry in the data file has no bin edges.
   - The DOI is pending.
   - Please check that the reference [ALEPH 1996] matches the Rivet analysis metadata.
   - The total χ² of 394.0 should be quoted with ndof = 191 in the abstract.

**Recommendation: major revision.** The numbers are correct and reproduce from the deposit. However, higher MC statistics are needed before the event-shape statements carry weight. The interpretation should also acknowledge the tuning circularity and parameter correlations, and the provenance gaps should be addressed.

---
**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, lock, provenance, history, workflow, stats code, Rivet and Pythia plugins, Dockerfiles, and claims.yaml.
- Checked MANIFEST.sha256 with sha256sum; all 55 files are OK.
- Wrote an independent script (numpy/scipy) to recompute the χ²/ndof values, the totals, the prediction-compatibility p-values and the BH q-values (per variant and joint), and to compare MC and data uncertainties bin by bin.
- Inspected the sphericity plot (Fig. 1), the observable labels and binning, and the file timestamps against history.jsonl.
- Did not rerun event generation (the images are not bundled) and did not open anything outside the submission-044 folder.