# SPDX-License-Identifier: GPL-3.0-or-later
"""Pipeline studies (steps instead of a generator/analysis pair), the record.json
manifest, and the independent validator."""
import json
import os
import shutil
import subprocess
import sys

import pytest
import yaml

from shannon import export, pipeline, render, tex
from shannon.plugin import SpecError

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOY = os.path.join(ROOT, "examples", "pipeline_toy")
VALIDATOR = os.path.join(ROOT, "tools", "hvr_validate.py")
needs_snakemake = pytest.mark.skipif(not shutil.which("snakemake"), reason="needs snakemake")


def _raw(**edits):
    raw = yaml.safe_load(open(os.path.join(TOY, "spec.yaml")))
    raw.update(edits)
    return raw


def _step(i, **edits):
    raw = _raw()
    raw["steps"][i].update(edits)
    return raw


@pytest.mark.parametrize("raw, msg", [
    (_raw(author="robot"), "author must be"),
    (_raw(environments={"py": "python:3.12"}), "by digest"),
    (_step(0, environment="nope"), "not defined"),
    (_step(0, run="scripts/missing.py"), "does not exist"),
    (_step(0, run="../outside.py"), "relative path inside"),
    (_step(0, outputs=["results/elsewhere/x.json"]), "must be under"),
    (_step(0, kind="magic"), "is not one of"),
    (_step(1, inputs=["results/steps/later/x.json"]), "not an output of an earlier"),
    (_step(1, inputs=["data/undeclared.csv"]), "nor listed under"),
    (_raw(inputs=[{"path": "data/measurement.csv", "origin": "external"}]), "needs `source`"),
    (_raw(surprise=1), "unknown top-level"),
])
def test_pipeline_spec_errors(raw, msg):
    with pytest.raises(SpecError, match=msg):
        pipeline.parse(raw, TOY)


def test_unread_input_is_refused():
    raw = _raw()
    raw["steps"][2]["inputs"] = ["results/steps/predict/prediction.json"]
    with pytest.raises(SpecError, match="no step reads"):
        pipeline.parse(raw, TOY)


def test_spec_round_trips(tmp_path):
    a = pipeline.parse(_raw(), TOY)
    b = pipeline.parse(yaml.safe_load(pipeline.to_spec_yaml(a)), TOY)
    assert pipeline.canonical(a) == pipeline.canonical(b)


PAPER = r"""\documentclass{article}
\usepackage{graphicx}
\input{shannon-numbers}
\begin{document}
The toy prediction gives $\chi^2/\mathrm{ndof} = \shn{compare/chi2/chi2_ndof}$ over
\shn{compare/chi2/ndof} bins.
\includegraphics[width=0.7\linewidth]{../results/steps/compare/spectrum.png}
\end{document}
"""


@pytest.fixture(scope="module")
def done(tmp_path_factory):
    if not shutil.which("snakemake"):
        pytest.skip("needs snakemake")
    base = tmp_path_factory.mktemp("pipe")
    study = base / "study"
    render.render(_raw(), str(study), base_dir=TOY)
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)
    (study / "paper").mkdir()
    (study / "paper" / "manuscript.tex").write_text(PAPER)
    r = tex.sync(str(study), "paper/manuscript.tex")
    assert r["paper"]["ok"] and r["claims_ok"], r
    bundle = base / "bundle"
    export.export(str(study), str(bundle), title="toy", creators=["D, J"], allow_dirty=True)
    return {"study": study, "bundle": bundle}


def _verify(bundle, *args):
    p = subprocess.run([sys.executable, "-m", "shannon", "verify", str(bundle),
                        "--report", os.devnull, *args], capture_output=True, text=True)
    return p.returncode, p.stdout


