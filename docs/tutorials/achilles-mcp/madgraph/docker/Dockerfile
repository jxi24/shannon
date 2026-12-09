# syntax=docker/dockerfile:1
# SPDX-License-Identifier: GPL-3.0-or-later
#
# MadGraph5_aMC@NLO for Shannon pipeline steps. The release tarball is pinned by sha256
# and the base image by digest; nothing is downloaded when a step runs (Shannon runs
# steps with --network none, as your own user, with HOME=/tmp).
#
#   docker build --cpuset-cpus 0-3 -t shannon-madgraph:local docs/tutorials/achilles-mcp/madgraph/docker
#   docker image inspect shannon-madgraph:local --format '{{.Id}}'
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ARG MG_VERSION=3.6.7
ARG MG_SHA256=fd62736191fe01664c651f393c3e667e6aa9b8620d50acbb0190d0da60d255a8

RUN apt-get update \
    && apt-get install -y --no-install-recommends gfortran g++ make curl ca-certificates rsync \
    && rm -rf /var/lib/apt/lists/* \
    && printf 'six==1.17.0 --hash=sha256:4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274\n' \
         > /tmp/req.txt \
    && pip install --no-cache-dir --require-hashes -r /tmp/req.txt && rm /tmp/req.txt

# The tagged release from GitHub, checked against the pinned hash.
RUN curl -sSL -o /tmp/mg5.tar.gz \
      https://github.com/mg5amcnlo/mg5amcnlo/archive/refs/tags/v${MG_VERSION}.tar.gz \
    && echo "${MG_SHA256}  /tmp/mg5.tar.gz" | sha256sum -c - \
    && tar -xzf /tmp/mg5.tar.gz -C /opt && mv /opt/mg5amcnlo-${MG_VERSION} /opt/mg5 \
    && rm /tmp/mg5.tar.gz

# No update checks, no browser, one core per job: a step must not reach the network,
# and a single-core run gives the same events for the same seed.
RUN cp /opt/mg5/input/.mg5_configuration_default.txt /opt/mg5/input/mg5_configuration.txt \
    && printf '%s\n' 'auto_update = 0' 'automatic_html_opening = False' \
         'notification_center = False' 'run_mode = 0' 'nb_core = 1' \
         'fortran_compiler = gfortran' >> /opt/mg5/input/mg5_configuration.txt

# Warm up once at build time: load the SM model (writes its pickles into the install)
# and compile a small process, so a step finds everything already built.
RUN printf '%s\n' 'import model sm' 'generate p p > e+ e-' 'output /tmp/warm' \
      'launch /tmp/warm' 'shower=OFF' 'done' 'set nevents 100' 'set iseed 1' 'done' > /tmp/warm.mg5 \
    && /opt/mg5/bin/mg5_aMC /tmp/warm.mg5 \
    && test -s /tmp/warm/Events/run_01/unweighted_events.lhe.gz \
    && rm -rf /tmp/warm /tmp/warm.mg5 /opt/mg5/py.py \
    && chmod -R a+rwX /opt/mg5

RUN mkdir -p /etc/shannon && python3 - <<'PY'
import json, os
json.dump({"madgraph": {"version": os.environ.get("MG_VERSION", "3.6.7"),
                        "url": "https://github.com/mg5amcnlo/mg5amcnlo",
                        "sha256": "fd62736191fe01664c651f393c3e667e6aa9b8620d50acbb0190d0da60d255a8"}},
          open("/etc/shannon/sources.json", "w"), indent=1)
PY
ENV PATH=/opt/mg5/bin:$PATH
ENTRYPOINT []
