#!/bin/sh
set -eu
umask 027                                   # new files: owner rw, group r, others none
DATA_DIR="${DATA_DIR:-/data}"

python manage.py migrate --noinput
python manage.py collectstatic --noinput    # STATIC_ROOT is $DATA_DIR/static (see settings)
# Caddy has no DAC_OVERRIDE, so static files must be world-readable
chmod -R a+rX "$DATA_DIR/static"

# 2 processes x 4 threads: the diagnostics view probes go2rtc/ping synchronously,
# so a slow probe must not occupy a whole worker. Video never passes through Django.
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:7000 \
  --workers 2 \
  --threads 4 \
  --timeout 120 \
  --worker-tmp-dir /dev/shm \
  --access-logfile - \
  --error-logfile -
