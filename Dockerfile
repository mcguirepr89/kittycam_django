# Commit this file to the kittycam_django repo root (next to manage.py).
# Pin the exact Python patch release once you know it (see CUTOVER.md, step 0.4).
ARG PYTHON_VERSION=3.11
FROM python:${PYTHON_VERSION}-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# No system packages needed: Pillow and cryptography ship manylinux wheels (incl. aarch64).
# The slim image has no compiler, so a pip step that tries to build from source fails loudly.

# Install system CA certificates
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Trust the private Caddy CA
COPY go2rtc-caddy-root.crt \
    /usr/local/share/ca-certificates/go2rtc-caddy-root.crt

RUN update-ca-certificates

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . /app/
RUN chmod +x /app/entrypoint.sh

EXPOSE 7000
ENTRYPOINT ["/app/entrypoint.sh"]
