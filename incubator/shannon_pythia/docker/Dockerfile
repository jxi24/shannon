# syntax=docker/dockerfile:1
# SPDX-License-Identifier: GPL-3.0-or-later
#
# The Pythia image for Shannon studies (incubator). Toolchain from an explicit conda lock
# (exact URL + md5 per package). Shannon runs its pythia steps in this image, by digest,
# without network.
#
#   docker build -t shannon-pythia:local shannon_pythia/docker
#   docker image inspect shannon-pythia:local --format '{{.Id}}'
#
# Behind a TLS-intercepting proxy: --secret id=ca_bundle,src=/path/to/ca.crt
FROM mambaorg/micromamba:2.0.5@sha256:8d0d4cad074afe3ac93b58dce88bd2659153d3fa6de3a6968f501710e8d3c832
USER root
COPY conda-lock.txt /etc/shannon/conda-lock.txt
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle REQUESTS_CA_BUNDLE=/run/secrets/ca_bundle; fi; \
    micromamba create -y -p /opt/env --file /etc/shannon/conda-lock.txt \
    && micromamba clean -a -y && rm -rf /opt/conda/pkgs/*
ENV PATH=/opt/env/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    PYTHIA8DATA=/opt/env/share/Pythia8/xmldoc
COPY pythia-hepmc-run.cc /opt/env/src/pythia-hepmc-run.cc
RUN $(ls /opt/env/bin/*-conda-linux-gnu-c++ | head -1) -O2 -std=c++17 \
      /opt/env/src/pythia-hepmc-run.cc -o /opt/env/bin/pythia-hepmc-run \
      -I/opt/env/include -L/opt/env/lib -lpythia8 -lHepMC3 -Wl,-rpath,/opt/env/lib \
    && echo '{}' > /etc/shannon/sources.json \
    && python3 -c "import numpy, yaml"
ENTRYPOINT []
