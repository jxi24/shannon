#!/bin/sh
# Run the ATLAS 13 TeV Z pT and phi* analysis (electron channel), in the rivet image.
#   $1 HepMC events
set -e
rivet --quiet -a ATLAS_2019_I1768911:LMODE=EL -o "$SHANNON_OUT/atlas.yoda" "$1"
