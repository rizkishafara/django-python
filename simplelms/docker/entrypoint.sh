#!/usr/bin/env sh
set -eu

# Migrate
python manage.py migrate --noinput

# Seed sample data (idempotent)
python manage.py seed_sample || true

# Run server
exec python manage.py runserver 0.0.0.0:8000
