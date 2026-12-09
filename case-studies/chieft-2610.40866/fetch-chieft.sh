#!/bin/sh
# The spec's inputs under workflow/chieft/ are files of the public ChiEFT repository,
# unchanged. They are not copied here: fetch them at the commit the spec pins.
set -e
cd "$(dirname "$0")/workflow"
COMMIT=867c853c7b4a8ce9932a8677c3184e4385b74049
if [ ! -d chieft/.git ]; then
  git clone https://github.com/AchillesGen/chieft.git chieft
fi
git -C chieft checkout --quiet "$COMMIT"
echo "workflow/chieft is at $COMMIT"
