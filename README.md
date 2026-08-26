# TEKLINI AGRIVISION

## AI-Powered Crop Monitoring and Harvest Intelligence

Teklini AgriVision is a Django platform for managing farms and crop batches, capturing image/video monitoring sessions, running replaceable computer-vision models, and turning observations into explainable harvest-readiness predictions.

## Architecture

- `config`: centralized Django settings, URLs, ASGI, and WSGI.
- `apps/farms`: farm, field, crop type, and crop batch data.
- `apps/monitoring`: uploads, processing status, detections, model versions, and predictions.
- `apps/ai_engine`: provider-neutral `VisionModel` protocol and lazy Ultralytics adapter. Long-running work is isolated in `process_session` so Celery can be introduced without changing the API contract.
- `apps/ai_engine/prediction.py`: configurable rule engine using ripeness, confidence, crop age, history, and recorded factors rather than a fixed date mapping.
- `apps/api`: authenticated DRF resources for the domain and monitoring workflow.
- `apps/analytics`: responsive dashboard metrics.
- `apps/reports`: CSV and PDF session reports.

## Setup

Python 3.11+ is recommended.

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. SQLite is the default for local development. Set `DATABASE_URL` to a PostgreSQL connection string in production. Set `MODEL_PATH` to a verified compatible model asset; the included model is documented as unverified provenance.

## Development commands

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
pytest
ruff check .
```

The authenticated API is rooted at `/api/` and includes farms, fields, crop types, crop batches, and monitoring sessions. Start an analysis with `POST /api/monitoring-sessions/<uuid>/analyze/`.

## Audit and attribution

The original prototype was a synchronous webcam/video script using Ultralytics YOLO and OpenCV. Its reusable tracker/model integration has been moved behind the `ai_engine` service boundary. The original Colab notebook, generated report, and video outputs were not application sources and were removed. See `THIRD_PARTY_NOTICES.md` for the documented Laboro Tomato dataset and Ultralytics provenance/licensing caveats. No license or copyright notice was present in the source repository; this project does not claim ownership of third-party code, data, or model weights.
