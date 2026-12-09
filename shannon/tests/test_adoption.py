# SPDX-License-Identifier: GPL-3.0-or-later
"""Low-friction adoption: \\shn macros with generated claims, `shannon init`, levels."""
import os
import shutil
import subprocess
import sys

import pytest
import yaml

from shannon import claims, export, init, render, tex, verify
from shannon.spec import parse_spec  # noqa: F401  (import check)

HERE = os.path.dirname(os.path.abspath(__file__))
SYNTH = os.path.join(os.path.dirname(HERE), "examples", "synthetic.yaml")
needs_snakemake = pytest.mark.skipif(not shutil.which("snakemake"), reason="needs snakemake")

PAPER = r"""\documentclass[11pt]{article}
\usepackage{graphicx}
\input{shannon-numbers}
\begin{document}
% an old draft said 9.99 here
Toy events of width 0.18 are shifted by 0.04. The nominal sample gives
$\chi^2/\mathrm{ndof} = \shn{toy_a_m0/nominal/chi2_ndof}$ over \shn{toy_a_m0/nbins} bins,
the shifted one \shn{toy_a_m0/shifted/chi2_ndof} ($q = \shn{toy_a_m0/shifted/q_cmp}$).
\begin{figure}\includegraphics[width=0.8\linewidth]{../results/plots/toy_a_m0.png}\end{figure}
\end{document}
"""


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    if not shutil.which("snakemake"):
        pytest.skip("needs snakemake")
    d = tmp_path_factory.mktemp("adopt") / "study"
    raw = yaml.safe_load(open(SYNTH))
    raw["events"] = 4000
    render.render(raw, str(d))
    subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=d, check=True,
                   capture_output=True)
    (d / "paper").mkdir()
    (d / "paper" / "manuscript.tex").write_text(PAPER)
    return d


def _verify(bundle, *args):
    p = subprocess.run([sys.executable, "-m", "shannon", "verify", str(bundle),
                        "--report", os.devnull, *args], capture_output=True, text=True)
    return p.returncode, p.stdout


@needs_snakemake
def test_macros_generate_the_claims_and_flag_typed_numbers(study):
    r = tex.sync(str(study), "paper/manuscript.tex")
    assert r["used"] == 4 and r["figures"] == 1 and r["claims_ok"]
    assert r["paper"]["unsupported"] == ["0.18"]          # typed, not a result, undeclared
    doc = yaml.safe_load((study / "paper" / "claims.yaml").read_text())
    assert doc["manuscript"] == "paper/manuscript.tex"
    assert {v["macro"] for v in doc["claims"][0]["values"]} == {
        "toy_a_m0/nominal/chi2_ndof", "toy_a_m0/nbins", "toy_a_m0/shifted/chi2_ndof",
        "toy_a_m0/shifted/q_cmp"}
    doc["other_numbers"] = [{"value": "0.18", "why": "width of the toy distribution"}]
    (study / "paper" / "claims.yaml").write_text(yaml.safe_dump(doc, sort_keys=False))
    r = tex.sync(str(study), "paper/manuscript.tex")      # other_numbers survive a re-run
    assert r["paper"]["ok"], r["paper"]
    numbers = (study / "paper" / tex.NUMBERS).read_text()
    assert "\\providecommand{\\shn}" in numbers and "toy_a_m0/nominal/chi2_ndof" in numbers


@needs_snakemake
def test_unknown_macro_key_is_refused(study, tmp_path):
    bad = study / "paper" / "bad.tex"
    bad.write_text(r"\shn{toy_a_m0/nominal/chi2_ndof} and \shn{no/such/value}")
    try:
        with pytest.raises(tex.TexError, match="no/such/value"):
            tex.sync(str(study), "paper/bad.tex")
    finally:
        bad.unlink()
        tex.sync(str(study), "paper/manuscript.tex")


