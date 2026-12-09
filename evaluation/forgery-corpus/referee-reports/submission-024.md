**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The author compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072): six event shapes, x_p and N_ch, 191 bins in total. Three configurations are used: Monash, TimeShower:alphaSvalue = 0.125, and StringZ:aLund = 0.5, each with 20k events. Monash has the lowest total χ² (465.1 over 191 bins). Lowering αs makes every event shape worse (χ²/ndof 7.4–17.4). Lowering a_Lund mainly moves x_p and N_ch, and also changes 4 of the 6 event shapes beyond MC noise (BH-corrected q < 0.05). The paper calls itself a sensitivity study, not a tune.

**Are the conclusions supported?** Yes, for the limited claims made. Every number in Table 1 and the abstract matches `summary.json`. I recomputed every χ², every comparison p-value and the totals independently from the archived predictions and data, and all of them agree. The direction of each shift is physically sensible. With lower αs the means of S, A, 1−T, M_h² and C go down, −ln y3 goes up, ⟨x_p⟩ rises and ⟨N_ch⟩ falls. With lower a_Lund the spectrum gets harder and the multiplicity drops. The record is internally consistent: the MANIFEST checksums pass, `study.lock.json` matches all input and workflow files, the canonical spec hash matches the value in history and provenance, and the report and summary hashes match the logged run.

**Specific issues**

1. **MC statistics limit the "no effect" conclusions.** At 20k events the MC error is on average 1.2–2.6 times the data error on the event shapes (2.6× for sphericity). The author acknowledges this, but the abstract and Section 3 still read "leaves sphericity S, Y3 unchanged within MC noise" as a finding. It is a lack of power. Please either generate more events, or use common random seeds across variants to make the difference test sensitive, and rephrase the null results. The same dilution makes the Monash χ²/ndof values (for example 1.15 for S) look better than the data alone would support.
2. **Data covariance.** The data errors are diagonal, with stat and syst added in quadrature. This ignores the strongly correlated systematics in ALEPH's shape measurements, so χ²/ndof is not a goodness-of-fit measure (for example x_p at 4.95 for Monash). The conclusions already say this, but Table 1 should carry a caveat. A sensitivity check that treats the systematics as fully correlated would also help.
3. **ndof.** ndof is set to nbins, but the distributions are normalised, which removes one degree of freedom. This is minor, but it should be stated.
4. **Physics scope.** The αs variation is one-sided, and no hadronisation parameter is retuned to compensate. The statement that the data "prefer 0.1365 over 0.125" therefore holds only with all other parameters fixed. Adding an upward variation, or at least discussing the known αs–fragmentation degeneracy, would strengthen the paper.
5. **Reproducibility metadata.** The framework commit is "unknown", with no remote. The pinned `sources` are empty. The container images are referenced only by digest, with no registry host, and are not bundled. The README's `verify` therefore cannot do the source-commit checks it advertises. Please record the framework version and an image location that can be resolved, or deposit the images.
6. **Minor points.** Please check that the bibliographic reference (Z. Phys. C 73 (1996) 11) matches the Rivet analysis's own citation. Please show the per-variant N_ch means, since Monash appears low by about 0.5 units. Figure 1 could show MC error bands in the ratio panel.

**Recommendation: minor revision.** The results are correct as reported and fully traceable. The changes requested are about wording, statistical caveats and metadata, not about the central result.

**What I did to assess the paper**
- Read the manuscript and every text file in the Zenodo record: spec, config, inputs, workflow, plugins, the generator driver, provenance, history, lock and claims.
- Checked `MANIFEST.sha256`, the file hashes in `study.lock.json`, the canonical spec hash, and the report and summary hashes logged in `history.jsonl`.
- Recomputed every χ², every comparison p-value and the totals from the archived predictions and data, and checked the BH q-values and every number in the manuscript against them.
- Checked distribution means and normalisations for physical consistency, and the N_ch pulls bin by bin.
- Looked at Figure 1.
- Tried to compare the data with the public Rivet and HEPData reference files. The network proxy blocked this, so the data values are not independently checked against the original source.
- Did not rerun the event generation, because Docker and the images are not available here.