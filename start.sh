#!/bin/sh
set -e

# Run migrations
python manage.py migrate --noinput

# Create default superuser if not exists
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(email='manager@test.com').exists() or User.objects.create_superuser(username='manager', email='manager@test.com', password='Manager@#123')"

# Start Gunicorn and Celery worker in the foreground
exec gunicorn core.wsgi:application --bind 0.0.0.0:8000 &
exec celery -A core worker --loglevel=info