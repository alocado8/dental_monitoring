# AI Oral Twin - Backend System

A medical IoT system for dental health monitoring using AI-powered video analysis.

## Architecture

**"Dumb Client, Smart Cloud" with Async Processing**

- **API Service (FastAPI):** Handles authentication, metadata, and presigned upload URLs
- **Worker Service (Celery):** Processes video against baseline 3D models
- **Broker (Redis):** Message queue for async tasks
- **Database (PostgreSQL):** Stores users, T0 models, and scan results

## Tech Stack

- Python 3.11
- FastAPI + Uvicorn
- SQLModel (SQLAlchemy + Pydantic)
- Celery + Redis
- PostgreSQL
- Docker & Docker Compose

## Project Structure

```
.
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI entry point
│   │   ├── models.py        # SQLModel database tables
│   │   ├── schemas.py       # Pydantic request/response models
│   │   ├── database.py      # Database connection logic
│   │   ├── api.py           # API endpoints
│   │   └── config.py        # Configuration
│   └── worker/
│       ├── __init__.py
│       ├── celery_app.py    # Celery configuration
│       └── tasks.py         # Background tasks
```

## Quick Start

### 1. Start all services

```bash
docker-compose up --build
```

This will start:
- PostgreSQL (port 5432)
- Redis (port 6379)
- FastAPI web server (port 8000)
- Celery worker

### 2. Access the API

- API Documentation: http://localhost:8000/docs
- Root endpoint: http://localhost:8000
- Health check: http://localhost:8000/api/v1/health

### 3. Test the workflow

#### Step 1: Create a test user

```bash
docker-compose exec web python -c "
from sqlmodel import Session
from app.database import engine
from app.models import User

with Session(engine) as session:
    user = User(email='test@example.com', full_name='Test User')
    session.add(user)
    session.commit()
    session.refresh(user)
    print(f'Created user with ID: {user.id}')
"
```

#### Step 2: Initialize a scan

```bash
curl -X POST http://localhost:8000/api/v1/scan/init \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "t0_model_id": null
  }'
```

Response:
```json
{
  "scan_id": 1,
  "presigned_upload_url": "https://mock-s3-bucket.s3.amazonaws.com/uploads/1/video.mp4?signature=mock",
  "expires_in": 3600
}
```

#### Step 3: Trigger scan processing

```bash
curl -X POST http://localhost:8000/api/v1/scan/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "scan_id": 1,
    "video_url": "https://mock-s3-bucket.s3.amazonaws.com/uploads/1/video.mp4"
  }'
```

Response:
```json
{
  "scan_id": 1,
  "celery_task_id": "abc-123-def-456",
  "status": "PENDING",
  "message": "Scan processing initiated"
}
```

#### Step 4: Check scan status

```bash
curl http://localhost:8000/api/v1/scan/1
```

Response (after processing):
```json
{
  "scan_id": 1,
  "user_id": 1,
  "status": "COMPLETED",
  "result": {
    "scan_id": 1,
    "metrics": {
      "plaque_coverage_percentage": 23.5,
      "gum_health_score": 8.2,
      "areas_of_concern": [...]
    },
    "recommendations": [...]
  },
  "created_at": "2025-11-26T10:00:00",
  "completed_at": "2025-11-26T10:00:05"
}
```

## API Endpoints

### Health Check
```
GET /api/v1/health
```

### Initialize Scan
```
POST /api/v1/scan/init
Body: {"user_id": 1, "t0_model_id": null}
```

### Trigger Scan Processing
```
POST /api/v1/scan/trigger
Body: {"scan_id": 1, "video_url": "..."}
```

### Get Scan Status
```
GET /api/v1/scan/{scan_id}
```

## Database Models

### User
- Email, full name, active status
- Timestamps

### T0Model
- Baseline 3D model for each user
- Reference for comparison

### ScanTask
- Tracks scan processing workflow
- Status: PENDING → PROCESSING → COMPLETED/FAILED
- Stores results as JSON

## Development

### View logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
docker-compose logs -f worker
```

### Access database

```bash
docker-compose exec db psql -U postgres -d ai_oral_twin
```

### Run migrations (when needed)

```bash
docker-compose exec web alembic revision --autogenerate -m "description"
docker-compose exec web alembic upgrade head
```

### Stop services

```bash
docker-compose down

# Remove volumes
docker-compose down -v
```

## Production Considerations

1. **Authentication:** Add JWT-based auth to API endpoints
2. **S3 Integration:** Replace mock presigned URLs with real AWS S3
3. **Video Processing:** Implement OpenCV + Open3D analysis
4. **Rate Limiting:** Add rate limiting to API
5. **Monitoring:** Add Prometheus + Grafana
6. **Secrets:** Use environment variables or secrets manager
7. **HTTPS:** Configure SSL/TLS certificates
8. **CORS:** Restrict allowed origins

## License

Proprietary - All rights reserved
