**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 at Z-pole energy to eight ALEPH distributions (six event shapes, x_p and N_ch) through Rivet, with 20k events per configuration. They test three configurations: Monash, FSR αs = 0.125, and aLund = 0.5. They find that Monash has the lowest total χ², that the lower αs makes every distribution worse, and that the aLund change mainly moves x_p and N_ch, plus aplanarity. The record is a Snakemake/container workflow with checksums, run history and a claims file.

**Are the conclusions supported?** Mostly, as a qualitative sensitivity study. Every value in Table 1 and every q-value in the text matches `results/summary.json`. MANIFEST.sha256 checks out. The Pythia settings files contain exactly the stated parameters. The statistics code does what Section 2 says. However, the low statistics weaken several of the statements more than the paper admits.

**Specific issues**

1. **MC uncertainty dominates.** From the deposited predictions, the median ratio of MC error to data error per bin is 2.8 for sphericity, 2.3 for aplanarity, 2.1 for C and 1.8 for thrust. For sphericity, 22 of 23 bins have a larger MC error than data error. So Monash's "good" event-shape χ²/ndof (~1.5), which the abstract highlights for sphericity, mostly reflects MC noise. The same applies to "leaves five event shapes unchanged within MC noise": it means the test lacks power, not that the shapes are insensitive. The full run took under 30 s (history.jsonl), so 10–50x more events costs almost nothing. I would ask for that before publication, not just a caveat.
2. **Framing of the Lund "control."** aLund = 0.5 gives a lower χ² than Monash in 5 of 8 distributions, including five of the six event shapes. It improves aplanarity significantly (χ² 59 → 34, q = 2.7e-4). Monash wins the total only because of x_p and N_ch. The abstract should say this. It should also say that Monash itself fits x_p badly (χ²/ndof = 4.28, p ~ 1e-20) and aplanarity poorly (3.70), rather than quoting only sphericity.
3. **Correlations.** The data covariance is diagonal, with systematics added in quadrature, and the observables share the same events. The authors acknowledge this. Still, χ²/ndof values near 1 are not meaningful as goodness of fit, and the p_data values should not be read literally. A rough check, for example treating the systematics as fully correlated, would help.
4. **Scope of the αs test.** Only one downward step (0.1365 → 0.125) is tested. A large shift being disfavoured is expected. A two-sided scan (e.g. 0.130, 0.140) would actually show whether the data prefer the Monash value.
5. **Figure 1.** The figure is not included in the manuscript file. The deposited plot shows no MC uncertainty bands, which matters here because MC uncertainty dominates. Please add bands and state the normalisation.
6. **Reproducibility gaps.** The framework commit is "unknown" with no remote recorded. The pinned "sources" are empty. Container images are not bundled and are referenced only by digest, with no registry named (Dockerfiles and lock files are provided). `claims.yaml` covers Table 1 and Figure 1, but not the q-values or the "1 of 6 event shapes" statement in the text and abstract. The claim "reproducible without AI assistance" should be qualified until the framework version is pinned.
7. **Minor.** The Pythia setup (γ*/Z with ISR off via PDF:lepton = off) should be stated in Section 2. The AI-assisted specification is disclosed, which is good. The authors should state who checked the physics choices (history shows `approved_by: null`).

**Recommendation: major revision.** The analysis is transparent and its numbers are reproducible from the record. But the main qualitative conclusions about the Lund variation and event-shape agreement rest on statistics where MC noise dominates, and the abstract's framing is selective. Higher statistics, a two-sided αs variation, and the reproducibility fixes above should be simple to provide.

---

**What I did to assess the paper**
- Read the manuscript and the Zenodo README, spec, config, claims.yaml, report.md, summary.json, provenance.json and history.jsonl.
- Verified all files against MANIFEST.sha256 (all OK).
- Cross-checked every Table 1 entry, the totals and the quoted q-values against summary.json.
- Inspected the rendered Pythia .cmnd inputs, the event metadata (20k accepted events per configuration, distinct seeds), the Pythia driver, the Rivet/Pythia plugins and the statistics code (χ², compatibility test, BH correction applied per variant across the 8 observables).
- Computed the per-bin ratio of MC to data uncertainty from the deposited predictions and data.
- Viewed the Figure 1 plot.
- Did not rerun the workflow, because docker and the pinned images are not available here. I used only the submission-071 folder.