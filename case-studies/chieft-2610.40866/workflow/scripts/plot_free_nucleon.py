"""The free-nucleon figures, drawn by the repository's free_nucleon/figures.py from this
workflow's scan and table outputs, saved under the paper's figure numbers.

The repository also draws figures_appendix/photoprod_piNDelta_ff (the effect of the
piNDelta form factor), which the paper does not show; it is kept here as
unreported_photoprod_piNDelta_ff.pdf so the record lists it (HVR P14).
"""
import matplotlib.pyplot as plt

from common import out, use_repo_paper_code

use_repo_paper_code("free_nucleon")
import figures as F  # noqa: E402

photo = F.read("results/steps/sherpa_photo/sherpa_photo.csv")
cc = F.read("results/steps/sherpa_cc/sherpa_cc.csv")
variants = F.read("results/steps/tables_photo/photo_curves.csv")
width = F.read("results/steps/tables_cc/running_width_cc.csv")
figs = {
    "fig1_photoprod_channels.pdf": lambda: F.fig_photoprod_channels(photo),
    "fig2_photoprod_pi0p.pdf": lambda: F.fig_photoprod_pi0p(photo, variants),
    "fig3_cc1pi_channels.pdf": lambda: F.fig_cc1pi(cc),
    # fig_lineshape marks W = m_Delta with its own literals MN = 0.938272, MD = 1.209
    "figA3_lineshape.pdf": lambda: F.fig_lineshape(variants),
    "figA4_photoprod_channels_appendix.pdf":
        lambda: F.fig_photoprod_channels_appendix(photo, variants),
    "figA5_cc1pi_appendix.pdf": lambda: F.fig_cc1pi(cc, width),
    "unreported_photoprod_piNDelta_ff.pdf": lambda: F.fig_photoprod_piNDelta_ff(variants),
}
for name, make in figs.items():
    fig = make()
    # No creation date in the file, so the same inputs give the same bytes.
    fig.savefig(out(name), metadata={"CreationDate": None})
    plt.close(fig)
