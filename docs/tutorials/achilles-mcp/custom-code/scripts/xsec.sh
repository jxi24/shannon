# Compile the declared source and run it. The binary goes to /tmp, not the output folder,
# which may hold only declared outputs. Arguments come from the spec's `args`.
set -eu
g++ -O2 -std=c++17 -o /tmp/xsec src/xsec.cc
/tmp/xsec "$@" "$SHANNON_OUT/xsec.json"