@needs_snakemake
def test_bundle_with_macros_reaches_level_1_and_tampering_drops_it(study, tmp_path):
    tex.sync(str(study), "paper/manuscript.tex")
    b = tmp_path / "bundle"
    export.export(str(study), str(b), title="t", creators=["D, J"], allow_dirty=True)
    rc, out = _verify(b)
    assert rc == 0 and "[PASS] paper: paper/shannon-numbers.tex is exactly" in out, out
    assert "[INFO] level: 1 (numbers)" in out, out

    # a value changed in the generated numbers file: the PDF would show it, the .tex not
    f = b / "study" / "paper" / tex.NUMBERS
    text = f.read_text()
    key = "toy_a_m0/shifted/chi2_ndof}\\endcsname{"
    i = text.index(key) + len(key)
    f.write_text(text[:i] + "1.07" + text[text.index("}", i):])
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "is not what the results generate" in out, out
    assert "[INFO] level: 0" in out, out


@needs_snakemake
def test_result_typed_into_the_tex_is_caught(study, tmp_path):
    tex.sync(str(study), "paper/manuscript.tex")
    b = tmp_path / "bundle"
    export.export(str(study), str(b), title="t", creators=["D, J"], allow_dirty=True)
    f = b / "study" / "paper" / "manuscript.tex"
    f.write_text(f.read_text().replace("The nominal sample", "We find 0.42. The nominal sample"))
    export.write_manifest(str(b))
    rc, out = _verify(b)
    assert rc == 1 and "0.42" in out and "[FAIL] paper" in out, out


def test_tex_layout_and_comments_are_not_numbers(tmp_path):
    text, unknown = claims.expand_tex(
        "% 9.99\n\\includegraphics[width=0.48\\linewidth]{a.png} \\vspace{0.5cm} "
        "x = \\shn{k} and 0.7\\textwidth and 3.14", {"k": "1.35"})
    assert unknown == [] and claims.paper_numbers(text) == ["1.35", "3.14"]


def test_init_writes_a_spec_that_plans():
    text = init.starter("synthetic_generator", study="demo")
    raw = yaml.safe_load(text)
    assert raw["generator"]["plugin"] == "synthetic_generator"
    assert raw["analysis"]["plugin"] == "synthetic_analysis"      # reads synthetic-npz
    assert raw["variants"] == [{"name": "nominal"}] and "# - {name: variant_1" in text
    render._load(raw, {})                                          # parses and validates


def test_init_refuses_what_it_cannot_satisfy():
    from shannon.plugin import SpecError
    with pytest.raises(SpecError, match="unknown setup"):
        init.starter("synthetic_generator", setups=["nope"])
    with pytest.raises(SpecError, match="no setup"):
        init.starter("synthetic_generator", card="x.yml")


def _rep(rows):
    r = verify.Report.__new__(verify.Report)
    r.rows = rows
    return r


def test_levels():
    ok_paper = ("paper", verify.PASS, "the manuscript you gave (--paper): all 3 ...")
    clean = {"framework": {"repo_sha": "abc", "dirty": False, "remote": "r"}, "sources": {}}
    pinned = {"generator": {"image": "g@sha256:1"}, "analysis": {"image": "a@sha256:2"}}
    # no manuscript checked -> 0
    assert verify.level(_rep([("claims", verify.PASS, "c")]), clean, pinned, False)[0] == 0
    # manuscript fails -> 0
    assert verify.level(_rep([("paper", verify.FAIL, "x")]), clean, pinned, False)[0] == 0
    # numbers hold but nothing is pinned -> 1
    draft = {"framework": {"repo_sha": "unknown", "dirty": None}, "sources": {}}
    lvl, why = verify.level(_rep([ok_paper]), draft, {"generator": {}, "analysis": {}}, False)
    assert lvl == 1 and "committed code" in why and "images pinned" in why
    # another check failing keeps it at 1
    assert verify.level(_rep([ok_paper, ("recompute", verify.FAIL, "x")]), clean, pinned,
                        False)[0] == 1
    # everything pinned and passing -> 2
    lvl, why = verify.level(_rep([ok_paper]), clean, pinned, True)
    assert lvl == 2 and "reproduced by your rerun" in why
