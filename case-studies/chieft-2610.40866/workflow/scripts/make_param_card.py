"""Write the param card every physics step uses, from the manifest's parameter table.

The repository's param_card.dat is the template (its layout and the entries no
parameter covers); each external UFO parameter's value is replaced by the value of the
parameter of the same name. The four Delta widths of the UFO (WDeltaPP, WDeltaP,
WDelta0, WDeltaM) are one physical input, the parameter WDelta.
"""
import re

from common import SHIPPED_CARD, UFO, out, params, use_repo_paper_code

use_repo_paper_code()
from chieft.ufo import load_ufo  # noqa: E402

p = params()
DELTA_WIDTHS = ("WDeltaPP", "WDeltaP", "WDelta0", "WDeltaM")
P, _, _ = load_ufo(UFO)
by_code = {}
for par in P.all_parameters:
    if par.nature == "external":
        name = "WDelta" if par.name in DELTA_WIDTHS else par.name
        by_code[(par.lhablock.upper(), tuple(par.lhacode))] = name

missing = sorted(set(by_code.values()) - set(p))
if missing:
    raise SystemExit(f"external UFO parameters with no manifest parameter: {missing}")

lines, block, used = [], None, set()
for line in open(SHIPPED_CARD):
    body = line.split("#")[0].split()
    if body and body[0].upper() == "BLOCK":
        block = body[1].upper()
    elif body and body[0].upper() == "DECAY":
        block = None
        key = ("DECAY", (int(body[1]),))
        if key in by_code and len(body) == 3:
            line = re.sub(r"^(DECAY\s+\d+\s+)\S+", lambda m: m.group(1) + "%e"
                          % p[by_code[key]], line)
            used.add(by_code[key])
    elif body and block is not None and len(body) >= 2:
        key = (block, tuple(int(x) for x in body[:-1]))
        if key in by_code:
            line = re.sub(r"^(\s*(?:\d+\s+)+)\S+", lambda m: m.group(1) + "%e"
                          % p[by_code[key]], line)
            used.add(by_code[key])
    lines.append(line)

unused = sorted(set(by_code.values()) - used)
if unused:
    raise SystemExit(f"parameters with no line in the card template: {unused}")
with open(out("param_card.dat"), "w") as fh:
    fh.writelines(lines)
