#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# The tutorial's study with no agent and no MCP server: plan, render, run, report.
#
#   ./workflow.sh WORK_DIR [CORES]
#
# WORK_DIR is the folder setup.sh filled. The spec is spec.yaml beside this script with
# its two image lines replaced by the images setup.sh built on this machine.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WORK=$(cd "${1:?usage: workflow.sh WORK_DIR [CORES]}" && pwd)
CORES=${2:-4}
PY="$WORK/venv/bin/python"
SRC="achilles=$WORK/achilles"

gen=$(docker image inspect shannon-achilles:local --format '{{.Id}}')
ana=$(docker image inspect shannon-nuisance:local --format '{{.Id}}')
sed -e "s#^\(  image: \)shannon-achilles@.*#\1shannon-achilles@$gen#" \
    -e "s#^\(  image: \)shannon-nuisance@.*#\1shannon-nuisance@$ana#" \
    "$HERE/spec.yaml" > "$WORK/spec.yaml"

"$PY" -m shannon plan "$WORK/spec.yaml" --source "$SRC"
"$PY" -m shannon render "$WORK/spec.yaml" --out "$WORK/study" --source "$SRC" --force
(cd "$WORK/study" && PATH="$WORK/venv/bin:$PATH" snakemake --cores "$CORES")
sed -n '/^## Results/,$p' "$WORK/study/results/report.md" | head -60
echo "Report: $WORK/study/results/report.md"
