"""Check: the nucleon form-factor parameters Achilles reads (paper/nuclear/FormFactors.yml,
the FormFactorFile of every nuclear run card) equal the ChiEFT param card's.

The nuclear cards load both: the param card through Sherpa (ChiEFT's form factors) and
FormFactors.yml through Achilles' own nuclear models (QESpectral, RES_Spectral_Func).
If a nuclear model evaluates any current with Achilles' copy, two values of the same
inputs are in one run. Which model uses which file is not stated in the paper or the
repository; this check only compares the numbers.
"""
import yaml

from common import CARD, params, rel_diff, use_repo_paper_code, write_check

use_repo_paper_code()
from chieft.ufo import read_param_card  # noqa: E402

p = params()
tol = p["tol_ff_match_rel"]
card = {}
for (block, code), v in read_param_card(CARD).items():
    card[(block, code)] = v


def c(block, *codes):
    return [card[(block, (i,))] for i in codes]


ff = yaml.safe_load(open("chieft/paper/nuclear/FormFactors.yml"))
k, z = ff["Kelly"], ff["AxialZExpansion"]
pairs = {
    "Kelly Gep": (k["Gep Params"], c("CHIEFTKELLY", 1, 2, 3, 4)),
    "Kelly Gen": (k["Gen Params"], c("CHIEFTKELLY", 5, 6)),
    "Kelly lambdasq": ([k["lambdasq"]], c("CHIEFTKELLY", 7)),
    "Kelly Gmp": (k["Gmp Params"], c("CHIEFTKELLY", 8, 9, 10, 11)),
    "Kelly Gmn": (k["Gmn Params"], c("CHIEFTKELLY", 12, 13, 14, 15)),
    "Mu Proton": ([k["Mu Proton"]], c("CHIEFTFF", 2)),
    "Mu Neutron": ([k["Mu Neutron"]], c("CHIEFTFF", 3)),
    "zexp tcut": ([z["tcut"]], c("CHIEFTFF", 4)),
    "zexp t0": ([z["t0"]], c("CHIEFTFF", 5)),
    "zexp CC Params": (z["CC Params"], c("CHIEFTZEXP", *range(1, 10))),
    "MaDeltaSq": ([ff["MesonExchangeAxial"]["MaDeltaSq"]], c("CHIEFTFF", 6)),
    "MvSq": ([ff["MesonExchangeVector"]["MvSq"]], c("CHIEFTFF", 11)),
}
diff = {name: {"FormFactors.yml": a, "param_card": b}
        for name, (a, b) in pairs.items()
        if len(a) != len(b) or any(rel_diff(x, y) > tol for x, y in zip(a, b))}
write_check(not diff, {"differ": diff, "compared": sorted(pairs),
                       "achilles_only": {"MesonExchangeAxial ca5norm":
                                         ff["MesonExchangeAxial"]["ca5norm"]}},
            f"every compared entry equal within relative {tol}")
