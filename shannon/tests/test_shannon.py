# SPDX-License-Identifier: GPL-3.0-or-later
"""shannon tests. The core runs with the synthetic plugin (no image); the real plugins'
host side (catalog, input rendering, variant checks) is tested without their images."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import pytest
import yaml

from shannon import claims, export, render
from shannon.plugin import SpecError, load, validate_data, validate_predictions

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SYNTH = os.path.join(ROOT, "examples", "synthetic.yaml")
ACHILLES = os.environ.get("SHANNON_ACHILLES_SRC",
                          os.path.abspath(os.path.join(ROOT, os.pardir)))
needs_snakemake = pytest.mark.skipif(not shutil.which("snakemake"), reason="needs snakemake")


def _raw(**edits):
    raw = yaml.safe_load(open(SYNTH))
    raw.update(edits)
    return raw


def _verify(bundle, *args):
    p = subprocess.run([sys.executable, "-m", "shannon", "verify", str(bundle),
                        "--report", os.devnull, *args], capture_output=True, text=True)
    return p.returncode, p.stdout


def _rewrite(path, text):
    os.unlink(path)  # do not touch other hard links
    with open(path, "w") as fh:
        fh.write(text)


# -- spec and render -----------------------------------------------------------------

@pytest.mark.parametrize("edit, msg", [
    ({"study": "Bad Name"}, "study must match"),
    ({"generator": {"plugin": "synthetic_generator", "image": "repo/x:latest"}}, "digest"),
    ({"analysis": {"plugin": "nope_not_installed"}}, "not found"),
    ({"setups": ["nope"]}, "unknown setup"),
    ({"setups": [{"name": "toy_a", "measurements": ["x"]}]}, "no measurement"),
    ({"reference": "missing"}, "reference"),
    ({"variants": [{"name": "a"}, {"name": "a"}]}, "unique"),
    ({"variants": [{"name": "a", "bogus": 1}]}, "unknown key"),
    ({"surprise": 1}, "unknown top-level"),
])
def test_spec_errors(edit, msg, tmp_path):
    with pytest.raises(SpecError, match=msg):
        render.render(_raw(**edit), str(tmp_path / "s"))


def test_render_is_deterministic(tmp_path):
    a = render.render(_raw(), str(tmp_path / "a"))
    b = render.render(_raw(), str(tmp_path / "b"))
    assert a["files"] == b["files"] and a["spec_sha256"] == b["spec_sha256"]


def test_rendered_study_holds_only_its_plugin(tmp_path):
    render.render(_raw(), str(tmp_path / "s"))
    plugins = os.listdir(tmp_path / "s" / "workflow" / "shannon" / "plugins")
    assert sorted(plugins) == ["__init__.py", "synthetic_analysis", "synthetic_generator"]




# -- plugin contract --------------------------------------------------------------------

def test_contract_validators():
    validate_predictions({"measurements": {"a": {"values": [1, 2],
                                                 "covariance": [[1, 0], [0, 1]]},
                                           "b": {"empty": True}}})
    with pytest.raises(ValueError):
        validate_predictions({"measurements": {"a": {"values": [1, 2], "covariance": [[1]]}}})
    with pytest.raises(ValueError):
        validate_data({"measurements": {"a": {"values": [1], "covariance": [[1]],
                                              "edges": [0, 1, 2]}}})






# -- claims ---------------------------------------------------------------------------

def test_claim_paths_chain_selectors(tmp_path):
    (tmp_path / "r.json").write_text(json.dumps({"m": [[1.0, 2.0], [3.0, 4.25]],
                                                 "rows": [{"k": "a", "v": 7.5}]}))
    assert claims.resolve("r.json#m[1][1]", str(tmp_path)) == 4.25
    assert claims.resolve("r.json#rows[k=a]/v", str(tmp_path)) == 7.5
    with pytest.raises(claims.ClaimError, match="outside"):
        claims.resolve("../x.json#a", str(tmp_path))


def test_tolerance_from_printed_precision():
    assert float(claims.tolerance_of("1.96")) == 0.005
    assert float(claims.tolerance_of("7.1e-09")) == pytest.approx(5e-11)


# -- end to end, bundles and forgeries ------------------------------------------------

def _claims(study, quoted):
    os.makedirs(study / "paper", exist_ok=True)
    (study / "paper" / "claims.yaml").write_text(yaml.safe_dump({"paper": "t", "claims": [
        {"id": "c1", "where": "Sec 1", "text": "x", "values": [{"quoted": quoted, "source":
         "results/summary.json#measurements[measurement=toy_a_m0]/variants/shifted/chi2_ndof"}]}],
        "figures": [{"id": "f1", "where": "Fig 1", "file": "results/plots/toy_a_m0.png"}]}))


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    if not shutil.which("snakemake"):
        pytest.skip("needs snakemake")
    base = tmp_path_factory.mktemp("b")
    study = base / "study"
    render.render(_raw(events=5000), str(study), approved_by="tester")
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)
    s = json.loads((study / "results" / "summary.json").read_text())
    value = [m for m in s["measurements"] if m["measurement"] == "toy_a_m0"][0][
        "variants"]["shifted"]["chi2_ndof"]
    _claims(study, f"{value:.3f}")
    out = base / "bundle"
    export.export(str(study), str(out), title="t", creators=["Doe, J"], allow_dirty=True)
    return {"study": study, "bundle": out, "value": value}


def _copy(b, tmp_path):
    dst = tmp_path / "b"
    shutil.copytree(b["bundle"], dst, copy_function=os.link)
    return dst


@needs_snakemake
def test_clean_bundle_verifies_and_reruns(bundle):
    rc, out = _verify(bundle["bundle"], "--rerun", "--cores", "2")
    assert rc == 0, out
    assert "[PASS] derivation" in out and "[PASS] rerun: reproduced" in out


@needs_snakemake
def test_export_is_deterministic(bundle, tmp_path):
    a = export.export(str(bundle["study"]), str(tmp_path / "a"), title="t", creators=["D, J"],
                      allow_dirty=True, archive=True)
    b = export.export(str(bundle["study"]), str(tmp_path / "b2"), title="t",
                      creators=["D, J"], allow_dirty=True, archive=True)
    # archives differ only by their top directory name; compare the manifests
    assert (tmp_path / "a" / "MANIFEST.sha256").read_text() == \
        (tmp_path / "b2" / "MANIFEST.sha256").read_text()
    assert a["draft"] is True


@needs_snakemake
def test_dirty_study_is_not_citable(bundle, tmp_path):
    with pytest.raises(export.ExportError, match="uncommitted"):
        export.export(str(bundle["study"]), str(tmp_path / "x"), title="t", creators=["D, J"])


@needs_snakemake
def test_hallucinated_number_refused_and_caught(bundle, tmp_path):
    _claims(bundle["study"], f"{bundle['value'] + 0.05:.3f}")
    try:
        with pytest.raises(export.ExportError, match="claims do not match"):
            export.export(str(bundle["study"]), str(tmp_path / "x"), title="t",
                          creators=["D, J"], allow_dirty=True)
    finally:
        _claims(bundle["study"], f"{bundle['value']:.3f}")
    b = _copy(bundle, tmp_path)
    path = b / "study" / "paper" / "claims.yaml"
    _rewrite(path, path.read_text().replace(f"{bundle['value']:.3f}",
                                            f"{bundle['value'] + 0.05:.3f}"))
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] claims: c1" in out, out


@needs_snakemake
def test_input_edited_after_render_is_refused(bundle, tmp_path):
    study = tmp_path / "s"
    shutil.copytree(bundle["study"], study)
    job = study / "inputs" / "nominal" / "toy_a" / "job.json"
    job.write_text(job.read_text().replace('"shift": 0.0', '"shift": 0.01'))
    subprocess.run(["snakemake", "--cores", "2", "--quiet", "--forcerun", "provenance"],
                   cwd=study, check=True, capture_output=True)
    with pytest.raises(export.ExportError, match="no longer match"):
        export.export(str(study), str(tmp_path / "x"), title="t", creators=["D, J"],
                      allow_dirty=True)


@needs_snakemake
def test_altered_core_code_fails_derivation(bundle, tmp_path):
    """Drop the data covariance from the chi2, re-forge lock and manifest: still caught."""
    b = _copy(bundle, tmp_path)
    f = b / "study" / "workflow" / "shannon" / "analysis.py"
    text = f.read_text()
    assert "goodness_of_fit(Prediction.from_dict(pr), dv, dc)" in text
    _rewrite(f, text.replace("goodness_of_fit(Prediction.from_dict(pr), dv, dc)",
                             "goodness_of_fit(Prediction.from_dict(pr), dv, 0 * dc)"))
    lock_path = b / "study" / "study.lock.json"
    lock = json.loads(lock_path.read_text())
    lock["files"]["workflow/shannon/analysis.py"] = export.sha256_file(str(f))
    _rewrite(lock_path, json.dumps(lock, indent=2, sort_keys=True) + "\n")
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[PASS] integrity" in out
    assert "[FAIL] derivation" in out and "analysis.py" in out, out


@needs_snakemake
def test_altered_plugin_code_fails_derivation(bundle, tmp_path):
    b = _copy(bundle, tmp_path)
    f = b / "study" / "workflow" / "shannon" / "plugins" / "synthetic_analysis" / "__init__.py"
    _rewrite(f, f.read_text().replace("err = np.sqrt", "err = 2 * np.sqrt"))
    lock_path = b / "study" / "study.lock.json"
    lock = json.loads(lock_path.read_text())
    lock["files"]["workflow/shannon/plugins/synthetic_analysis/__init__.py"] = export.sha256_file(str(f))
    _rewrite(lock_path, json.dumps(lock, indent=2, sort_keys=True) + "\n")
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[FAIL] derivation" in out and "synthetic_analysis" in out, out


@needs_snakemake
def test_results_not_from_a_logged_run(bundle, tmp_path):
    b = _copy(bundle, tmp_path)
    path = b / "study" / "results" / "summary.json"
    s = json.loads(path.read_text())
    s["measurements"][0]["variants"]["nominal"]["chi2"] *= 0.5
    _rewrite(path, json.dumps(s, indent=1, sort_keys=True))
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "no logged successful run" in out, out


@needs_snakemake
def test_edited_results_with_reforged_history_fail_recompute(bundle, tmp_path):
    """Edit a chi2 AND re-forge history and manifest: hashes pass, the recompute does not."""
    b = _copy(bundle, tmp_path)
    path = b / "study" / "results" / "summary.json"
    s = json.loads(path.read_text())
    s["measurements"][0]["variants"]["nominal"]["chi2"] *= 0.5
    _rewrite(path, json.dumps(s, indent=1, sort_keys=True))
    hist = b / "study" / "history.jsonl"
    rows = [json.loads(line) for line in hist.read_text().splitlines()]
    for h in rows:
        if h.get("event") == "run":
            h["summary_sha256"] = export.sha256_file(str(path))
    _rewrite(hist, "".join(json.dumps(h, sort_keys=True) + "\n" for h in rows))
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "[PASS] integrity" in out
    assert "[PASS] provenance: summary.json is the output of a logged" in out, out
    assert "[FAIL] recompute" in out, out


@needs_snakemake
def test_dropped_variant_is_visible(bundle, tmp_path):
    study = tmp_path / "s"
    shutil.copytree(bundle["study"], study)
    first = _raw(events=5000, variants=[{"name": "nominal"},
                                        {"name": "tried_and_dropped", "shift": 0.2}])
    render.render(first, str(tmp_path / "scratch"))
    earlier = (tmp_path / "scratch" / "history.jsonl").read_text()
    (study / "history.jsonl").write_text(earlier + (study / "history.jsonl").read_text())
    export.export(str(study), str(tmp_path / "b"), title="t", creators=["D, J"],
                  allow_dirty=True)
    rc, out = _verify(tmp_path / "b")
    assert rc == 0 and "tried_and_dropped" in out and "[WARN] history: earlier spec" in out, out


@needs_snakemake
def test_results_follow_the_code(tmp_path):
    """Regression: results made by old code must not survive a code change (Snakemake
    only reruns what depends on changed inputs, so the code is an input), and an
    identical re-render must not force a rerun (render writes only changed files)."""
    study = tmp_path / "s"
    render.render(_raw(events=2000), str(study))
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=study, check=True,
                   capture_output=True)
    render.render(_raw(events=2000), str(study), force=True)       # identical content
    plan = subprocess.run(["snakemake", "-n"], cwd=study, capture_output=True, text=True)
    assert "Nothing to be done" in plan.stdout + plan.stderr, plan.stdout[-800:]
    code = study / "workflow" / "shannon" / "analysis.py"
    code.write_text(code.read_text() + "\n# changed\n")
    plan = subprocess.run(["snakemake", "-n"], cwd=study, capture_output=True, text=True)
    out = plan.stdout + plan.stderr
    for rule in ("generate", "compare", "report"):
        assert rule in out, out[-800:]


def test_plan_says_input_diffs_use_seed_0():
    """The plan renders the input diffs with seed 0; say so, so a spec with another seed
    (synthetic.yaml has seed 7) does not look wrong."""
    note = ("input diffs are rendered with seed 0 so that only the variant's changes show; "
            "each job gets its own seed at render time")
    lines = render.plan(_raw()).splitlines()
    assert note in lines
    first_diff = next(i for i, l in enumerate(lines) if l.startswith("--- inputs of "))
    assert lines.index(note) < first_diff
    # nothing to compare: the note is not printed
    only_ref = _raw(variants=[{"name": "nominal"}])
    assert note not in render.plan(only_ref)


# -- contract v1: roles, formats, versions, conformance -------------------------------

def test_incompatible_event_format_is_refused(tmp_path, monkeypatch):
    import shannon.plugins.synthetic_analysis as ana
    monkeypatch.setattr(ana.Plugin, "accepts", ("hepmc3",))
    with pytest.raises(SpecError, match="writes 'synthetic-npz'"):
        render.plan(_raw())


def test_unsupported_contract_is_refused(monkeypatch):
    import shannon.plugins.synthetic_generator as gen
    monkeypatch.setattr(gen.Plugin, "contract", 2)
    with pytest.raises(SpecError, match="implements contract 2"):
        load("generator", "synthetic_generator")


def test_missing_plugin_says_how_to_get_it():
    with pytest.raises(SpecError, match="entry point group shannon.generators"):
        load("generator", "not_installed_anywhere")


def test_role_mismatch_is_refused():
    with pytest.raises(SpecError, match="not a Shannon analysis plugin"):
        load("analysis", "synthetic_generator")


@needs_snakemake
def test_conformance_kit_on_the_builtin_pair():
    p = subprocess.run([sys.executable, "-m", "shannon", "conformance", "generator",
                        "synthetic_generator", "--with-analysis", "synthetic_analysis"],
                       capture_output=True, text=True)
    assert p.returncode == 0 and "CONFORMS" in p.stdout, p.stdout + p.stderr
    p = subprocess.run([sys.executable, "-m", "shannon", "conformance", "analysis",
                        "synthetic_analysis", "--with-generator", "synthetic_generator"],
                       capture_output=True, text=True)
    assert p.returncode == 0 and "CONFORMS" in p.stdout, p.stdout + p.stderr


# -- the manuscript against the claims ---------------------------------------------

def _paper_case(tmp_path, text, other=()):
    from shannon import claims
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "summary.json").write_text(json.dumps({"a": 1.352, "q": 2.4e-18}))
    (tmp_path / "spec.yaml").write_text("variants: [{name: v, shift: 0.125}]\n")
    (tmp_path / "paper").mkdir()
    cl = tmp_path / "paper" / "claims.yaml"
    cl.write_text(yaml.safe_dump({"other_numbers": list(other), "claims": [{"id": "c", "values": [
        {"quoted": "1.35", "source": "results/summary.json#a"},
        {"quoted": "2.4e-18", "source": "results/summary.json#q"}]}]}))
    paper = tmp_path / "paper.md"
    paper.write_text(text)
    return claims.check_paper(str(paper), str(cl), str(tmp_path))


def test_paper_numbers_must_be_claims_inputs_or_declared(tmp_path):
    ok = "With shift 0.125 we find 1.35 (q = 2.4e-18) at 91.2 GeV in 2026, 3 bins, v1.2.3."
    r = _paper_case(tmp_path, ok, other=[{"value": "91.2", "why": "beam energy"}])
    assert r["ok"], r


@pytest.mark.parametrize("text, field, value", [
    ("shift 0.125 gives 1.02 (q = 2.4e-18)", "unsupported", "1.02"),      # forged in the paper
    ("shift 0.125 gives 1.02 (q = 2.4e-18)", "claims_absent", "1.35"),    # the claim is not there
    ("shift 0.125 gives 1.35 (q = 2.4e-18), p = 0.03", "unsupported", "0.03"),
    ("shift 0.125 gives 1.350 (q = 2.4e-18)", "unsupported", "1.350"),    # other precision
    ("shift 0.125 gives −1.35 (q = 2.4e-18)", "unsupported", "-1.35"),
])
def test_paper_forgeries_are_caught(tmp_path, text, field, value):
    r = _paper_case(tmp_path, text)
    assert not r["ok"] and value in r[field], r


def test_other_numbers_need_a_reason(tmp_path):
    r = _paper_case(tmp_path, "shift 0.125: 1.35, q = 2.4e-18, 91.2",
                    other=[{"value": "91.2"}])
    assert not r["ok"] and r["other_without_reason"] == ["91.2"]


@needs_snakemake
def test_verify_warns_when_no_manuscript_was_checked(bundle):
    rc, out = _verify(bundle["bundle"])
    assert rc == 0 and "[WARN] paper: the manuscript was NOT checked" in out, out


@needs_snakemake
def test_verify_paper_catches_a_number_only_in_the_paper(bundle, tmp_path):
    good = tmp_path / "good.md"
    good.write_text(f"We find chi2/ndof = {bundle['value']:.3f}.")
    rc, out = _verify(bundle["bundle"], "--paper", str(good))
    assert rc == 0 and "[PASS] paper" in out, out
    forged = tmp_path / "forged.md"
    forged.write_text(f"We find chi2/ndof = {bundle['value'] * 0.8:.3f}.")
    rc, out = _verify(bundle["bundle"], "--paper", str(forged))
    assert rc == 1 and "[FAIL] paper" in out, out


@needs_snakemake
def test_rerun_refuses_to_execute_a_workflow_that_did_not_rederive(bundle, tmp_path):
    """A bundle whose Snakefile was changed must not be executed on the referee's machine."""
    b = _copy(bundle, tmp_path)
    marker = tmp_path / "executed"
    f = b / "study" / "workflow" / "Snakefile"
    _rewrite(f, f.read_text() + f"\nopen({str(marker)!r}, 'w').close()\n")
    lock_path = b / "study" / "study.lock.json"
    lock = json.loads(lock_path.read_text())
    lock["files"]["workflow/Snakefile"] = export.sha256_file(str(f))
    _rewrite(lock_path, json.dumps(lock, indent=2, sort_keys=True) + "\n")
    export.write_manifest(str(b))
    rc, out = _verify(b, "--rerun", "--cores", "2")
    assert rc == 1 and "[FAIL] derivation" in out and "[FAIL] rerun: not run" in out, out
    assert not marker.exists()
