#!/bin/sh
# Regenerate ChiEFT_UFO/ and param_card.dat from ChiEFT.fr with the patched FeynRules,
# by evaluating the repository's ExportUFO.nb (repository README, "Regenerating the UFO").
# Writes: ChiEFT_UFO.tar.gz, param_card.dat, ExportUFO.evaluated.nb, export.log.
set -eu
out="$SHANNON_OUT"
mkdir -p "$out"
work=$(mktemp -d)
cp chieft/ChiEFT.fr chieft/ExportUFO.nb "$work/"

# The notebook's first input cell loads FeynRules from $HOME/feynrules-current.
# TODO(unknown): the `feynrules` image must hold FeynRules 2.3.49 (tarball sha256
# 85eddac7b5b61eac772c93df93a0c44bc34f531069985a719fe454f0a54afc81, per the repository
# README) patched with chieft/feynrules/feynrules-2.3.49-chieft.patch at
# $HOME/feynrules-current, and Mathematica 14.3 with a licence. No such image exists; a
# Mathematica licence cannot be part of a public image digest.
patch_sha=$(sha256sum chieft/feynrules/feynrules-2.3.49-chieft.patch | cut -d' ' -f1)
echo "declared FeynRules patch sha256: $patch_sha" > "$out/export.log"
# TODO(unknown): where the image records which patch it applied. Until that is known this
# step cannot confirm the image's FeynRules is the patched one it claims to be.

# NotebookEvaluate needs a front end. TODO(unknown): whether the authors evaluated the
# notebook interactively or headless is not recorded; this is the headless form.
wolframscript -code "UsingFrontEnd[NotebookEvaluate[\"$work/ExportUFO.nb\", InsertResults -> True, EvaluationElements -> All]]" \
    >> "$out/export.log" 2>&1

# Deterministic archive: sorted names, fixed times and owners, no bytecode caches.
rm -rf "$work/ChiEFT_UFO/__pycache__"
tar -C "$work" --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
    -cf - ChiEFT_UFO | gzip -n > "$out/ChiEFT_UFO.tar.gz"
cp "$work/param_card.dat" "$out/param_card.dat"
cp "$work/ExportUFO.nb" "$out/ExportUFO.evaluated.nb"
rm -rf "$work"
