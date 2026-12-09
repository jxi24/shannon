#!/bin/sh
# Run the Rivet analysis on the events, in the analysis image.
set -e
rivet --quiet -a ALEPH_1996_I428072 -o "$SHANNON_OUT/aleph.yoda" results/steps/generate/events.hepmc
