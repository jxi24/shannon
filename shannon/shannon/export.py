# SPDX-License-Identifier: GPL-3.0-or-later
"""Package a finished study as a Zenodo deposit a referee can verify and rerun.

    python3 -m shannon export <study> --out <bundle> --title "..." \\
        --creator "Family, Given; Affiliation" [--with-image] [--archive]

The bundle is small: it pins code by commit and the environment by digest rather than
carrying them. A referee fetches them online and checks each against its hash.

    README.md, CITATION.cff, .zenodo.json, ro-crate-metadata.json, MANIFEST.sha256
    PINS.json          framework commit, source commits, image digest -- what to fetch
    study/             spec, config, inputs, workflow (framework + plugin code), lock,
                       history, results (event files left out), paper/claims.yaml
    environment/       the plugin's image recipe (Dockerfile, lock) [, image.tar.gz]

Export refuses a study whose results came from inputs that drifted from the lock, whose
image does not hold the pinned source commits, whose paper claims fail, or (without
--allow-dirty) whose framework or sources had uncommitted changes. The archive is
deterministic: the same study exports to the same bytes.
"""

from __future__ import annotations

import gzip
import io
import json
import os
import shutil
import subprocess
import tarfile

import yaml

from . import claims as claims_mod
from .spec import sha256_file

STUDY_SKIP_TOP = {"logs", ".snakemake"}


class ExportError(RuntimeError):
    pass


def det_tar(paths, out_path: str, *, base: str, prefix: str) -> None:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for rel in sorted(paths):
            full = os.path.join(base, rel)
            info = tar.gettarinfo(full, arcname=f"{prefix}/{rel}")
            info.mtime, info.uid, info.gid, info.uname, info.gname = 0, 0, 0, "", ""
            with open(full, "rb") as fh:
                tar.addfile(info, fh)
    with open(out_path, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0,
                                                   filename="") as gz:
        gz.write(raw.getvalue())


def write_manifest(bundle: str) -> int:
    rows = []
    for root, _d, names in os.walk(bundle):
        for n in names:
            rel = os.path.relpath(os.path.join(root, n), bundle)
            if rel != "MANIFEST.sha256":
                rows.append(f"{sha256_file(os.path.join(bundle, rel))}  {rel}")
    rows.sort(key=lambda r: r.split("  ", 1)[1])
    path = os.path.join(bundle, "MANIFEST.sha256")
    with open(path + ".tmp", "w") as fh:  # replace, never write through a hard link
        fh.write("\n".join(rows) + "\n")
    os.replace(path + ".tmp", path)
    return len(rows)


def _creators(raw):
    out = []
    for c in raw:
        name, _, aff = (x.strip() for x in c.partition(";"))
        out.append({"name": name, **({"affiliation": aff} if aff else {})})
    return out


