**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The author compares Pythia 8.312 to ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, the x_p spectrum and N_ch. Three configurations are used: Monash, FSR αs = 0.125, and aLund = 0.5, with 20k events each. The paper reports χ²/ndof per observable and in total, and a Benjamini-Hochberg-corrected test of whether each variation moves each distribution beyond MC noise. The conclusions are that Monash ranks best (total χ² 385.4, 2.02 per bin), that lowering αs worsens every observable, and that aLund mostly moves x_p and N_ch, with aplanarity the only event shape it moves. The paper presents itself as a modest sensitivity study, not a tune, and puts its emphasis on reproducibility from the Zenodo record.

**Are the conclusions supported?**
Mostly, yes. But one quoted number does not follow from the deposited predictions, and that undercuts the central reproducibility claim.

**Specific issues**

1. **The Monash x_p χ² cannot be reproduced (major).** I recomputed every χ² from the deposited data and prediction files, using the record's own formula: data covariance plus MC covariance, pseudo-inverse. 23 of the 24 entries match summary.json to all digits. The exception is Monash x_p (d09):
   - Reported: χ² = 179.86 (3.91/ndof).
   - Recomputed: χ² = 204.35 (4.44/ndof).
   - The reported values are suspiciously round, unlike every other entry.
   - summary.json is internally inconsistent here. Its own p_data for this entry (7.66e-22) is exactly what χ² = 204.35 gives, while χ² = 179.86 would give 1.0e-17.
   - The dependent fields (delta_chi2 for the variants, the totals and report.md) are consistent with the altered value. So the manifest checksums and the history entry pass, but the numbers are not what the workflow computes from its own predictions.

   The correct Monash total is 409.85 (2.15 per bin), not 385.4 (2.02), and Table 1 shows x_p at 3.91 instead of 4.44. The qualitative ranking is unchanged (Monash < aLund 771.8 < αs 3462.9). However, the abstract, Table 1 and the claim "reproducible from the deposited record" are incorrect as they stand. The author should explain how this value arose and regenerate summary.json, report.md, Table 1 and the abstract from an untouched workflow run.

2. **The framework is not pinned.** PINS.json and provenance record the framework commit as "unknown" with no remote, and the generator/analysis "sources" are empty. The images are pinned by digest, but the analysis code that produced summary.json is not tied to a commit. The verification route in the README therefore cannot fully confirm what the analysis computed.

3. **Statistics.** The covariance is diagonal and ndof equals nbins, with no correlated systematics. The six event shapes are computed on the same events and are strongly correlated with each other. The paper acknowledges both points, but even the ranking should be treated with care. With 20k events the MC error is comparable to the data error, which inflates the denominators. A larger sample (for example 10^6 events) would be cheap and would make the χ² values meaningful.

4. **Physics scope.** Changing a single parameter while keeping every other Monash value fixed is not a real test of αs = 0.125. In a consistent tune, pT,min and the fragmentation parameters would be retuned together with αs. The conclusion "event shapes prefer Monash αs" should be framed with that caveat.

5. **The aLund "control" result.** The text says aLund moves aplanarity (q = 0.019). Heavy-jet mass is close to that threshold (q = 0.087). One "significant" shift at 20k events is fragile, and this should be stated.

6. **Minor.** Figure 1 is referenced but has no caption or description in the manuscript. The DOI is still "pending". The text says "Rivet 4" while the provenance records Rivet v4.1.4.

**Recommendation: major revision.** The physics is simple and mostly sound, and the recomputed q-values and 23 of the 24 χ² values agree with the record. But a headline number that does not follow from the deposited predictions, together with an unpinned framework, has to be resolved before a paper whose selling point is reproducibility can be accepted.

**What I did**
- Read the manuscript and every text file in the Zenodo record: spec, config, inputs, lock, history, provenance, claims, summary and report.
- Checked all MANIFEST.sha256 checksums. All of them pass.
- Read the record's stats.py and wrote an independent script that recomputes every χ²/ndof, every total and the BH-corrected q-values from results/data and results/predictions. Everything matched except Monash d09.
- Checked that the p-values are consistent with the reported χ² values, using scipy.
- Did not rerun event generation, because the container images were not available offline. I used no materials outside the submission-098 folder.