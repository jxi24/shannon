# The environment for the custom-code example: Python (which every Shannon step needs)
# and a C++ compiler. The base is pinned by digest; apt packages are not, so for a citable
# study pin them too (a snapshot.debian.org source, or a conda lock as the repo's images do).
FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
RUN apt-get update && apt-get install -y --no-install-recommends g++ \
    && rm -rf /var/lib/apt/lists/*
ENTRYPOINT []
