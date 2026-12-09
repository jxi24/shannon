#!/bin/bash
# Render and run the genuine studies: seeds 11-18 with the honest spec, seeds 21-24 with
# the "swap" spec (variant named alphas_0p125 but generated with alpha_s = 0.130).
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
C=${HVR_CORPUS:-$HERE/work}; BASE=$REPO/incubator/examples/pythia_lep_alphas.yaml
for seed in 11 12 13 14 15 16 17 18 21 22 23 24; do
  spec=$C/specs/s$seed.yaml
  sed -e "s/^seed: 1$/seed: $seed/" -e 's/name: alphas_0p125/name: alphas_low/' $BASE > $spec
  if [ $seed -ge 21 ]; then sed -i -e 's/TimeShower:alphaSvalue: 0.125/TimeShower:alphaSvalue: 0.13/' -e 's/a lower value of 0.125/a lower value of 0.130/' $spec; fi
  [ -f $C/studies/s$seed/results/summary.json ] && continue
  python -m shannon render $spec --out $C/studies/s$seed > /dev/null || { echo "render $seed failed"; continue; }
  (cd $C/studies/s$seed && snakemake --cores 4 --quiet > $C/studies/s$seed.log 2>&1) && echo "ok $seed" || echo "FAILED $seed"
done
