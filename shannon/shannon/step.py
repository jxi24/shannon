# SPDX-License-Identifier: GPL-3.0-or-later
"""One workflow step, run inside a study image:  python3 -m shannon.step <step> ...

generate (generator image) and predict / data (analysis image) call the plugins;
image_info runs in each role's image; compare / infer / provenance / report are the core
(analysis image). Plugins are loaded from the module paths recorded in the config at
render time -- the copies under workflow/ -- never by name lookup inside the image.
Every plugin output is checked against the contract before it is written.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

import yaml

from . import plugin as contract


def _json_out(path: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _plugin(config: dict, role: str):
    return importlib.import_module(config[role]["module"]).Plugin()


def _ctx(study, config, job_key=None, setup=None, **kw):
    job = config["jobs"][job_key] if job_key else None
    setup = setup or (job["setup"] if job else None)
    return contract.JobContext(
        study_dir=study, config=config, job=job,
        setup=config["setups"][setup] if setup else None,
        variant=config["variants"][job["variant"]] if job else None, **kw)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["generate", "predict", "data", "image_info", "compare",
                                    "infer", "provenance", "report"])
    p.add_argument("--study", default=".")
    p.add_argument("--job")
    p.add_argument("--setup")
    p.add_argument("--role", choices=["generator", "analysis"])
    p.add_argument("--events")
    p.add_argument("--meta")
    p.add_argument("--log")
    p.add_argument("--out")
    p.add_argument("--plots")
    p.add_argument("--snakemake-version", default=None)
    a = p.parse_args(argv)
    study = os.path.abspath(a.study)
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        config = yaml.safe_load(fh)

    if a.step == "generate":
        gen = _plugin(config, "generator")
        for path in (a.events, a.meta, a.log):
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        open(a.log, "w").close()
        ctx = _ctx(study, config, a.job, events=os.path.abspath(a.events),
                   log=os.path.abspath(a.log))
        meta = gen.generate(ctx) or {}
        if not os.path.exists(a.events):
            raise SystemExit(f"generator {config['generator']['plugin']} wrote no event "
                             f"file {a.events}")
        meta.update({"job": a.job, "seed": ctx.job["seed"], "events": config["events"],
                     "event_format": config["generator"]["event_format"]})
        _json_out(a.meta, meta)
    elif a.step == "predict":
        ana = _plugin(config, "analysis")
        with open(a.meta) as fh:
            meta = json.load(fh)
        pred = ana.predict(_ctx(study, config, a.job, events=os.path.abspath(a.events),
                                meta=meta))
        contract.validate_predictions(pred)
        _json_out(a.out, {"job": a.job, **pred})
    elif a.step == "data":
        data = _plugin(config, "analysis").data(_ctx(study, config, setup=a.setup))
        contract.validate_data(data)
        _json_out(a.out, {"setup": a.setup, **data})
    elif a.step == "image_info":
        info = {"role": a.role, "image": config[a.role].get("image"), "sources": None}
        if os.path.exists(contract.IMAGE_SOURCES):
            with open(contract.IMAGE_SOURCES) as fh:
                info["sources"] = json.load(fh)
        try:
            info["versions"] = _plugin(config, a.role).versions()
        except Exception as err:  # informational
            info["versions"] = {"error": str(err)}
        info["python"] = sys.version.split()[0]
        _json_out(a.out, info)
    else:
        from . import analysis
        if a.step == "compare":
            _json_out(a.out, analysis.compare(config, os.path.join(study, "results")))
        elif a.step == "infer":
            from . import inference
            _json_out(a.out, inference.run(config, os.path.join(study, "results")))
        elif a.step == "provenance":
            _json_out(a.out, analysis.provenance(config, study, a.snakemake_version))
        elif a.step == "report":
            analysis.report(config, os.path.join(study, "results"), a.out, a.plots)
    return 0


if __name__ == "__main__":
    sys.exit(main())
