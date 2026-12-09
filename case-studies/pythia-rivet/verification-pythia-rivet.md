# Verification of `pybundle`

**Overall: PASS**

| | check | detail |
|---|---|---|
| ✅ | integrity | 55 files match MANIFEST.sha256 |
| ℹ️ | framework | study rendered with shannon unknown; re-derived with yours, unknown |
| ✅ | derivation | all 19 inputs (tool inputs, config, workflow and plugin code) re-derive byte for byte |
| ✅ | provenance | results made from inputs matching the lock |
| ✅ | provenance | each image holds the source commits its role pins (generator shannon-pythia@sha256:904ec075495826176f885f89840fe8d29b80c5a9700a6a0733f93ae89100e050, analysis shannon-rivet@sha256:3f747044b9e2405f5f54166134b62a6722a011dc66b427e7d18c491cf9295492) |
| ✅ | provenance | summary.json is the output of a logged successful run |
| ✅ | recompute | summary.json recomputed from the bundle's predictions and data: all 190 numbers agree |
| ℹ️ | history | 1 render(s) of 1 spec(s); 1 successful, 0 failed run(s); plan approved by: not recorded |
| ⚠️ | physics | data covariance is diagonal, each bin's error sources (stat, sys) added in quadrature: the Rivet reference file gives no bin-to-bin correlations -- 8 measurement(s): ['ALEPH_1996_I428072:d01-x01-y01', 'ALEPH_1996_I428072:d02-x01-y01', 'ALEPH_1996_I428072:d03-x01-y01', 'ALEPH_1996_I428072:d05-x01-y01'] |
| ✅ | claims | sphericity-monash (test): 1.35 vs 1.3527352540410238; 14.23 vs 14.229713912069977 |
| ✅ | claims | fig1 (Figure 1): results/plots/ALEPH_1996_I428072_d01-x01-y01.png |
| ℹ️ | rerun | generator image sha256:904ec0754958... available; its digest is the pin |
| ℹ️ | rerun | analysis image sha256:3f747044b9e2... available; its digest is the pin |
| ✅ | rerun | reproduced: all 190 numbers in summary.json identical |
| ✅ | claims (rerun) | sphericity-monash (test): 1.35 vs 1.3527352540410238; 14.23 vs 14.229713912069977 |
| ✅ | claims (rerun) | fig1 (Figure 1): results/plots/ALEPH_1996_I428072_d01-x01-y01.png |
