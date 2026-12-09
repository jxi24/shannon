"""Check: the UFO regenerated from ChiEFT.fr is the UFO the repository ships (and that
every later step uses), and it passes the notebook's own quick checks.

The expectation is stated in spec.yaml (step ufo_regeneration). The quick-check numbers
(vertex and form-factor counts) are those ExportUFO.nb says to expect.
"""
import glob
import os
import re
import tarfile
import tempfile

from common import REPO, UFO, params, rel_diff, write_check

p = params()
src = os.path.join("results", "steps", "export_ufo")
tmp = tempfile.mkdtemp()
with tarfile.open(os.path.join(src, "ChiEFT_UFO.tar.gz")) as tf:
    tf.extractall(tmp)
new = os.path.join(tmp, "ChiEFT_UFO")

shipped = sorted(os.path.basename(f) for f in glob.glob(os.path.join(UFO, "*.py")))
regen = sorted(os.path.basename(f) for f in glob.glob(os.path.join(new, "*.py")))
differ = [f for f in shipped if f in regen
          and open(os.path.join(UFO, f), "rb").read() != open(os.path.join(new, f), "rb").read()]

vtx = open(os.path.join(new, "vertices.py")).read()
ffs = open(os.path.join(new, "form_factors.py")).read()
n_vertices = vtx.count("= Vertex(")
n_ff = ffs.count("= FormFactor(")
junk = vtx.count("Derivative") + vtx.count("HC[")


def card_values(path):
    vals = {}
    for line in open(path):
        m = re.match(r"\s*(\d+)\s+([-+0-9.eE]+)\s+#\s*(\w+)", line)
        if m:
            vals[m.group(3)] = float(m.group(2))
    return vals


a = card_values(os.path.join(REPO, "param_card.dat"))
b = card_values(os.path.join(src, "param_card.dat"))
card_diff = sorted(k for k in set(a) | set(b)
                   if k not in a or k not in b or rel_diff(a[k], b[k]) > 0)

observed = {"files_only_in_shipped": sorted(set(shipped) - set(regen)),
            "files_only_in_regenerated": sorted(set(regen) - set(shipped)),
            "files_that_differ": differ, "vertices": n_vertices, "form_factors": n_ff,
            "derivative_or_HC_left": junk, "param_card_entries_that_differ": card_diff}
passed = (not observed["files_only_in_shipped"] and not observed["files_only_in_regenerated"]
          and not differ and n_vertices == p["ufo_expected_vertices"]
          and n_ff == p["ufo_expected_form_factors"] and junk == 0 and not card_diff)
write_check(passed, observed,
            "byte-identical *.py, identical card values, counts as in ExportUFO.nb")
