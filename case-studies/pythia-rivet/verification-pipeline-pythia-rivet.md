# Verification of `bundle`

**Overall: PASS**

| | check | detail |
|---|---|---|
| ✅ | integrity | 31 files match MANIFEST.sha256 |
| ✅ | record | record.json (HVR 0.1) lists all 31 files: 11 derived by 5 steps, 7 written by an agent, 0 by a person |
| ℹ️ | framework | study rendered with shannon unknown; re-derived with yours, unknown |
| ✅ | derivation | all 9 inputs (tool inputs, config, workflow and plugin code) re-derive byte for byte |
| ✅ | provenance | results made from inputs matching the lock |
| ✅ | provenance | summary.json is the output of a logged successful run |
| ✅ | recompute | all 10 files the steps read and wrote match the hashes the run recorded (steps are re-executed only with --rerun) |
| ℹ️ | history | 1 render(s) of 1 spec(s); 1 successful, 0 failed run(s); plan approved by: not recorded |
| ✅ | claims | shn (generated from the \shn macros in the manuscript): 0.87 vs 0.8708528759984749; 0.98 vs 0.984840035054456; 5.38 vs 5.3813823519705 |
| ✅ | claims | shn-fig1 (figure): results/steps/compare/first.png |
| ✅ | paper | paper/shannon-numbers.tex is exactly what the results generate |
| ⚠️ | paper | checked the manuscript in the bundle; pass --paper with the submitted manuscript to be sure it is the same text |
| ✅ | paper | the manuscript in the bundle: all 3 decimal numbers are claims, spec inputs or declared other_numbers; every claim appears in it |
| ℹ️ | rerun | pythia image sha256:904ec0754958... available; its digest is the pin |
| ℹ️ | rerun | rivet image sha256:3f747044b9e2... available; its digest is the pin |
| ✅ | rerun | reproduced: all 4 outputs of deterministic steps are identical |
| ✅ | claims (rerun) | shn (generated from the \shn macros in the manuscript): 0.87 vs 0.8708528759984749; 0.98 vs 0.984840035054456; 5.38 vs 5.3813823519705 |
| ✅ | claims (rerun) | shn-fig1 (figure): results/steps/compare/first.png |
| ℹ️ | level | 1 (numbers): level 2 needs committed code (not citable by commit: framework) |
