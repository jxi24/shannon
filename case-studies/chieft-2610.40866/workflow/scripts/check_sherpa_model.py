"""Check: the Sherpa model library installed in this step's image was built, by
sherpa/build_model.sh, from the UFO and the form-factor plugin this workflow declares.

The library cannot be built by a step: build_model.sh installs it into Sherpa's library
directory, outside any declared output, and each step runs in a fresh container. It is
therefore part of the image (environments `sherpa` and `achilles`), and this check is
what ties the image to the declared sources.
"""
import glob
import os

from common import REPO, UFO, params, sha256, write_check

params()
# TODO(unknown): where the image keeps the build tree build_model.sh leaves behind
# (ChiEFT_UFO/.sherpa/, which holds the copied FormFactors.C). No image exists yet, so
# the location is taken from CHIEFT_SHERPA_BUILD, which the image must set.
build = os.environ.get("CHIEFT_SHERPA_BUILD")
if not build or not os.path.isdir(build):
    raise SystemExit("CHIEFT_SHERPA_BUILD is not set to the image's ChiEFT_UFO/.sherpa "
                     "build tree: the check cannot be evaluated (this is not a failure "
                     "of the check, and is not recorded as one)")
declared = {"FormFactors.C": sha256(os.path.join(REPO, "sherpa", "FormFactors.C"))}
installed = {"FormFactors.C": sha256(os.path.join(build, "FormFactors.C"))
             if os.path.exists(os.path.join(build, "FormFactors.C")) else None}
# Sherpa-generate-model also records the UFO it was run on. TODO(unknown): whether it
# keeps a copy of the UFO files in the build tree; compare them if it does.
ufo_same = {}
for f in sorted(glob.glob(os.path.join(UFO, "*.py"))):
    twin = os.path.join(build, "ufo", os.path.basename(f))
    if os.path.exists(twin):
        ufo_same[os.path.basename(f)] = sha256(twin) == sha256(f)
write_check(installed == declared and all(ufo_same.values()),
            {"declared_sha256": declared, "installed_sha256": installed,
             "ufo_files_compared": ufo_same},
            "FormFactors.C in the image's model build tree has the declared sha256")