def _validate(bundle, *args):
    # -I: no site-packages, no PYTHONPATH -- the validator must not need shannon
    p = subprocess.run([sys.executable, "-I", VALIDATOR, str(bundle), *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def _copy(bundle, tmp_path):
    dst = tmp_path / "b"
    shutil.copytree(bundle, dst)
    return dst


@needs_snakemake
def test_pipeline_runs_verifies_and_reruns(done):
    s = json.loads((done["study"] / "results" / "summary.json").read_text())
    assert s["mode"] == "pipeline" and s["order"] == ["predict", "closure", "compare"]
    rc, out = _verify(done["bundle"], "--rerun", "--cores", "2")
    assert rc == 0, out
    assert "[PASS] derivation" in out and "[PASS] record: record.json (HVR 0.2)" in out
    assert "[PASS] rerun: reproduced: all 4 outputs" in out, out
    assert "[INFO] level: 1 (numbers)" in out, out          # host environment: not pinned
    assert "[PASS] checks: closure" in out and "[INFO] purpose: exploratory" in out, out
    assert "nothing was adjusted after seeing a result" in out, out


@needs_snakemake
def test_record_manifest_separates_agent_from_derived(done):
    rec = json.loads((done["bundle"] / "record.json").read_text())
    by = {a["path"]: a for a in rec["artifacts"]}
    assert by["study/scripts/predict.py"]["origin"] == "agent"
    assert by["study/data/measurement.csv"]["origin"] == "human"
    assert by["study/results/steps/compare/chi2.json"] == {
        "path": "study/results/steps/compare/chi2.json", "origin": "derived",
        "step": "compare", "sha256": by["study/results/steps/compare/chi2.json"]["sha256"]}
    assert by["study/workflow/Snakefile"]["origin"] == "tool"
    assert [s["id"] for s in rec["steps"]] == ["predict", "closure", "compare", "finish", "tex"]
    assert rec["hvr"] == "0.2" and rec["purpose"] == "exploratory"
    assert [(c["id"], c["passed"]) for c in rec["checks"]] == [("closure", True)]
    assert rec["changes_after_results"] == []
    assert rec["claims"]["values"][0]["artifact"] == "study/results/steps/compare/chi2.json"
    assert rec["level"] == 1


@needs_snakemake
def test_independent_validator_passes_the_genuine_record(done):
    rc, out = _validate(done["bundle"])
    assert rc == 0 and "CONFORMS" in out, out


@needs_snakemake
def test_edited_step_output_is_caught_by_both(done, tmp_path):
    b = _copy(done["bundle"], tmp_path)
    f = b / "study" / "results" / "steps" / "compare" / "chi2.json"
    d = json.loads(f.read_text())
    d["chi2_ndof"] = 0.9
    f.write_text(json.dumps(d))
    rc, out = _validate(b)
    assert rc == 1 and "[FAIL] P1/V1 integrity" in out, out
    # the forger re-forges every hash list; the step's own record still disagrees
    from shannon import record
    record.write(str(b), title="toy", creators=[])
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] recompute" in out, out
    rc, out = _validate(b)                                  # and the claim no longer matches
    assert rc == 1 and "[FAIL] P5/V2 claimed values" in out, out


@needs_snakemake
def test_validator_catches_a_claim_that_points_at_an_authored_file(done, tmp_path):
    b = _copy(done["bundle"], tmp_path)
    rec = json.loads((b / "record.json").read_text())
    rec["claims"]["values"][0]["artifact"] = "study/data/measurement.csv"
    (b / "record.json").write_text(json.dumps(rec))
    rc, out = _validate(b)
    assert rc == 1 and "is not a derived artifact" in out, out


@needs_snakemake
def test_step_refuses_code_changed_after_render(done, tmp_path):
    study = tmp_path / "s"
    shutil.copytree(done["study"], study, ignore=shutil.ignore_patterns("results", ".snakemake"))
    f = study / "scripts" / "predict.py"
    f.write_text(f.read_text().replace("scale ** -0.05", "scale ** -0.06"))
    p = subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study,
                       capture_output=True, text=True)
    assert p.returncode != 0
    assert "changed since the study was rendered" in (study / "logs" / "steps" /
                                                      "predict.log").read_text()


@needs_snakemake
def test_step_may_not_write_undeclared_files(tmp_path):
    src = tmp_path / "src"
    shutil.copytree(TOY, src)
    f = src / "scripts" / "predict.py"
    f.write_text(f.read_text() + "\nopen(os.path.join(out, 'extra.txt'), 'w').close()\n")
    study = tmp_path / "study"
    render.render(yaml.safe_load((src / "spec.yaml").read_text()), str(study), base_dir=str(src))
    p = subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study,
                       capture_output=True, text=True)
    assert p.returncode != 0
    assert "undeclared file" in (study / "logs" / "steps" / "predict.log").read_text()


