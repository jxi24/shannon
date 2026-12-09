# syntax=docker/dockerfile:1
# SPDX-FileCopyrightText: 2018-2026 Achilles Developers
# SPDX-License-Identifier: GPL-3.0-or-later
#
# The NUISANCE ANALYSIS image for Shannon studies (incubator): UNPATCHED NUISANCE2 (legacy
# samples + data) and NUISANCE3 (pyNUISANCE). Shannon runs predict/data and the core's
# statistics steps in it, by digest, without network. It holds no generator.
#
#   docker build -t shannon-nuisance:local shannon_nuisance/docker
#
# Behind a TLS-intercepting proxy, pass its CA as a build secret (never stored in the
# image): docker build --secret id=ca_bundle,src=/path/to/ca.crt ...
#
# Reproducibility: the conda environment is installed from an explicit lock (exact
# package URLs + md5), both NUISANCE checkouts are pinned to commits, and HepMC3 is built
# from a source tarball checked against its sha256.
FROM mambaorg/micromamba:2.0.5
USER root
ARG NUISANCE2_SHA=cc78ce01be5198e4aac7e183d462f97e8b5a7997
ARG NUISANCE3_SHA=2c7ea4fa5ada0af9c74514cc338880798c8bb535
ARG HEPMC3_SHA256=e46d5233b0a67d377e43692e3dc2e4d94a61144d10e59955af16fd322b384286

