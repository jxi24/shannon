#!/bin/sh
# Generate parton-level events with MadGraph from the process card, in the madgraph image.
#   $1 events  $2 sqrt_s [GeV]  $3 mll_min  $4 mll_max  $5 lepton pT min  $6 lepton |eta| max
# The process directory lives in the container's /tmp and is thrown away; only the
# events and the cross section are kept.
set -e
work=/tmp/madgraph
ebeam=$(python3 -c "import sys; print(float(sys.argv[1]) / 2)" "$2")
{
  cat cards/drell_yan.mg5
  echo "output $work -f"
  echo "launch $work"
  echo "shower=OFF"
  echo "done"
  echo "set nevents $1"
  echo "set iseed $SHANNON_SEED"
  echo "set ebeam1 $ebeam"
  echo "set ebeam2 $ebeam"
  echo "set mmll $3"
  echo "set mmllmax $4"
  echo "set ptl $5"
  echo "set etal $6"
  echo "set use_syst False"
  echo "done"
} > /tmp/run.mg5
mg5_aMC /tmp/run.mg5
gunzip -c "$work/Events/run_01/unweighted_events.lhe.gz" > "$SHANNON_OUT/events.lhe"
python3 - "$work/Events/run_01/run_01_tag_1_banner.txt" "$SHANNON_OUT/xsec.json" <<'PY'
import json, re, sys
text = open(sys.argv[1]).read()
sigma = float(re.search(r"Integrated weight \(pb\)\s*:\s*([0-9.eE+-]+)", text).group(1))
json.dump({"sigma_pb": sigma, "generator": "MadGraph5_aMC@NLO LO"}, open(sys.argv[2], "w"), indent=1)
print("SHANNON sigma_pb", sigma)
PY
