# Dockerfile for Django + Celery + Redis app
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . ./

# Collect static for production use, ignoring missing static if DEBUG
RUN mkdir -p /app/staticfiles
RUN python manage.py collectstatic --noinput || true

CMD ["./start.sh"]


