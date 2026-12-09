**Referee report on JHEPP-2026-0412: "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary**
The authors run Pythia 8.312 three ways: the Monash default, the FSR αs(mZ) lowered from 0.1365 to 0.125, and the Lund parameter a lowered from 0.68 to 0.5. Each run has 20k events. They compare all three with eight ALEPH Z-pole distributions through Rivet (ALEPH_1996_I428072): six event shapes, x_p and N_ch. Monash has the lowest total χ² (389.4 over 191 bins). The αs variation makes every distribution worse. The a_Lund variation mainly moves x_p and N_ch, and it also shifts 4 of the 6 event shapes beyond MC noise, using a BH-corrected χ² test between predictions. The authors call it a sensitivity study, not a tune.

**Are the conclusions supported?**
Yes, as stated. I recomputed every χ² in Table 1, the three totals, the compatibility p-values and the BH q-values from the deposited predictions and data. All of them match the record and the manuscript. That includes the abstract's "4 of 6" and "q < 1e-34". The checksums in MANIFEST.sha256, the lock-file input hashes, the canonical spec hash, and the summary/report hashes in the run history all agree with one another. The rendered Pythia inputs carry exactly the stated parameter changes. The predictions also move the way physics says they should: lower αs gives narrower event shapes (smaller mean S, 1-T, C, M_h²/s; larger mean −ln y3), lower N_ch and a harder x_p. Lower a_Lund gives a harder x_p and lower multiplicity.

**Specific issues**
1. **Limited physics content.** Monash was tuned to LEP data, including these ALEPH distributions. So it is expected that Monash beats two one-parameter detunes, and this result says little on its own. The paper would be more useful with a scan in αs (and a), or at least a χ² profile, and with a comparison to the known αs–a/b correlation in tunes.
2. **The a_Lund "control" is not clean.** Changing a without retuning b (or the multiplicity) changes N_ch. Event shapes computed from charged/all particles then respond indirectly. The claim that the fragmentation variation moves event shapes should be discussed with this in mind. The direct shifts are also small (Y3 at q = 0.049 is borderline).
3. **MC statistics.** The median MC uncertainty per bin is about 1.2–2.8 times the data uncertainty, depending on the observable. This inflates the denominators and deflates χ²/ndof (for example, Monash N_ch at 0.54). The authors acknowledge this, but 20k events is cheap for e+e-. 10^6 events per configuration would turn the χ² values into meaningful goodness-of-fit numbers. Please also state that each variant uses an independent seed (14/1014/2014). Correlated seeds would sharpen the variation tests.
4. **Data covariance.** Statistical and systematic uncertainties are added in quadrature as diagonal. ALEPH systematics are strongly bin-correlated, so the per-bin χ² is not a calibrated statistic. Please say this explicitly next to Table 1, not only in the methods section.
5. **Multiple testing.** BH is applied separately to each variant (8 tests each). Please state the family. Pooling all 16 tests does not change any conclusion: Y3 q ≈ 0.042, C ≈ 0.055.
6. **The total χ² is dominated by x_p** (46 bins). In the αs ranking, x_p alone contributes 58% of the total. Consider reporting event shapes and spectra separately.
7. **Provenance.** The record gives the framework commit as "unknown", with no remote. So the advertised `verify` step cannot fetch the framework source by commit, although the workflow code itself is bundled. The Zenodo DOI is still "[pending]". Please fix both before publication. The container images are pinned by digest. I could not confirm that they are publicly pullable.
8. **Reference.** Please check that the bibliographic citation ("Z. Phys. C 73 (1996) 11") matches the InspireHEP record 428072 behind the Rivet analysis.

**Recommendation: minor revision.** The numbers are correct and reproducible from the deposited material, and the conclusions are worded within what the evidence supports. The study is modest. Points 1–3 would substantially raise its value, and point 7 is needed for the reproducibility claim.

**What I did**
- I read the manuscript and the whole Zenodo record (spec, config, lock, history, provenance, inputs, workflow statistics code, generator driver, Dockerfiles, claims.yaml, summary, report, Figure 1).
- I verified MANIFEST.sha256 (all OK), the lock-file input hashes, the canonical spec hash, and the summary/report hashes in history.jsonl (all consistent).
- I independently recomputed all χ², totals, compatibility p-values and BH q-values (per variant and pooled) from the deposited data and prediction files, with my own numpy/scipy script. Every value matches.
- I checked the rendered settings.cmnd files against the stated variations, and checked the distribution means and multiplicities for physically sensible trends.
- I compared the MC and data uncertainty sizes bin by bin.
- I did not rerun the event generation (Docker images not pulled), and I did not check the ALEPH reference data against HEPData.