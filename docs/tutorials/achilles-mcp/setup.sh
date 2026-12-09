#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# One-time setup for the Achilles + Shannon MCP tutorial (README.md, same folder).
#
#   ./setup.sh /path/to/Achilles [WORK_DIR]
#
# /path/to/Achilles is any git checkout or bare repository of Achilles that has the pinned
# commit (git fetch first if it does not). WORK_DIR defaults to ./work and receives:
#   achilles/  Achilles at the pinned commit with integrations/achilles/achilles-shannon.patch
#   venv/      Shannon, its MCP server, the NUISANCE plugin and the Achilles plugin
#   plugin/    a small package that registers the Achilles plugin without building Achilles
# and builds two images: shannon-achilles:local (generator) and shannon-nuisance:local
# (analysis). It prints the spec lines that pin them.
#
# Needs git, uv, and Docker with BuildKit (Arch: pacman -S docker-buildx). The image
# builds compile Achilles, HepMC3 and NUISANCE. They use half the cores by default so the
# machine stays usable; set BUILD_CPUS (a cpuset, e.g. 0-13) to use more.
set -euo pipefail

ACHILLES_COMMIT=565d6ae48a06bd70d82924c83a506532adf15ce6
REPO_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
ACH_REPO=${1:?usage: setup.sh /path/to/Achilles [WORK_DIR]}
WORK=$(mkdir -p "${2:-work}" && cd "${2:-work}" && pwd)

docker buildx version >/dev/null 2>&1 || {
    echo "Docker BuildKit (buildx) is required: on Arch, sudo pacman -S docker-buildx" >&2
    exit 1; }

# 1. Achilles at the pinned commit, with the Shannon integration (plugin + MCP tools).
if [ ! -d "$WORK/achilles" ]; then
    git -C "$ACH_REPO" worktree add --detach "$WORK/achilles" "$ACHILLES_COMMIT"
    git -C "$WORK/achilles" apply "$REPO_ROOT/integrations/achilles/achilles-shannon.patch"
fi

# 2. Python: Shannon with its MCP server, the incubator (NUISANCE plugin), Snakemake.
[ -d "$WORK/venv" ] || uv venv "$WORK/venv" --python 3.13
PY="$WORK/venv/bin/python"
uv pip install --python "$PY" -e "$REPO_ROOT/shannon[run,mcp]" -e "$REPO_ROOT/incubator"

# 3. The Achilles plugin on the host. Planning and rendering need only its Python module,
#    not a compiled Achilles. Once the patch is merged into Achilles this step becomes
#    `pip install "AchillesGen[shannon]"`.
mkdir -p "$WORK/plugin"
ln -sfn "$WORK/achilles/python/achilles_shannon" "$WORK/plugin/achilles_shannon"
cat > "$WORK/plugin/pyproject.toml" <<'EOF'
[build-system]
requires = ["setuptools>=64"]
build-backend = "setuptools.build_meta"
[project]
name = "achilles-shannon-plugin"
version = "0.0.0"
dependencies = ["pyyaml"]
[project.entry-points."shannon.generators"]
achilles = "achilles_shannon:Plugin"
[tool.setuptools]
packages = ["achilles_shannon"]
EOF
uv pip install --python "$PY" -e "$WORK/plugin"
"$PY" -m shannon plugins

# 4. Images: Achilles (generator) and NUISANCE (analysis), each pinned later by its ID.
BUILD_CPUS=${BUILD_CPUS:-0-$(( ($(nproc) + 1) / 2 - 1 ))}
docker build --cpuset-cpus "$BUILD_CPUS" --build-arg ACHILLES_COMMIT="$ACHILLES_COMMIT" -t shannon-achilles:local \
    "$WORK/achilles/python/achilles_shannon/docker"
docker build --cpuset-cpus "$BUILD_CPUS" -t shannon-nuisance:local "$REPO_ROOT/incubator/shannon_nuisance/docker"

cat <<EOF

Done. Put these in your spec (they work on this machine only; see "Pinning images" in
the tutorial before you export a citable bundle):

generator:
  plugin: achilles
  image: shannon-achilles@$(docker image inspect shannon-achilles:local --format '{{.Id}}')
  sources:
    achilles: {repo: https://github.com/AchillesGen/Achilles.git, commit: $ACHILLES_COMMIT}
analysis:
  plugin: nuisance
  image: shannon-nuisance@$(docker image inspect shannon-nuisance:local --format '{{.Id}}')

Register the MCP server with Claude Code (run from the directory you will work in):

claude mcp add shannon -s project -- "$PY" -m shannon mcp
EOF
