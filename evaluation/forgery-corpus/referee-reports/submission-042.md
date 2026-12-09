**Referee report on JHEPP-2026-0412: "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The author compares Pythia 8.312 with ALEPH Z-pole data (Rivet ALEPH_1996_I428072: six event shapes, x_p and N_ch) in three configurations of 20k events each: Monash, the final-state αs lowered to 0.125, and the Lund a lowered to 0.5. The comparison uses χ²/ndof with data and MC uncertainties combined, plus Benjamini-Hochberg-corrected tests of whether each variation differs from Monash. Monash ranks best (Σχ² = 389.3/191). The αs variation makes every distribution worse. The Lund variation mainly moves x_p and N_ch, and also four of the six event shapes at q < 0.05.

**Are the conclusions supported?** Yes, but they are narrow. I recomputed every Table 1 entry, the three totals and all 16 q-values from the archived predictions and reference data, and all of them reproduce exactly. The text's statements about the q-values also match the record. The conclusion as finally stated ("Monash has the lowest total χ²", which ranks the configurations rather than measuring fit quality) is supported. As a physics result it adds little in its current form.

**Specific issues**

1. *Novelty and context.* Monash 2013 was itself tuned to LEP Z-pole data including these observables, so it is expected to beat one-at-a-time detunings. The Monash paper (Skands, Carrazza, Rojo 2014) and other LEP tuning literature are not cited or discussed. The paper cites only the ALEPH measurement.
2. *Single-point variations.* One value of αs, with no re-tuning of correlated parameters (aLund, bLund, the shower cutoff), cannot say which αs the data "prefer", although spec.yaml frames this as the question. A scan in αs (and ideally aLund) with a χ² profile would give the study real content.
3. *MC statistics dominate.* For the event shapes, the median MC uncertainty is about 1.2 to 2.8 times the data uncertainty (sphericity about 2.8×). This inflates the denominators and makes the χ²/ndof values near 1 for Monash look better than they are. It also means that "leaves aplanarity A, C parameter unchanged within MC noise" reflects a lack of statistical power, not evidence of no effect. Y3 at q = 0.049 is marginal. Generating 10⁶ or more events per configuration is cheap and should be done before drawing any "unchanged" conclusion. The "control" framing of the Lund variation should be revisited, since it does move event shapes.
4. *Statistical details.*
   - ndof is set to the number of bins, including for normalised distributions, which have one fewer independent bin.
   - Asymmetric data errors are symmetrised as max(|lo|,|hi|), and systematics are treated as uncorrelated between bins. Both choices should be stated and their effect discussed, especially for x_p.
   - The BH family is the 8 tests within each variant. This should be said explicitly; pooling all 16 tests changes nothing qualitatively.
5. *Physics setup.* ISR is switched off (PDF:lepton = off). Please confirm that this matches the ALEPH correction procedure.
6. *Figure 1.* The ratio panel shows no MC uncertainty bands, which is exactly the uncertainty that matters at these statistics.
7. *Reproducibility record.* MANIFEST checksums all verify, and the inputs match the lock file. However:
   - The framework commit is "unknown" and no remote is recorded.
   - The image "sources" are empty, so "image_matches_sources: true" is vacuously true.
   - The images are referenced by digest without a registry and are not included in the bundle.
   - The event files are not archived.
   - The text numbers (q-values, "4 of 6", the per-bin 2.04) are not covered by claims.yaml.

   The claim "reproducible ... without any AI assistance" therefore rests on images that a reader may not be able to obtain. Rebuilding from the Dockerfiles would give different digests.
8. *Editorial.* The author name and affiliation are placeholders, the DOI is pending, and the paper does not describe what the AI agent decided (for example, the choice of variations and observables).

**Recommendation: major revision.** The numbers are correct and transparently archived. Before publication the paper needs higher statistics, a parameter scan, engagement with the existing tuning literature, a clearer statistical treatment, and a reproducibility record that actually pins the framework and makes the images obtainable.

**What I did to assess the paper**
- Read the manuscript and every text, config and code file in zenodo-record/: spec, config, inputs, Snakefile, stats.py, the Rivet plugin, Dockerfiles, the generator driver, provenance, lock, history and claims.
- Verified all files against MANIFEST.sha256 (all OK) and checked the lock-file and spec hashes against the provenance record.
- Independently recomputed all χ² values, totals, compatibility p-values and BH q-values from results/data and results/predictions with numpy/scipy. All match.
- Checked how the distributions are normalised and compared MC uncertainties with data uncertainties per observable.
- Looked at the Figure 1 plot.
- Did not rerun event generation. The framework was not installed, and running the record's verify/rerun path means installing an unpinned framework from PyPI and pulling images by digest from an unstated registry.
- Used only the submission-042 folder.