# ROOT, Boost, Eigen, compilers, Python stack. Deliberately NOT pybind11 or HepMC3:
# conda's pybind11 3.x keeps a type registry (internals v12) that pybind11 2.x modules
# such as pyHepMC3 (internals v5) cannot see, so pyNUISANCE could not hand a GenEvent to
# python. NUISANCE3 fetches the pybind11 2.13.6 it asks for, and HepMC3 is built below.
COPY conda-lock.txt /tmp/env.lock
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle REQUESTS_CA_BUNDLE=/run/secrets/ca_bundle GIT_SSL_CAINFO=/run/secrets/ca_bundle CURL_CA_BUNDLE=/run/secrets/ca_bundle; fi; \
    micromamba create -y -p /opt/nuis --file /tmp/env.lock && micromamba clean -a -y \
    && rm -rf /opt/conda/pkgs/*

ENV PATH=/opt/nuisance3/bin:/opt/nuisance2/bin:/opt/hepmc3/bin:/opt/nuis/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    CMAKE_PREFIX_PATH=/opt/hepmc3:/opt/nuis \
    LD_LIBRARY_PATH=/opt/hepmc3/lib:/opt/hepmc3/lib64 \
    CC=/opt/nuis/bin/x86_64-conda-linux-gnu-cc \
    CXX=/opt/nuis/bin/x86_64-conda-linux-gnu-c++ \
    FC=/opt/nuis/bin/x86_64-conda-linux-gnu-gfortran \
    NUISANCE=/opt/nuisance2

# HepMC3 3.3.1 with pyHepMC3. The PyPI sdist is the full source tree (no gitlab.cern.ch).
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle REQUESTS_CA_BUNDLE=/run/secrets/ca_bundle GIT_SSL_CAINFO=/run/secrets/ca_bundle CURL_CA_BUNDLE=/run/secrets/ca_bundle; fi; \
    HEPMC3_SHA256=${HEPMC3_SHA256} python3 - <<'PY'
import hashlib, os, tarfile, urllib.request
url = ("https://files.pythonhosted.org/packages/f7/c5/"
       "9f1df128af9ffb835ea84b70a5cd5181da2bc720ce39d053e16a4d94af6f/hepmc3-3.3.1.tar.gz")
data = urllib.request.urlopen(url).read()
assert hashlib.sha256(data).hexdigest() == os.environ["HEPMC3_SHA256"], "hepmc3 checksum"
open("/tmp/hepmc3.tgz", "wb").write(data)
tarfile.open("/tmp/hepmc3.tgz").extractall("/src")
PY
RUN cmake -S /src/hepmc3-3.3.1 -B /build/h3 -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/opt/hepmc3 -DCMAKE_CXX_STANDARD=17 \
      -DHEPMC3_ENABLE_PYTHON=ON -DHEPMC3_PYTHON_VERSIONS=3.14 \
      -DHEPMC3_Python_SITEARCH314=/opt/hepmc3/python \
      -DHEPMC3_ENABLE_ROOTIO=OFF -DHEPMC3_ENABLE_SEARCH=OFF -DHEPMC3_ENABLE_PROTOBUFIO=OFF \
      -DHEPMC3_BUILD_EXAMPLES=OFF -DHEPMC3_ENABLE_TEST=OFF -DHEPMC3_BUILD_DOCS=OFF \
      -DHEPMC3_INSTALL_INTERFACES=ON -DHEPMC3_BUILD_STATIC_LIBS=OFF \
    && cmake --build /build/h3 -j"$(nproc)" && cmake --install /build/h3 && rm -rf /build/h3

# conda-forge ROOT is a C++23 build and pushes that standard onto its users. There,
# fmt 10 checks format strings at compile time, which NUISANCE's log wrappers (forwarding
# runtime strings) fail; FMT_CONSTEVAL= switches that check off. GCC also flags a
# self-comparison inside fmt 10.2.1 that NUISANCE's -Werror would make fatal.
ARG CXXFLAGS_FIX="-Wno-error=tautological-compare -DFMT_CONSTEVAL="

# NUISANCE2: no generators (Achilles provides the events) but NuHepMC input, which the
# NUISANCE3 legacy record needs (default OFF).
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle REQUESTS_CA_BUNDLE=/run/secrets/ca_bundle GIT_SSL_CAINFO=/run/secrets/ca_bundle CURL_CA_BUNDLE=/run/secrets/ca_bundle; fi; \
    git clone https://github.com/NUISANCEMC/nuisance.git /src/nuisance \
    && git -C /src/nuisance checkout ${NUISANCE2_SHA} \
    && cmake -S /src/nuisance -B /build/n2 -DCMAKE_BUILD_TYPE=Release \
         -DCMAKE_INSTALL_PREFIX=/opt/nuisance2 -DNuHepMC_ENABLED=ON \
         -DCMAKE_POLICY_VERSION_MINIMUM=3.5 "-DCMAKE_CXX_FLAGS=${CXXFLAGS_FIX}" \
    && cmake --build /build/n2 -j"$(nproc)" && cmake --install /build/n2 \
    && rm -rf /build/n2

# NUISANCE3 with the NUISANCE2 legacy interface and python bindings.
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle REQUESTS_CA_BUNDLE=/run/secrets/ca_bundle GIT_SSL_CAINFO=/run/secrets/ca_bundle CURL_CA_BUNDLE=/run/secrets/ca_bundle; fi; \
    git clone https://github.com/NUISANCEMC/nuisance3.git /src/nuisance3 \
    && git -C /src/nuisance3 checkout ${NUISANCE3_SHA} \
    && cmake -S /src/nuisance3 -B /build/n3 -DCMAKE_BUILD_TYPE=Release \
         -DCMAKE_INSTALL_PREFIX=/opt/nuisance3 -DNUISANCE_LEGACY_INTERFACE=ON \
         -DBUILTIN_NuWro=OFF -DNUISANCE_ENABLE_TESTS=OFF \
         -DNuHepMC_CPPUtils_PYTHON_ENABLED=ON -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
         `# Build NUISANCE3's own NuHepMC (with pyNuHepMC, which pyNUISANCE imports)` \
         `# instead of reusing NUISANCE2's installed copy, which has no python module.` \
         -DCMAKE_DISABLE_FIND_PACKAGE_NuHepMC_CPPUtils=ON \
         "-DCMAKE_CXX_FLAGS=${CXXFLAGS_FIX}" \
    && cmake --build /build/n3 -j"$(nproc)" && cmake --install /build/n3 \
    # pyNUISANCE imports pyNuHepMC, which the NuHepMC subproject may build without
    # installing; put it next to pyNUISANCE, and stop here if it was not built at all.
    && f=$(find /opt/nuisance3 /build/n3 -name 'pyNuHepMC*.so' | head -1) \
    && test -n "$f" \
    && { test "$(dirname "$f")" = /opt/nuisance3/python/3.14 || cp "$f" /opt/nuisance3/python/3.14/; } \
    && cp -r /src/nuisance3/data /opt/nuisance3/data \
    && rm -rf /build/n3

# What setup.sh / setup.NUISANCE3.sh / setup.ProSelecta.sh would export.
ENV LD_LIBRARY_PATH=/opt/nuisance3/lib:/opt/nuisance2/lib:/opt/hepmc3/lib:/opt/hepmc3/lib64:/opt/nuis/lib \
    PYTHONPATH=/opt/nuisance3/python/3.14:/opt/nuisance3/python:/opt/nuisance3/lib:/opt/hepmc3/python \
    NUISANCE3_ROOT=/opt/nuisance3 \
    NUISANCEDB=/opt/nuisance3/data/ \
    ProSelecta_ROOT=/opt/nuisance3 \
    ProSelecta_INCLUDE_PATH=/opt/nuis/include:/opt/hepmc3/include:/opt/nuisance3/include

RUN printf '{"nuisance2": {"sha": "%s", "patches": []}, "nuisance3": {"sha": "%s", "patches": []}, "hepmc3": "3.3.1"}\n' \
      ${NUISANCE2_SHA} ${NUISANCE3_SHA} > /opt/nuisance-versions.json \
    && mkdir -p /etc/shannon \
    && printf '{"nuisance2": "%s", "nuisance3": "%s"}\n' ${NUISANCE2_SHA} ${NUISANCE3_SHA} \
         > /etc/shannon/sources.json \
    && python3 -c "import pyNUISANCE, pyHepMC3, numpy, scipy, matplotlib, yaml"
ENTRYPOINT []

# Differences from ghcr.io/achillesgen/achilles-physval:
#  * no convert_event_rates patch: the study's predict step divides by bin width instead
#    and marks those samples in the report;
#  * none of the per-sample fix patches (MicroBooNE CC1Mu0pNp, NCpi0, ElectronData
#    #115/#116 unless upstream already has them at the pinned sha), so those samples
#    can come back empty or wrong.
