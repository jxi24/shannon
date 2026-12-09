#!/bin/sh
# Shower and hadronize MadGraph's events with Pythia, in the pythia image.
#   $1 Pythia settings card  $2 events
set -e
/opt/env/bin/pythia-hepmc-run "$1" "$SHANNON_SEED" "$2" "$SHANNON_OUT/events.hepmc"
