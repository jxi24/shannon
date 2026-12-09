"""The nuclear and electron figures (Figs. 4-7, A6), drawn by the repository's
nuclear/figures.py, or, with `all`, one panel per NUISANCE sample by
nuclear/all_samples.py (including the samples the paper does not show).

    plot_nuclear.py paper <sample json files>
    plot_nuclear.py all   <sample json files>

The repository scripts read results/<sample>.json next to themselves; here they read
the given files through a scratch directory of links.
"""
import json
import os
import shutil
import sys
import tempfile

import matplotlib.pyplot as plt
import yaml

from common import out, use_repo_paper_code

use_repo_paper_code("nuclear")
mode, files = sys.argv[1], sys.argv[2:]
scratch = tempfile.mkdtemp()
os.makedirs(os.path.join(scratch, "results"))
for f in files:
    os.symlink(os.path.abspath(f), os.path.join(scratch, "results", os.path.basename(f)))

if mode == "paper":
    import figures as F  # noqa: E402
    F.HERE, F.PAPER = scratch, os.path.dirname(os.path.abspath(out("x")))
    names = {"figures/nuclear_minerva_pi0": "fig4_minerva_cc1pi0.pdf",
             "figures/nuclear_t2k_pip": "fig5_t2k_cc1pip.pdf",
             "figures/nuclear_microboone_ncpi0": "fig6_microboone_ncpi0.pdf",
             "figures/electron_carbon": "fig7_electron_carbon.pdf",
             "figures_appendix/nuclear_appendix": "figA6_miniboone_minerva.pdf"}
    for stem, (legend_rw, panels) in F.FIGS.items():
        F.make(stem, legend_rw, panels)        # writes <PAPER>/<stem>.pdf
        shutil.move(out(stem + ".pdf"), out(names[stem]))
    for d in ("figures", "figures_appendix"):
        os.rmdir(out(d))
elif mode == "all":
    import all_samples as A  # noqa: E402
    cfg = yaml.safe_load(open(os.path.join(A.HERE, "analyses.yml")))
    labels = {k: tuple(v) for k, v in cfg["labels"].items()}
    for f in files:
        fig = A.draw(json.load(open(f)), labels)
        fig.savefig(out(os.path.basename(f)[:-len(".json")] + ".pdf"),
                    metadata={"CreationDate": None})
        plt.close(fig)
else:
    raise SystemExit(f"unknown mode {mode}")
shutil.rmtree(scratch)