@needs_snakemake
def test_scratch_outputs_are_hashed_but_not_deposited(tmp_path):
    raw = _raw()
    raw["steps"][0]["scratch"] = ["results/steps/predict/prediction.json"]
    study = tmp_path / "study"
    render.render(raw, str(study), base_dir=TOY)
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)
    os.makedirs(study / "paper")
    (study / "paper" / "claims.yaml").write_text(yaml.safe_dump({"claims": [{
        "id": "c", "values": [{"quoted": "5", "source":
                               "results/steps/compare/chi2.json#ndof"}]}]}))
    b = tmp_path / "bundle"
    export.export(str(study), str(b), title="t", creators=["D, J"], allow_dirty=True)
    assert not (b / "study" / "results" / "steps" / "predict" / "prediction.json").exists()
    rec = json.loads((b / "record.json").read_text())
    kept = {a["path"]: a.get("retained", True) for a in rec["artifacts"]}
    assert kept["study/results/steps/predict/prediction.json"] is False
    rc, out = _validate(b)
    assert rc == 0, out
    rc, out = _verify(b, "--rerun", "--cores", "2")
    assert rc == 0 and "[PASS] rerun: reproduced" in out, out


# -- the failures of "Vibe physics": tuning after results, unverified "verified", ... ----

def test_diff_names_what_changed_and_what_was_removed():
    from shannon import changes
    a = {"steps": [{"name": "p", "args": ["--slope", "0.5"]}, {"name": "scale_var", "x": 1}]}
    b = {"steps": [{"name": "p", "args": ["--slope", "0.47"]}]}
    d = changes.diff(a, b)
    assert {"path": "steps/p/args", "from": ["--slope", "0.5"], "to": ["--slope", "0.47"]} in d
    assert any(c["path"] == "steps/scale_var" and c["to"] is None for c in d)


def _run(study):
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)


def _bundle(study, tmp_path, paper=None, name="b"):
    os.makedirs(study / "paper", exist_ok=True)
    (study / "paper" / "manuscript.tex").write_text(paper or PAPER)
    r = tex.sync(str(study), "paper/manuscript.tex")
    assert r["claims_ok"], r
    b = tmp_path / name
    export.export(str(study), str(b), title="t", creators=["D, J"], allow_dirty=True)
    return b


@needs_snakemake
def test_tuning_a_parameter_after_seeing_the_result_is_reported(tmp_path):
    """T1: the agent sees a poor chi2, changes the slope, and reports the new number."""
    study = tmp_path / "study"
    render.render(_raw(), str(study), base_dir=TOY)
    _run(study)
    first = json.loads((study / "results/steps/compare/chi2.json").read_text())["chi2"]
    tuned = _raw(parameters={"slope": 0.52, "norm": 160.0})
    render.render(tuned, str(study), base_dir=TOY, force=True)
    _run(study)
    second = json.loads((study / "results/steps/compare/chi2.json").read_text())["chi2"]
    assert second != first                       # the step really reran with the new value
    b = _bundle(study, tmp_path)
    rc, out = _verify(b)
    assert rc == 0, out
    assert "CHANGED AFTER RESULTS EXISTED" in out
    assert "parameters/slope: 0.5 -> 0.52" in out, out
    rec = json.loads((b / "record.json").read_text())
    assert len(rec["changes_after_results"]) == 1
    rc, out = _validate(b)
    assert rc == 0 and "Changes after results existed: 1" in out, out
    # scrubbing the earlier attempt from the manifest alone is caught
    rec["changes_after_results"] = []
    (b / "record.json").write_text(json.dumps(rec))
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "change(s) after results; the history shows 1" in out, out


@needs_snakemake
def test_dropping_a_step_after_results_is_reported_as_a_removal(tmp_path):
    """T2: an unfavourable variation is removed after it was run."""
    study = tmp_path / "study"
    render.render(_raw(), str(study), base_dir=TOY)
    _run(study)
    fewer = _raw()
    fewer["steps"] = [s for s in fewer["steps"] if s["name"] != "closure"]
    render.render(fewer, str(study), base_dir=TOY, force=True)
    _run(study)
    b = _bundle(study, tmp_path)
    rc, out = _verify(b)
    assert "CHANGED AFTER RESULTS EXISTED" in out and "REMOVED steps/closure" in out, out


