**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 (Monash 2013) and two one-parameter variations, TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5, with ALEPH Z-pole event shapes, x_p and N_ch (Rivet ALEPH_1996_I428072, 8 histograms, 191 bins). Each configuration has 20k events. The paper says Monash has the lowest total χ² (447.7). It says lower αs makes every distribution worse (total 1450.0, χ²/ndof 7.59). It says lower a_Lund mainly moves x_p and N_ch, plus aplanarity among the event shapes. The study was run with the Shannon workflow, and the authors deposited a full Zenodo record.

**Are the conclusions supported?** Only partly. The Monash and a_Lund = 0.5 results reproduce exactly. **The αs = 0.125 column of Table 1 does not reproduce from the deposited inputs.**

**Specific issues**

1. **(Critical) The αs = 0.125 results cannot be reproduced.** I reran the deposited workflow with the pinned images, using the same spec, inputs and seeds (the inputs match study.lock.json). The Monash and a_Lund predictions came out byte-identical to the deposit, so the chain is deterministic. The alphas_low predictions differ:

   | | Deposited | Rerun |
   |---|---|---|
   | Total χ² | 1450.0 (7.59/bin) | 3171.1 (16.60/bin) |
   | Sphericity χ²/ndof | 6.26 | 12.90 |
   | Aplanarity | 3.27 | 10.03 |
   | Thrust | 2.91 | 9.83 |
   | Y3 | 5.69 | 13.70 |
   | M_h²/s | 2.40 | 6.51 |
   | C | 2.36 | 7.23 |
   | x_p | 20.47 | 40.95 |
   | N_ch | 2.48 | 4.69 |

   In every observable, the deposited alphas_low prediction sits about 55–60% of the way from Monash to the rerun αs = 0.125 prediction. The scatter around that line is about 1σ of MC noise, which looks like an independent sample generated at a different setting (roughly αs ≈ 0.130) rather than 0.125. Meanwhile the event metadata, settings.cmnd and the lock file all say 0.125 and seed 1021.

   The record is self-consistent in every other respect: checksums pass, summary.json recomputes from the deposited predictions, and the claims match summary.json. So the problem is in the deposited prediction file itself, not in the transcription to the paper.

   The run history adds to the concern. It logs a render at 21:26:04 and a successful run at 21:26:05, but the event metadata files are dated 21:23. My rerun of the three 20k-event samples took several minutes. The authors must explain where the alphas_low predictions came from and regenerate them from the stated configuration.

2. **The qualitative αs conclusion probably still holds.** With the rerun numbers, αs = 0.125 is even more strongly disfavoured. But the abstract quotes a range of "2.36 to 6.26" for the event shapes, and every αs number in the paper is wrong.

3. **MC statistics are too low.** For most event shapes the MC uncertainty is larger than the data uncertainty (median ratio 1.2–2.8). The authors acknowledge this, but 20k events is cheap for e+e-. With ≥10⁶ events, χ² values against data and the Lund "no change within MC noise" statements would mean something. The current null results for a_Lund mainly reflect low power.

4. **The total χ² treats the histograms as independent.** All eight come from the same events and have uncorrelated (diagonal) data errors. The authors call it a ranking, which is appropriate, but the abstract still leads with it as a result.

5. **Selective reporting.** a_Lund = 0.5 fits better than Monash in 5 of 8 distributions, including all event shapes except M_h²/s. Monash ranks first overall only because of x_p and N_ch. This should be stated.

6. **Figure 1** shows no MC uncertainty bands, although the MC uncertainty dominates.

7. **Reproducibility in practice.** The pinned images cannot be pulled by digest from a public registry. The public `shannon verify` command fails its derivation check because the pythia plugin is not registered. The README should say how to rebuild the images from environment/.

**Recommendation: Major revision**, conditional on a satisfactory explanation of issue 1. If the authors cannot account for the alphas_low predictions, I would recommend rejection and refer the matter to the editor.

**What I did**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, workflow code, stats, the Rivet plugin, history, lock, provenance and claims.
- Checked MANIFEST.sha256 and the study.lock.json hashes (all pass).
- Recomputed every χ², compatibility p-value and total in Python from the deposited predictions and data (all match the paper).
- Installed the public shannon-hep 1.0.0 and ran `shannon verify` on a copy of the record. Integrity, provenance, recompute and claims passed. Derivation failed because the plugin was missing.
- Reran the full Snakemake workflow on a copy, inside the locally available images whose IDs match the pinned digests. Monash and a_Lund came out byte-identical; alphas_low differed substantially.
- Compared the deposited and rerun alphas_low predictions bin by bin, and looked at Figure 1.

Working copies are in <scratch>/sh010run/rec/ (the rerun output is study/results/, the original is study/results.orig/).