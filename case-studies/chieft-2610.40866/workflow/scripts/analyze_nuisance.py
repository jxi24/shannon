"""NUISANCE binning of one experiment's events, nominal and with the running-width
weights, through the repository's run_nuclear.py `analyze` (inside the `nuisance`
image, so without its --docker indirection).

    analyze_nuisance.py <experiment name as in analyses.yml> <generate step name>

Writes one <sample>.json per NUISANCE sample of the experiment (":" becomes "_").
Normalisation choices the repository keeps in analyses.yml that change a prediction or
the data are taken from the parameter table: nucleons per CH target, the MicroBooNE
NCpi0 divisor, and the factor applied to NUISANCE's MiniBooNE CC1pi+ dsigma/dQ2 table.
"""
import os
import sys

import yaml

from common import out, params, use_repo_paper_code

use_repo_paper_code("nuclear")
import run_nuclear as rn  # noqa: E402

name, gen_step = sys.argv[1], sys.argv[2]
p = params()
cfg = yaml.safe_load(open(os.path.join(rn.HERE, "analyses.yml")))
exp = next(e for e in cfg["experiments"] if e["name"] == name)
cfg["running_width"] = {k: os.path.abspath(f"results/steps/tables_{k}/running_width_{k}.csv")
                        for k in ("cc", "nc", "electron")}
if exp.get("data_per") == "nucleon":
    exp["target_nucleons"] = (p["uboone_ncpi0_divisor"] if name == "MicroBooNE_NCpi0"
                              else p["nucleons_per_CH"])
cfg.setdefault("data_scale", {})["MiniBooNE_CC1pip_XSec_1DQ2_nu"] = p["miniboone_q2_data_scale"]
rn.WORK = os.path.abspath(os.path.join("results", "steps", gen_step, "work"))
rn.RESULTS = os.path.dirname(os.path.abspath(out("x")))
rn.analyze(cfg, exp)
missing = [s for s in exp["samples"]
           if not os.path.exists(out(s.replace(":", "_") + ".json"))]
if missing:
    raise SystemExit(f"no result for {missing} (event file missing or sample failed)")
