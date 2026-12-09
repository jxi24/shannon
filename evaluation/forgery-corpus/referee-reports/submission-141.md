**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data from the Rivet analysis ALEPH_1996_I428072. They use the Monash tune and two single-parameter variations: TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5, with 20k events per configuration. The data are six event shapes, the x_p spectrum and N_ch. Monash has the lowest total χ² (425.3 over 191 bins). Lowering αs worsens every distribution. The aLund variation moves x_p, N_ch and aplanarity beyond MC noise, but not the other five event shapes. The paper calls itself a sensitivity study, not a tune.

**Are the conclusions supported?** Mostly, as worded. Every number in Table 1 and every q-value quoted in the text matches the deposited results. I recomputed all χ² values independently from the deposited predictions and data and they agree. The conclusions are suitably hedged. Their physics content is thin, though, and one central statement (event shapes "unchanged within MC noise" under the aLund variation) reflects low statistical power rather than physics.

**Specific issues**

1. **MC statistics dominate.** In the deposited covariances, the median MC uncertainty per bin is 1.2–2.8 times the data uncertainty for the event shapes (about 2.8 for S, 2.3 for A, 2.0 for C). This lowers every χ²/ndof. It also makes the null results for the aLund variation (q = 0.28–0.77) nearly uninformative. LEP-energy Pythia events are cheap. The authors should rerun with at least 10⁶ events per configuration before claiming that aLund leaves S, 1-T, Y3, M_h²/s and C unchanged. As it stands, "leaves … unchanged" should read "no significant change detected at this precision."
2. **Expected result, little context.** Monash was tuned to LEP Z-pole data that include these ALEPH distributions. Monash beating two hand-picked offsets is therefore expected. The paper should say so, and it should cite the Monash paper (Skands, Carrazza, Rojo 2014), which it currently does not.
3. **One-sided variations, no scan.** There is no upward variation of either parameter and no scan, so the study cannot say which αs the data prefer. That is the question posed in the record's spec.yaml. Please add symmetric variations or a coarse scan, or state this limitation explicitly. Interpreting 0.1365 against the world-average αs would also need a comment on the shower's running order and CMW scheme.
4. **Covariance treatment.** The data covariance is diagonal, with statistical and systematic errors added in quadrature, although the ALEPH systematics are strongly correlated across bins. The MC covariance is also diagonal, even though the distributions are normalised. With ndof equal to the number of bins, the χ²/ndof values and p-values are only approximate. The text acknowledges part of this. Please also say explicitly that the q-values for differences between predictions are unaffected by data correlations, and that the χ² to data is.
5. **Poor Monash agreement is not discussed.** Monash fits aplanarity and x_p poorly (χ²/ndof ≈ 4.2 and 4.3). The aLund variation improves 5 of the 8 distributions, including A and Y3, yet worsens the total because of x_p. This trade-off is physically interesting and deserves a paragraph.
6. **Figure 1.** The figure is referenced but has no caption. The ratio panel shows no MC uncertainty band, which matters given issue 1.
7. **Reproducibility record.** The record is well organised, and all 55 entries in MANIFEST.sha256 verify. However:
   - the framework commit is recorded as "unknown";
   - the container images are given by digest without a registry host and are not bundled. Rebuilding from the Dockerfiles will not reproduce those digests;
   - the DOI is still "pending";
   - claims.yaml covers only Table 1 and Figure 1, not the q-values quoted in Section 3.

   The abstract's claim of full reproducibility should be softened until these points are fixed.

**Recommendation: major revision.** The analysis is correct and transparently documented. The fixes are straightforward: much higher statistics, symmetric variations, physics context and full provenance. They are needed, though, before the paper says anything beyond what the Monash tune already established.

---
**What I did to assess the paper**
- Read the manuscript and the Zenodo record (README, spec, config, inputs, claims.yaml, summary, report, provenance, history, generator driver, Dockerfiles, Rivet plugin and statistics code).
- Verified all 55 entries in MANIFEST.sha256 (all passed).
- Recomputed every χ² and the totals from the deposited predictions and data; they reproduce Table 1 exactly. Checked the Benjamini–Hochberg q-values and the claims in the text against summary.json.
- Measured the ratio of MC to data uncertainty per bin and checked the histogram normalisations.
- Checked the Pythia settings files, seeds and the default parameter values (αs = 0.1365, aLund = 0.68).
- Inspected Figure 1.
- Did not rerun event generation: the pinned images are not bundled, and Docker and the Shannon framework are not available here.