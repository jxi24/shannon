**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors generate 20,000 e+e- → Z → hadrons events with Pythia 8.312 for three configurations: Monash 2013, TimeShower:alphaSvalue lowered to 0.125, and StringZ:aLund lowered to 0.5. They compare each to eight ALEPH distributions using Rivet ALEPH_1996_I428072. Monash has the lowest total χ² (422.3 over 191 bins). The lower αs worsens every distribution. The Lund change moves x_p and N_ch, plus two of the six event shapes, beyond MC noise. The paper calls itself a sensitivity study, not a tune. An AI agent wrote the study specification, and a deterministic workflow (Shannon) produced the results.

**Are the conclusions supported?** Mostly. I recomputed every χ²/ndof in Table 1 and all three totals from the archived predictions and data, and they match exactly. Two main conclusions follow from the evidence: Monash ranks first, and αs = 0.125 is disfavoured. The claim that the Lund variation "leaves S, Y3, M_h²/s, C unchanged within MC noise" is not supported (point 2).

**Specific issues**

1. **MC statistics dominate.** In the archived covariances, the median MC uncertainty is 1.1–2.9 times the data uncertainty for the event shapes (about 2.7× for sphericity, 2.3× for aplanarity, 2.0× for C). The exception is N_ch, at about 0.24×. So the χ² values for the event shapes mostly measure MC noise. Monash's χ²/ndof of about 1 there partly reflects inflated denominators. The ratio panel of Fig. 1 shows bin-to-bin MC fluctuations of 10–20% in the tail. Z-pole generation is cheap, so the authors should rerun with at least 10^6 events per configuration. The Conclusions admit the problem, but the abstract presents χ²/ndof values (for example 1.33) without this caveat.

2. **A non-significant difference does not show "no change".** For sphericity under the Lund variation, χ² against data rises from 30.6 to 48.2, yet q = 0.37. With MC errors this large, the compatibility test has little power. Either rephrase the claim as "not resolved at these statistics" or settle it with more events.

3. **The αs variation is one large, one-sided step (0.1365 → 0.125).** Monash was tuned to these LEP data, so the result is expected. Without an upward variation or a scan, the paper cannot say where the data's preferred value lies. Please add at least one higher value, or state the limited scope plainly.

4. **The x_p result is not discussed.** Monash gives χ²/ndof = 5.5 for x_p, with a 10–20% excess above x_p ≈ 0.5. The data covariance is diagonal, with statistical and systematic errors added in quadrature. Correlated normalisation and systematic uncertainties are therefore treated as uncorrelated, which can distort χ² for x_p and N_ch in either direction. Please discuss this and test how sensitive the conclusions are to it.

5. **Reproducibility record.**
   - The archive is internally consistent: checksums, lock file, input hashes and the run record's summary and report hashes all match.
   - The framework commit is recorded as "unknown", with no remote, and the source pins are empty. The claim "reproducible without any AI assistance" therefore rests on an unpinned shannon-hep version. Please pin it.
   - The file timestamps show predictions and summary.json written about a minute before the only logged "render" event. Please explain this, or make sure the run history records the run that actually produced the results.
   - claims.yaml covers only Table 1. The abstract's 2.21 and 2.22–7.37, and the q-values in the text, are not tracked.
   - The DOI is still pending.

6. **Minor.**
   - State and justify PDF:lepton = off (no ISR) against how the ALEPH data were corrected.
   - Add MC uncertainty bands to the figure ratio panels.
   - Give Figure 1 a proper caption.
   - "q < 4e-07" is a loose bound; the largest q is 4.3e-08.

**Recommendation: major revision.** The analysis is correct as computed and the record is unusually transparent. However, the statistical power is too low for the event-shape statements, and the Lund "unchanged" claim needs higher statistics or rewording.

---

**What I did to assess the paper**
- Read the manuscript and every metadata, spec, config, input, provenance, history and report file in the Zenodo record.
- Checked all 55 entries in MANIFEST.sha256 (all OK), and checked the run record's summary/report hashes against the files.
- Independently recomputed all χ²/ndof values and totals from the predictions and data JSON (numpy pinv, data plus MC covariance). All matched.
- Computed the ratio of MC to data uncertainty for each observable.
- Reviewed stats.py (χ², compatibility test, Benjamini-Hochberg), the Pythia and Rivet plugins, the Dockerfiles and the generated .cmnd inputs.
- Inspected the Fig. 1 (sphericity) and x_p plots.
- Did not rerun event generation (no Docker run attempted). Used only the submission-081 folder.