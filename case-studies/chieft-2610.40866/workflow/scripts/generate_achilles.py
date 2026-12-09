"""Achilles events for one experiment of paper/nuclear/analyses.yml, through the
repository's run_nuclear.py `generate`, with this workflow's param card, event count
and seed.

    generate_achilles.py <experiment name as in analyses.yml>

Writes, under results/steps/<step>/: card.yml (the run card as given to run_nuclear),
work/events/<experiment>.hepmc.gz (scratch), work/runs/<experiment>/run.yml and
achilles.log. run_nuclear also leaves symlinks (data, flux, FormFactors.yml) and a copy
of the param card in the run directory; those are not declared outputs.
"""
import os
import sys
import tempfile

import yaml

from common import CARD, out, params, seed, use_repo_paper_code

use_repo_paper_code("nuclear")
import run_nuclear as rn  # noqa: E402

name = sys.argv[1]
p = params()
cfg = yaml.safe_load(open(os.path.join(rn.HERE, "analyses.yml")))
exp = next(e for e in cfg["experiments"] if e["name"] == name)

card = yaml.load(open(os.path.join(rn.HERE, exp["card"])), Loader=rn._Loader)
# The paper says the cascade uses "either the cylinder or Gaussian" probability model;
# the cards say which. Refuse to run if a card disagrees with the parameter table.
if card["Cascade"]["Probability"] != p["rx_cascade_probability"]:
    raise SystemExit(f"{exp['card']}: Cascade Probability {card['Cascade']['Probability']} "
                     f"!= rx_cascade_probability {p['rx_cascade_probability']}")
beam_param = f"beam_energy_{name}_MeV"
if beam_param in p:              # electron runs: the beam energy comes from the manifest
    card["Beams"][0]["Beam"]["Beam Params"]["Energy"] = p[beam_param]
card["Main"]["NEvents"] = p["n_events_per_experiment"]
with open(out("card.yml"), "w") as fh:
    yaml.dump(card, fh, Dumper=rn._Dumper, sort_keys=False)
exp = dict(exp, card=os.path.abspath(out("card.yml")))

# run_nuclear copies <REPO>/param_card.dat into the run directory: point REPO at a
# directory whose param_card.dat is this workflow's derived card.
cardrepo = tempfile.mkdtemp()
os.symlink(CARD, os.path.join(cardrepo, "param_card.dat"))
rn.REPO = cardrepo
rn.WORK = os.path.abspath(out("work"))
# TODO(unknown): ACHILLES_BUILD, the Achilles build (bin/achilles and data/) inside the
# `achilles` image, Achilles sherpa3-0 at ff313b48 linked to Sherpa 1cd6f079f with the
# ChiEFT model library installed. The image does not exist; it must set this variable.
if "ACHILLES_BUILD" not in os.environ:
    raise SystemExit("ACHILLES_BUILD is not set (see the TODO in this script)")
if not rn.generate(exp, p["n_events_per_experiment"], seed()):
    raise SystemExit(f"Achilles failed for {name}; see work/runs/{name}/achilles.log")