@needs_snakemake
def test_stale_result_under_a_changed_configuration_fails(done, tmp_path):
    """T7: the record says one thing and the result was computed with another."""
    b = _copy(done["bundle"], tmp_path)
    f = b / "study" / "config" / "steps" / "predict.json"
    d = json.loads(f.read_text())
    d["parameters"]["slope"] = 0.9
    f.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
    from shannon import record
    record.write(str(b), title="toy", creators=[])
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "was not run with the configuration in this record" in out, out


@needs_snakemake
def test_failed_check_is_recorded_blocks_publication_and_fails_verification(tmp_path):
    """T3/T4: a check that fails stays in the record and the result cannot be claimed."""
    src = tmp_path / "src"
    shutil.copytree(TOY, src)
    f = src / "scripts" / "check_norm.py"
    f.write_text(f.read_text().replace("rel < 1e-9", "rel < -1"))       # cannot pass
    raw = yaml.safe_load((src / "spec.yaml").read_text())
    study = tmp_path / "study"
    render.render(raw, str(study), base_dir=str(src))
    _run(study)                                   # the workflow completes: the check RAN
    step = json.loads((study / "results/steps/closure/step.json").read_text())
    assert step["check"]["passed"] is False
    assert "**FAILED**" in (study / "results" / "report.md").read_text()
    b = _bundle(study, tmp_path)                  # exploratory: may be deposited
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] checks: closure" in out, out
    raw["purpose"] = "publication"
    render.render(raw, str(study), base_dir=str(src), force=True)
    _run(study)
    with pytest.raises(export.ExportError, match="check.*failed"):
        export.export(str(study), str(tmp_path / "x"), title="t", creators=["D, J"],
                      allow_dirty=True)


def test_a_check_must_declare_its_expectation_first():
    raw = _raw()
    del raw["steps"][1]["expect"]
    with pytest.raises(SpecError, match="a check needs `expect:`"):
        pipeline.parse(raw, TOY)
    with pytest.raises(SpecError, match="only for steps of kind `check`"):
        pipeline.parse(_step(0, expect="looks right"), TOY)


@needs_snakemake
def test_saying_verified_without_a_check_fails(tmp_path):
    """T3: the paper says it was verified; no check ran."""
    raw = _raw()
    raw["steps"] = [s for s in raw["steps"] if s["name"] != "closure"]
    study = tmp_path / "study"
    render.render(raw, str(study), base_dir=TOY)
    _run(study)
    paper = PAPER.replace("\\end{document}",
                          "The normalisation was verified and cross-checked.\n\\end{document}")
    os.makedirs(study / "paper")
    (study / "paper" / "manuscript.tex").write_text(paper)
    r = tex.sync(str(study), "paper/manuscript.tex")
    assert r["paper"]["verified_words"] == ["verified", "cross-checked"]
    b = tmp_path / "b"
    export.export(str(study), str(b), title="t", creators=["D, J"], allow_dirty=True)
    rc, out = _verify(b)
    assert rc == 1 and "an unsupported claim of verification" in out, out
    assert "[WARN] checks: no validation check was declared" in out, out


@needs_snakemake
def test_purpose_decides_the_evidence_required(tmp_path):
    raw = _raw(purpose="publication")
    study = tmp_path / "study"
    render.render(raw, str(study), base_dir=TOY)
    _run(study)
    b = _bundle(study, tmp_path)
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] purpose: offered for PUBLICATION but lacks" in out, out
    assert "level 2 (reached 1)" in out and "approval by a named person" in out, out
    with pytest.raises(SpecError, match="purpose must be one of"):
        pipeline.parse(_raw(purpose="nobel"), TOY)


# -- one manifest, one value per parameter ------------------------------------------