def _metadata(bundle, *, title, creators, description, license_id, keywords, version, cfg):
    with open(os.path.join(bundle, ".zenodo.json"), "w") as fh:
        json.dump({"title": title, "upload_type": "dataset", "description": description,
                   "creators": creators, "license": license_id, "keywords": keywords,
                   "version": version}, fh, indent=2)
    authors = []
    for c in creators:
        fam, _, giv = (x.strip() for x in c["name"].partition(","))
        authors.append({"family-names": fam, **({"given-names": giv} if giv else {}),
                        **({"affiliation": c["affiliation"]} if c.get("affiliation") else {})})
    with open(os.path.join(bundle, "CITATION.cff"), "w") as fh:
        yaml.safe_dump({"cff-version": "1.2.0", "message": "If you use this, please cite it.",
                        "type": "dataset", "title": title, "authors": authors,
                        "version": version, "license": license_id, "keywords": keywords,
                        "abstract": description}, fh, sort_keys=False)
    graph = [
        {"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
         "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"}, "about": {"@id": "./"}},
        {"@id": "./", "@type": "Dataset", "name": title, "description": description,
         "license": license_id, "author": [{"@id": f"#creator-{i}"} for i in range(len(creators))],
         "mainEntity": {"@id": "study/workflow/Snakefile"}, "mentions": {"@id": "#run"}},
        {"@id": "study/workflow/Snakefile", "@type": ["File", "SoftwareSourceCode",
                                                      "ComputationalWorkflow"],
         "name": "shannon workflow", "programmingLanguage": {"@id": "#snakemake"}},
        {"@id": "#snakemake", "@type": "ComputerLanguage", "name": "Snakemake",
         "url": "https://snakemake.github.io"},
        {"@id": "#run", "@type": "CreateAction", "name": f"Run of study {cfg['study']}",
         "instrument": {"@id": "study/workflow/Snakefile"},
         "object": [{"@id": "study/spec.yaml"}, {"@id": "study/config/config.yaml"}],
         "result": [{"@id": "study/results/summary.json"}, {"@id": "study/results/report.md"}],
         "containerImage": list((cfg.get("environments") or {}).values()) if cfg.get("mode") == "pipeline"
         else [cfg["generator"].get("image"), cfg["analysis"].get("image")]},
    ] + [{"@id": f"#creator-{i}", "@type": "Person", "name": c["name"],
          **({"affiliation": c["affiliation"]} if c.get("affiliation") else {})}
         for i, c in enumerate(creators)]
    with open(os.path.join(bundle, "ro-crate-metadata.json"), "w") as fh:
        json.dump({"@context": "https://w3id.org/ro/crate/1.1/context", "@graph": graph},
                  fh, indent=2)


def _readme(bundle, *, title, cfg, pins, image_saved, n_claims, n_figs):
    srcs = "".join(f"| {role} source `{k}` | `{v['repo']}` @ `{v['commit']}` |\n"
                   for role in ("generator", "analysis")
                   for k, v in ((pins["sources"] or {}).get(role) or {}).items())
    if cfg.get("mode") == "pipeline":
        what = "a pipeline of " + str(len(cfg["order"])) + " step(s): " + " -> ".join(cfg["order"])
        rows = "".join(f"| environment `{n}` | `{img or 'host: not pinned'}` |\n"
                       for n, img in cfg["environments"].items())
    else:
        what = (f"`{cfg['generator']['plugin']}` events analysed by "
                f"`{cfg['analysis']['plugin']}`")
        rows = (f"| generator | `{cfg['generator']['plugin']}` in "
                f"`{cfg['generator'].get('image') or 'no image'}` |\n"
                f"| analysis | `{cfg['analysis']['plugin']}` in "
                f"`{cfg['analysis'].get('image') or 'no image'}` |\n")
    text = f"""# {title}

Reproduction package for the study `{cfg['study']}`, made with Shannon:
{what}. `record.json` is its manifest in the HEP Verifiable Record format (version 0.1).

## What is pinned

| What | Pin |
|---|---|
| framework (shannon-hep) | `{pins['framework'].get('remote') or 'no remote recorded'}` @ `{pins['framework'].get('repo_sha') or 'unknown commit: not citable'}`{' (uncommitted changes: draft)' if pins['framework'].get('dirty') else ''} |
{rows}| images in the bundle | {'yes (environment/*.tar.gz)' if image_saved else 'no: pulled by digest'} |
{srcs}
## Verify (minutes)

```bash
pip install "shannon-hep>=1,<2"   # NOT `shannon`: that PyPI name is an unrelated package
python3 -m shannon verify . --paper /path/to/the/submitted/manuscript.tex
```

Checks the checksums; fetches the pinned sources by commit and re-renders every tool
input and the workflow from `study/spec.yaml` with *your* shannon, comparing byte for
byte; checks the results were made from those inputs, by an image holding the pinned
commits, in a logged run; lists every render and run in the history; and checks every
number and figure in `study/paper/claims.yaml` against the results. With `--paper` it also
checks the manuscript itself: every decimal number printed in it must be one of those
claims, an input in the spec, or a number the authors declared (with a reason) as not
coming from the workflow.

## Reproduce (rerun everything)

```bash
python3 -m shannon verify . --rerun      # needs snakemake and docker
```

Reruns the workflow from the spec inside the pinned image (pulled by digest
{'or loaded from the bundle' if image_saved else 'or rebuilt from environment/'}),
without network access, and compares: identical, or statistically compatible within MC
errors. The claims are rechecked against the new results.

{n_claims} numerical claim(s) and {n_figs} figure(s) were checked at export.
"""
    with open(os.path.join(bundle, "README.md"), "w") as fh:
        fh.write(text)


