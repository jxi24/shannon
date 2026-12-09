# SPDX-License-Identifier: GPL-3.0-or-later
"""The forgery fuzzer: a short run in the test suite; the long one runs nightly in CI."""
import json
import shutil

import pytest

from shannon import fuzz

needs_snakemake = pytest.mark.skipif(not shutil.which("snakemake"), reason="needs snakemake")


@needs_snakemake
def test_every_mutator_behaves_as_declared(tmp_path):
    n = 2 * len(fuzz.MUTATORS)  # round-robin: every mutator at least once
    rc = fuzz.main(["--cases", str(n), "--bases", "1", "--seed", "20261114",
                    "--rerun", "all", "--out", str(tmp_path / "out")])
    report = json.loads((tmp_path / "out" / "fuzz-report.json").read_text())
    assert rc == 0 and report["failures"] == 0, report["table"]
    assert set(report["table"]) == set(fuzz.MUTATORS)
    # the two self-consistent forgeries are known limits statically, caught by a rerun
    for name in ("forged_predictions", "swapped_input_thorough"):
        assert set(report["table"][name]["static"]) == {"known limit"}
        assert set(report["table"][name]["rerun"]) == {"ok"}


@needs_snakemake
def test_fuzzer_notices_a_missing_check(tmp_path, monkeypatch):
    """If verify stopped recomputing the statistics, the fuzzer must fail."""
    real = fuzz.run_verify

    def without_recompute(bundle, rerun, cores, paper=None):
        got = real(bundle, rerun, cores, paper)
        got["failed_checks"] = [c for c in got["failed_checks"] if c != "recompute"]
        got["passed"] = not got["failed_checks"]
        return got

    monkeypatch.setattr(fuzz, "run_verify", without_recompute)
    rc = fuzz.main(["--cases", "4", "--bases", "1", "--seed", "3", "--rerun", "none",
                    "--only", "consistent_edit", "--out", str(tmp_path / "out")])
    assert rc == 1
    assert (tmp_path / "out" / "failures").is_dir()
