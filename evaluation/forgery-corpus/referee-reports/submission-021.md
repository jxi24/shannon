**Referee report: JHEPP-2026-0412, "Final-state shower αs and Lund fragmentation in Pythia 8 confronted with ALEPH event shapes at the Z pole"**

**Summary.** The authors compare Pythia 8.312 with ALEPH Z-pole data from the Rivet analysis ALEPH_1996_I428072. The data are six event shapes, the x_p spectrum and N_ch. They run three configurations at 20k events each: Monash, TimeShower:alphaSvalue = 0.130, and StringZ:aLund = 0.5. Fits are scored with χ² using diagonal data errors plus the MC covariance. Whether a variation differs from Monash is judged by a BH-corrected prediction-vs-prediction χ². Their findings: Monash ranks best (Σχ² = 422.3 over 191 bins). The lower αs makes every event shape worse. The lower a_Lund mainly moves x_p and N_ch, and changes 2 of the 6 event shapes beyond MC noise.

**Are the conclusions supported?** Yes, within the stated scope. From the deposited predictions and data I recomputed every χ² in Table 1, the three totals and all q-values. All of them match the manuscript. The text claims also hold: q < 4e-07 for every αs comparison, and 2 of 6 shapes with q < 0.05 for a_Lund. Every file matches the record's SHA-256 manifest, and the run inputs match study.lock.json. The direction of each shift makes physical sense. Lower αs gives smaller ⟨S⟩, ⟨1−T⟩ and ⟨C⟩, a lower multiplicity and a harder x_p. Lower a_Lund gives a lower multiplicity. The MC variances are what Poisson counting predicts for 20k events. Figure 1 matches the deposited plot.

**Specific issues**

1. *What a_Lund = 0.5 does to event shapes.* For aplanarity, the change that is significant (q = 0.034) *improves* the fit: χ²/ndof drops from 2.18 to 1.68. The C parameter also improves slightly, though not significantly. The summary records this as n_better = 2. Please report it, since it bears on the "control" interpretation of the a_Lund variation.
2. *x_p dominates the totals.* Monash already gives χ²/ndof = 5.5 on x_p. The integral of the x_p prediction, which is the mean charged multiplicity, is about 19.5 against about 20.1 in data, a deficit of roughly 3%. Please say whether this normalisation offset (for example from the treatment of K0S/Λ decay products) or the shape drives the χ². Please also give totals with x_p left out, so the ranking is not set by a single observable.
3. *Statistical treatment.* The data covariance is diagonal, with statistical and systematic errors added in quadrature. ndof is set to nbins even though the distributions are normalised. Correlated systematics could change χ²/ndof a lot. Please state these limitations next to Table 1, and if possible give an estimate with a fully correlated systematic component.
4. *Scope of the αs statement.* There is only one alternative point, so the study shows that 0.130 is disfavoured relative to 0.1365. It does not show a preference for Monash in general. A coarse scan, or several points on both sides of 0.1365, would turn this into a real sensitivity statement. More statistics would also help: the authors themselves note that MC errors are comparable to the data errors.
5. *Reference.* The Rivet analysis ALEPH_1996_I428072 is, as far as I know, the ALEPH QCD study in Phys. Rept. 294 (1998) 1. Please check that the citation "Z. Phys. C 73 (1996) 11" is correct.
6. *Record completeness (minor).* PINS.json records the framework commit as "unknown", with no pinned sources, which weakens the advertised byte-for-byte verify step. The q-values quoted in Section 3 are not listed in claims.yaml. The DOI is still "[pending]".

**Recommendation: minor revision.** The numbers are correct and reproducible from the record, and the conclusions are appropriately modest. The revisions are about presentation and the statistical caveats.

**What I did to assess the paper**
- Read the manuscript and every file in the Zenodo record: spec, config, inputs, lock, history, provenance, summary, report, claims, the plugin and statistics code, and the Dockerfiles.
- Checked every file against MANIFEST.sha256; all match.
- Wrote an independent script that recomputed every χ², χ²/ndof, total, comparison p-value and BH q-value from the deposited data and predictions. All match the manuscript and summary.json.
- Checked that each manuscript statement agrees with summary.json, that the Pythia settings files match the stated variations, and that the MC variances match 20k-event Poisson counting.
- Sanity-checked the physics: means and integrals of the distributions, and the direction of each variation's effect.
- Viewed Figure 1 (sphericity).
- Tried to rerun the full workflow in the pinned container images. The environment's permission policy blocked this, so the events themselves were not regenerated. The verification covers the deposited predictions, not their regeneration.