"""Free-nucleon cross sections with Sherpa (Comix) and the ChiEFT model, constant Delta
width: the repository's free_nucleon/sherpa_scan.py, run with this workflow's param card
and parameters.

    run_sherpa_scan.py photo   -> sherpa_photo.csv  (gamma N -> pi N, four channels)
    run_sherpa_scan.py cc      -> sherpa_cc.csv     (nu_mu N -> mu- N' pi, W cut)

The repository script keeps masses, the W cut, the CC seeds and the photon-beam nucleon
energy as module constants; they are set here from the parameter table before the scan,
so the manifest's values are the ones used. Each Sherpa point runs in a scratch
directory; the run directories (logs included) are kept as sherpa_runs.tar.gz.
"""
import os
import shutil
import sys
import tarfile
import tempfile

import numpy as np

from common import CARD, params, out, use_repo_paper_code

use_repo_paper_code("free_nucleon")
import sherpa_scan as ss  # noqa: E402

kind = sys.argv[1]
p = params()
ss.PARAM_CARD = CARD
ss.MN, ss.MPI0, ss.MPIC, ss.MMU = p["MNucleon"], p["MPi0"], p["MPiP"], p["MMU"]
ss.WCUT = p["W_cut_free_GeV"]
ss.SEEDS = tuple(p["sherpa_cc_seeds"])
# Comix cannot integrate gamma N with the nucleon exactly at rest; the repository gives
# the nucleon a slightly larger energy and maps the photon energy back (sherpa_scan.py).
ss.E_NUCLEON_PHOTO = p["photo_nucleon_beam_energy_GeV"]
ss.REST_FACTOR = (ss.E_NUCLEON_PHOTO + np.sqrt(ss.E_NUCLEON_PHOTO ** 2 - ss.MN ** 2)) / ss.MN
ss.PHOTO = {ch: (t, proc, ss.MPI0 if proc.endswith(" 111") else ss.MPIC)
            for ch, (t, proc, _) in ss.PHOTO.items()}
ss.CC = {ch: (t, proc, ss.MPI0 if proc.endswith(" 111") else ss.MPIC)
         for ch, (t, proc, _) in ss.CC.items()}
# The Sherpa executable: TODO(unknown) its path in the `sherpa` image; the repository
# takes it from $SHERPA (default `Sherpa` on PATH), and so does this step.

scratch = tempfile.mkdtemp()
ss.OUT = scratch
ss.scan(kind)
shutil.copy(os.path.join(scratch, f"sherpa_{kind}.csv"), out(f"sherpa_{kind}.csv"))
with tarfile.open(out("sherpa_runs.tar.gz"), "w:gz") as tf:
    for root, dirs, files in os.walk(os.path.join(scratch, "sherpa_runs")):
        dirs.sort()
        for f in sorted(files):
            path = os.path.join(root, f)
            info = tf.gettarinfo(path, arcname=os.path.relpath(path, scratch))
            info.mtime, info.uid, info.gid, info.uname, info.gname = 0, 0, 0, "", ""
            with open(path, "rb") as fh:
                tf.addfile(info, fh)
shutil.rmtree(scratch)
