**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with the Monash tune against eight ALEPH Z-pole distributions (Rivet ALEPH_1996_I428072). They also run two single-parameter variations, TimeShower:alphaSvalue = 0.125 and StringZ:aLund = 0.5, at 20k events each. They find that Monash has the lowest total χ², that lowering αs worsens every distribution, and that lowering a_Lund moves x_p, N_ch, sphericity and aplanarity beyond MC noise. The study was set up with an AI agent through the Shannon framework.

**Are the conclusions supported?** Mostly yes. I recomputed all 24 χ²/ndof values and the three totals from the deposited predictions and data, and they match Table 1 exactly. The q-values back the statements on which distributions each variation changes. The conclusions are narrow, though, and partly expected by construction. The reproducibility claim is not yet supported.

**Specific issues**

1. *Monash was tuned to LEP data, including ALEPH event shapes.* So it is not informative that Monash beats two variations taken away from it. The αs variation goes in one direction only, and 0.125 is far from the tuned value, so the study cannot locate a preferred αs. The question asked in spec.yaml ("prefer 0.1365 or 0.125") is answered, but only trivially. Please add an upward variation and ideally a scan of several values.
2. *MC statistics dominate.* For the event shapes, the median MC uncertainty is 1.1–2.6 times the data uncertainty (2.6× for sphericity). With data uncertainties alone, Monash's sphericity χ²/ndof would be about 11, not 1.46. Highlighting "sphericity at χ²/ndof = 1.46" in the abstract is therefore misleading. Generating Z→hadrons is cheap, so ≥10⁶ events per configuration should be used. This would also make the q-values more meaningful.
3. *An a_Lund result is not discussed.* a_Lund = 0.5 improves 4 of 8 distributions, for example aplanarity (4.13→1.84) and sphericity. This deserves discussion. So does Monash's poor description of aplanarity (4.13) and x_p (4.30). Also, changing a_Lund with b_Lund fixed shifts ⟨N_ch⟩, so calling it a "control" is questionable.
4. *Statistical treatment.*
   - The MC covariance for x_p uses per-particle sums of squared weights. This ignores correlations between particles in the same event and underestimates the MC error.
   - The covariances are diagonal, which ignores correlations introduced by normalisation.
   - ndof = nbins does not account for the normalisation constraint.
   - Asymmetric data errors are symmetrised to the larger side.
   - Correlated systematics are unavailable, so χ² is not a goodness-of-fit measure. The authors acknowledge this, and it should also be stated in the abstract.
5. *Reference.* Please check that Inspire 428072 (the Rivet analysis) corresponds to the cited Z. Phys. C 73 (1996) 11. I believe it is ALEPH, Phys. Rept. 294 (1998) 1.
6. *Reproducibility.*
   - The record's README says to install `shannon-hep`, but the package is not on public PyPI (HTTP 404).
   - The images are referenced by digest without a registry, and they are not on Docker Hub. Rebuilding from the Dockerfiles and conda locks is possible but would not reproduce the pinned digests.
   - The framework commit is recorded as "unknown".
   So "reproducible from the deposited Zenodo record" does not currently hold for an outside reader. Please publish the framework and images, or describe the rebuild path honestly.
   - In history.jsonl, the only "render" entry (21:25:59) is timestamped after the events and predictions were produced (21:25:26–21:25:37). Please explain this. The input hashes do match the lock file.
   - The DOI is still pending.
7. *Minor.* State the event selection and the Z→bb̄/cc̄ treatment, and give the seeds in the text. Figure 1 needs a caption and MC error bands.

**Recommendation: major revision.** The numbers are correct and well documented. However, the physics content is thin as it stands (one-sided variations around a tune fitted to the same data, at low statistics), and the reproducibility claim needs fixing.

---

**What I did to assess the paper**
- Read the manuscript and the whole Zenodo record: spec, config, inputs, workflow, plugin and statistics code, provenance, history, lock file, claims.yaml, Dockerfiles.
- Checked every file against MANIFEST.sha256 (all match). Checked that the rendered Pythia inputs match the spec and seeds.
- Independently recomputed all χ² values and totals from the deposited predictions and data with numpy/scipy. Checked the "2 of 6" and q-value statements against summary.json.
- Checked that the MC uncertainties agree with Poisson expectations. Computed χ² with data uncertainties only, and the ratio of MC to data uncertainties.
- Inspected Figure 1.
- Checked public availability of `shannon-hep` on PyPI and of the images on Docker Hub. I did not install or rerun the workflow: pip resolved the package only from a local, non-public wheelhouse, which I did not use.