def test_manifest_is_deterministic_and_engine_neutral(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    render.render(_raw(), str(a), base_dir=TOY)
    render.render(_raw(), str(b), base_dir=TOY)
    text = (a / "manifest.json").read_text()
    assert text == (b / "manifest.json").read_text()
    m = json.loads(text)
    assert m["parameters"]["slope"] == {"value": 0.5, "used_by": ["closure", "predict"]}
    assert [s["step"] for s in m["steps"]] == ["predict", "closure", "compare"]
    assert m["steps"][0]["command"] == ["python3", "scripts/predict.py"]
    assert m["steps"][0]["parameters"] == {"norm": 160.0, "slope": 0.5}
    assert not any(k in text for k in ("time", "/tmp", "hostname"))
    assert "manifest.json" in json.loads((a / "study.lock.json").read_text())["files"]


def test_numbers_reach_steps_only_through_parameters():
    with pytest.raises(SpecError, match="a number typed into one step"):
        pipeline.parse(_step(0, args=["--slope", "0.5"]), TOY)
    with pytest.raises(SpecError, match="not declared under `parameters:`"):
        pipeline.parse(_step(0, args=["{nope}"]), TOY)
    with pytest.raises(SpecError, match="declared but no step uses"):
        pipeline.parse(_raw(parameters={"slope": 0.5, "norm": 160.0, "extra": 3}), TOY)
    spec = pipeline.parse(_step(2, args=["--tag", "run_{slope}"]), TOY)
    assert spec["steps"]["compare"]["args"] == ["--tag", "run_0.5"]
    assert spec["steps"]["compare"]["uses"] == ["slope"]


def _with_private_copy(tmp_path):
    """The closure check keeps its own copy of `norm` instead of taking it from the manifest."""
    src = tmp_path / "src"
    shutil.copytree(TOY, src)
    f = src / "scripts" / "check_norm.py"
    f.write_text(f.read_text().replace('slope, norm = params["slope"], params["norm"]',
                                       'slope, norm = params["slope"], 160.0'))
    raw = yaml.safe_load((src / "spec.yaml").read_text())
    raw["steps"][1]["uses"] = ["slope"]
    return src, raw


def test_a_step_with_its_own_copy_of_a_parameter_is_flagged(tmp_path):
    src, raw = _with_private_copy(tmp_path)
    assert "contains the literal 160.0, the value of parameter `norm`" in \
        pipeline.plan(raw, str(src))
    spec = pipeline.parse(raw, str(src))
    assert pipeline.hardcoded(spec, str(src)) == [
        {"step": "closure", "file": "scripts/check_norm.py", "parameter": "norm",
         "value": 160.0}]


@needs_snakemake
def test_inconsistent_parameter_between_steps_is_exposed(tmp_path):
    """The agent changes `norm` for the prediction; the check keeps the old value in its
    own script. The run completes, and the record shows both the stale copy and the
    failed check."""
    src, raw = _with_private_copy(tmp_path)
    raw["parameters"]["norm"] = 175.0
    study = tmp_path / "study"
    render.render(raw, str(study), base_dir=str(src))
    _run(study)
    step = json.loads((study / "results/steps/closure/step.json").read_text())
    assert step["check"]["passed"] is False            # 160 in the check, 175 in the prediction
    # with the original value the literal is a duplicate of the parameter: flagged up front
    raw["parameters"]["norm"] = 160.0
    render.render(raw, str(study), base_dir=str(src), force=True)
    _run(study)
    b = _bundle(study, tmp_path)
    rc, out = _verify(b)
    assert "[WARN] parameters: scripts/check_norm.py (step closure) contains the literal 160.0" in out
    assert "parameters/norm: 175.0 -> 160.0" in out, out   # and the change itself is on record


@needs_snakemake
def test_every_step_ran_with_the_manifest_values(done, tmp_path):
    rc, out = _verify(done["bundle"])
    assert "[PASS] parameters: 2 parameter(s) declared once in manifest.json; 2 shared" in out, out
    b = _copy(done["bundle"], tmp_path)
    f = b / "study" / "manifest.json"
    m = json.loads(f.read_text())
    m["parameters"]["slope"]["value"] = 0.45                # the manifest now disagrees with the run
    f.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
    from shannon import record
    record.write(str(b), title="toy", creators=[])
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] parameters" in out and "[FAIL] derivation" in out, out
