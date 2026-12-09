# SPDX-License-Identifier: GPL-3.0-or-later
"""Host-side conformance of the incubator plugins (no images needed)."""
import pytest
from shannon import conformance


@pytest.mark.parametrize("role,name", [("generator", "pythia"), ("analysis", "rivet"),
                                       ("analysis", "nuisance")])
def test_host_conformance(role, name):
    res = conformance.Result()
    if role == "generator":
        conformance.generator_host(name, {}, res)
    else:
        conformance.analysis_host(name, res)
    assert res.ok, [r for r in res.rows if not r[1]]