def export(study_dir: str, bundle: str, *, title: str, creators: list, description: str = "",
           license_id: str = "CC-BY-4.0", keywords=(), version: str = "1",
           with_image: bool = False, with_events: bool = False, allow_dirty: bool = False,
           archive: bool = False) -> dict:
    study_dir, bundle = os.path.abspath(study_dir), os.path.abspath(bundle)
    with open(os.path.join(study_dir, "config", "config.yaml")) as fh:
        cfg = yaml.safe_load(fh)
    res = os.path.join(study_dir, "results")
    for need in ("summary.json", "report.md", "provenance.json"):
        if not os.path.exists(os.path.join(res, need)):
            raise ExportError(f"results/{need} missing: run the study first")
    with open(os.path.join(res, "provenance.json")) as fh:
        prov = json.load(fh)
    if not prov.get("inputs_match_lock"):
        raise ExportError("results were made from inputs that no longer match "
                          "study.lock.json; re-render and rerun")
    if prov.get("image_matches_sources") is False:
        raise ExportError("the image was not built from the pinned source commits: "
                          + "; ".join(prov.get("image_source_mismatch", [])))
    if cfg.get("mode") == "pipeline" and cfg.get("purpose", "exploratory") != "exploratory":
        with open(os.path.join(res, "summary.json")) as fh:
            failed = sorted(n for n, st in json.load(fh)["steps"].items()
                            if st.get("check") and not st["check"]["passed"])
        if failed:
            raise ExportError(f"check(s) {failed} failed: a result whose check failed cannot "
                              f"be exported for {cfg['purpose']}. Fix the cause, or set "
                              "purpose: exploratory")
    claims_path = os.path.join(study_dir, "paper", "claims.yaml")
    if not os.path.exists(claims_path):
        raise ExportError("paper/claims.yaml missing: list every number and figure the paper "
                          "takes from this study (format: shannon/claims.py)")
    check = claims_mod.check(claims_path, study_dir)
    if not check["ok"]:
        bad = [c["id"] for c in check["claims"] if not c["ok"]] + \
              [f["id"] for f in check["figures"] if not f["ok"]]
        raise ExportError(f"paper claims do not match the results: {bad}")
    try:
        manuscript = claims_mod.manuscript_of(claims_path, study_dir)
    except claims_mod.ClaimError as err:
        raise ExportError(f"manuscript named in claims.yaml: {err}") from err
    if manuscript:
        if not os.path.isfile(manuscript):
            raise ExportError(f"claims.yaml names a manuscript that does not exist: {manuscript}")
        pc = claims_mod.check_paper(manuscript, claims_path, study_dir)
        if not pc["ok"]:
            raise ExportError(
                "the manuscript and the claims disagree: "
                + (f"numbers printed but not claimed, in the spec or declared: "
                   f"{pc['unsupported'][:12]}; " if pc["unsupported"] else "")
                + (f"claimed values absent from the manuscript: {pc['claims_absent'][:12]}; "
                   if pc["claims_absent"] else "")
                + (f"other_numbers without a reason: {pc['other_without_reason']}"
                   if pc["other_without_reason"] else ""))
    with open(os.path.join(study_dir, "study.lock.json")) as fh:
        lock = json.load(fh)
    # Unknown (no git checkout) is treated like dirty: neither can be cited by commit.
    states = {"framework": lock["framework"],
              **{f"{role} source {n}": st for role, srcs in (lock.get("sources") or {}).items()
                 for n, st in (srcs or {}).items()}}
    dirty = [n for n, st in states.items() if st.get("dirty") or st.get("dirty") is None]
    if dirty and not allow_dirty:
        raise ExportError(f"rendered from uncommitted code ({', '.join(dirty)}), so it cannot "
                          "be cited by commit; commit, re-render and rerun (or allow_dirty "
                          "for a draft)")

    if os.path.exists(bundle):
        shutil.rmtree(bundle)
    os.makedirs(bundle)

    scratch = {os.path.normpath(p) for st in (cfg.get("steps") or {}).values()
               for p in st.get("scratch") or []} if cfg.get("mode") == "pipeline" else set()

    def ignore(d, names):
        rel = os.path.relpath(d, study_dir)
        gone = {n for n in names if os.path.normpath(os.path.join(rel, n)) in scratch}
        if gone:
            return gone | {n for n in names if n == "__pycache__"}
        skip = {n for n in names if n == "__pycache__" or (rel == "." and (
            n in STUDY_SKIP_TOP or n.startswith(".")) and n != ".")}
        if rel == "results" and not with_events and "events" in names:
            skip.add("events")
        return skip
    shutil.copytree(study_dir, os.path.join(bundle, "study"), ignore=ignore)
    if not with_events:
        for root, _d, names in os.walk(os.path.join(res, "events")):
            for n in names:
                if n.endswith(".meta.json"):
                    rel = os.path.relpath(os.path.join(root, n), study_dir)
                    os.makedirs(os.path.dirname(os.path.join(bundle, "study", rel)),
                                exist_ok=True)
                    shutil.copy2(os.path.join(root, n), os.path.join(bundle, "study", rel))

    env = os.path.join(bundle, "environment")
    os.makedirs(env)
    import importlib
    saved = False
    pipeline = cfg.get("mode") == "pipeline"
    for role in () if pipeline else ("generator", "analysis"):
        plug = importlib.import_module(cfg[role]["module"]).Plugin()
        for name, path in plug.environment_files().items():
            os.makedirs(os.path.join(env, role), exist_ok=True)
            shutil.copy2(path, os.path.join(env, role, name))
        if with_image and cfg[role].get("image"):
            ref = cfg[role]["image"]
            if subprocess.run(["docker", "image", "inspect", ref],
                              capture_output=True).returncode:
                ref = "sha256:" + ref.split("@sha256:")[-1]
            target = os.path.join(env, f"{role}-image.tar.gz")
            with open(target, "wb") as fh, \
                    gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
                proc = subprocess.Popen(["docker", "save", ref], stdout=subprocess.PIPE)
                shutil.copyfileobj(proc.stdout, gz)
                if proc.wait() != 0:
                    raise ExportError(f"docker save of the {role} image failed")
            saved = True

    pins = {"framework": lock["framework"], "sources": lock.get("sources", {}),
            "contract": lock.get("contract"), "images_saved": saved}
    if pipeline:
        pins.update(mode="pipeline", environments=cfg["environments"])
    else:
        pins.update(
            generator={k: cfg["generator"].get(k) for k in ("plugin", "image", "module")},
            analysis={k: cfg["analysis"].get(k) for k in ("plugin", "image", "module")})
    with open(os.path.join(bundle, "PINS.json"), "w") as fh:
        json.dump(pins, fh, indent=2, sort_keys=True)
    _metadata(bundle, title=title, creators=_creators(creators),
              description=description or cfg.get("question", ""), license_id=license_id,
              keywords=list(keywords) or ["high energy physics", "reproducibility"] + (
                  [] if pipeline else [cfg["generator"]["plugin"], cfg["analysis"]["plugin"]]),
              version=version, cfg=cfg)
    _readme(bundle, title=title, cfg=cfg, pins=pins, image_saved=saved,
            n_claims=len(check["claims"]), n_figs=len(check["figures"]))
    from . import record
    record.write(bundle, title=title, creators=_creators(creators))
    n = write_manifest(bundle)
    out = {"bundle": bundle, "files": n, "pins": pins, "claims": len(check["claims"]),
           "figures": len(check["figures"]), "draft": bool(dirty)}
    if archive:
        names = [os.path.relpath(os.path.join(r, f), bundle)
                 for r, _d, fs in os.walk(bundle) for f in fs]
        det_tar(names, bundle.rstrip("/") + ".tar.gz", base=bundle,
                prefix=os.path.basename(bundle.rstrip("/")))
        out["archive"] = bundle.rstrip("/") + ".tar.gz"
    return out
