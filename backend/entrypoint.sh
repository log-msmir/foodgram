#!/bin/bash
python manage.py migrate --noinput
python manage.py import_csv
python manage.py sqlsequencereset food users | python manage.py dbshell
python manage.py collectstatic --noinput
exec "$@"