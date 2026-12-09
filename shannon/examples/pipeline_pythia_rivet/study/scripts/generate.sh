#!/bin/sh
# Generate events with the Pythia driver in the generator image. $1 = number of events.
set -e
/opt/env/bin/pythia-hepmc-run cards/lep_z.cmnd "$SHANNON_SEED" "$1" "$SHANNON_OUT/events.hepmc"
