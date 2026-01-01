# Django Orders & Returns Management API

This project is a Django REST Framework (DRF) based backend for managing product orders, returns, and their lifecycles with robust state machines and audit logging. It uses Celery and Redis for asynchronous background tasks (invoice generation, refund processing, and simulated email sending).

## Features

- **Order lifecycle with state machine:** Created → Paid → Shipped → Delivered → (Returned/Cancelled)
- **Return request workflow:** Initiated → Approved/Picked Up/Completed/Rejected
- **Audit logging:** All state transitions are logged for traceability.
- **Background tasks:** Invoices, refunds, and emails are processed with Celery.
- **API-driven:** Provides endpoints for all major actions via Django REST Framework.
- **Dockerized:** Easy local setup using Docker and docker-compose.
- **Testing:** Built-in test suite with coverage reporting.

---

## Quickstart

### 1. Requirements

- [Docker](https://www.docker.com/products/docker-desktop) installed
- Alternatively: Python 3.11+, Redis server (for Celery + results)

---

### 2. Clone the Repository

```bash
git clone <your-repo-url>
cd ai-native-assignments/Assignment-2
```

---

### 3. Build and Start the Application

```bash
docker-compose up --build
```
- This builds the Django app, runs database migrations, and starts both:
  - The web server (Django + Gunicorn) at [http://localhost:8000](http://localhost:8000)
  - Celery worker process
  - Redis service on port 6379

Default admin user is auto-created:
- Username: `manager`
- Email: `manager@test.com`
- Password: `Manager@#123`

> You can log in at [http://localhost:8000/admin/](http://localhost:8000/admin/)

---

### 4. API Usage

All API endpoints are namespaced under `/api/` (see `main/urls.py` for details):

- **Order management**
  - `POST /api/orders/` – create an order
  - `POST /api/orders/<id>/pay/` – pay for an order
  - `POST /api/orders/<id>/cancel/` – cancel an order
  - `POST /api/orders/<id>/advance/` – change order state (e.g., to shipped, delivered)

- **Returns workflow**
  - `POST /api/returns/` – initiate a return
  - `POST /api/returns/<id>/advance/` – progress return request state

> All transitions are validated against allowed states (see models and API error responses).
> Audit history is tracked via `StateChangeLog`.

---

## Database Setup

- The database (SQLite by default) is auto-initialized on first run via Docker Compose.
- To apply migrations manually:
  ```bash
  python manage.py migrate
  ```

## Local Development (without Docker)

1. Install Python and requirements:
    ```bash
    python -m venv venv
    source venv/bin/activate  # or venv\Scripts\activate on Windows
    pip install -r requirements.txt
    ```
2. Start Redis server (see [Redis docs](https://redis.io/docs/getting-started/)).
3. Apply migrations:
    ```bash
    python manage.py migrate
    ```
4. Create superuser (if needed).
5. Run the app and worker:
    ```bash
    python manage.py runserver
    celery -A core worker --loglevel=info
    ```

---

## Background Tasks (Celery)

Celery is configured to use Redis as its broker and result backend.
Tasks handled:
- PDF invoice generation when an order ships (`generate_invoice_pdf`)
- Simulated invoice email sending (`simulate_send_invoice_email`)
- Refund processing when a return is completed (`process_refund`)

All tasks are defined in [`main/tasks.py`](main/tasks.py).

---

## Environment Variables

Set via `docker-compose.yml` or in your shell:

- `CELERY_BROKER_URL=redis://redis:6379/0`
- `CELERY_RESULT_BACKEND=redis://redis:6379/0`
- `DJANGO_SETTINGS_MODULE=core.settings`

---

## Running Tests

See [`TESTING.md`](TESTING.md) for coverage and test run instructions.

```bash
coverage run manage.py test
coverage report -m
coverage html  # Generates HTML report at htmlcov/index.html
```

---

## Project Structure

- `main/` — Orders, returns, models, views, serializers, tasks
- `core/` — Django project settings, Celery config, URLs
- `Dockerfile`, `docker-compose.yml` — Deployment setup
- `requirements.txt` — Dependencies

---

## References & Docs

- Django: https://docs.djangoproject.com/en/5.2/
- Django REST Framework: https://www.django-rest-framework.org/
- Celery: https://docs.celeryq.dev/en/stable/
- Redis: https://redis.io/

---

## License

This project is for educational/demo purposes.

