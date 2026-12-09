"""Check: the card derived from the manifest equals the card the repository ships, so the
manifest's parameter table is the set of values the paper's runs used.
"""
from common import CARD, SHIPPED_CARD, params, rel_diff, use_repo_paper_code, write_check

use_repo_paper_code()
from chieft.ufo import read_param_card  # noqa: E402

p = params()
tol = p["tol_param_card_rel"]
a, b = read_param_card(SHIPPED_CARD), read_param_card(CARD)
only_a, only_b = sorted(map(str, set(a) - set(b))), sorted(map(str, set(b) - set(a)))
diff = {str(k): [a[k], b[k]] for k in sorted(set(a) & set(b)) if rel_diff(a[k], b[k]) > tol}
write_check(not only_a and not only_b and not diff,
            {"only_in_shipped": only_a, "only_in_derived": only_b,
             "differ_shipped_vs_derived": diff, "entries_compared": len(set(a) & set(b))},
            f"same entries; relative difference <= {tol} for every entry")
