# 🌊 OceanWatch — Backend API

**Production-grade FastAPI backend for the OceanWatch crowdsourced ocean hazard reporting platform.**

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI (Python 3.12) |
| Database | PostgreSQL 16 + PostGIS 3.4 |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Auth | JWT (access + refresh tokens) |
| Caching | Redis 7 |
| Real-time | WebSockets |
| Validation | Pydantic v2 |
| Media | Local / AWS S3 |
| Containerization | Docker + Docker Compose |

## Architecture

```
app/
├── api/            # Route handlers (auth, reports, alerts, etc.)
├── models/         # SQLAlchemy ORM models
├── schemas/        # Pydantic validation schemas
├── services/       # Business logic layer
├── database/       # DB session + base model
├── middleware/      # Auth, rate limiting, logging
├── utils/          # Security, RBAC, geo, profanity
├── notifications/  # Multi-channel notification engine
├── realtime/       # WebSocket connection manager
├── analytics/      # Data aggregation
├── tasks/          # Background task queue
├── config/         # Environment settings
└── main.py         # FastAPI app entry point
```

## Quick Start

### 1. Infrastructure (Docker)

```bash
# From project root
docker-compose up -d postgres redis
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

### 3. Environment

```bash
copy .env.example .env
# Edit .env with your settings
```

### 4. Run Server

```bash
uvicorn app.main:app --reload --port 8000
```

### 5. Seed Data

```bash
python -m seeds.seed_data
```

### 6. API Docs

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/refresh-token` | Refresh JWT |
| POST | `/api/v1/auth/forgot-password` | Forgot password |
| POST | `/api/v1/auth/reset-password` | Reset password |
| GET | `/api/v1/reports` | Get report feed |
| POST | `/api/v1/reports` | Create report |
| GET | `/api/v1/reports/{id}` | Get single report |
| PATCH | `/api/v1/reports/{id}/validate` | Validate report |
| PATCH | `/api/v1/reports/{id}/fake` | Flag as fake |
| POST | `/api/v1/reports/{id}/repost` | Repost |
| POST | `/api/v1/reports/{id}/forward` | Forward to team |
| GET | `/api/v1/alerts` | List alerts |
| POST | `/api/v1/alerts` | Issue alert |
| GET | `/api/v1/responses` | List responses |
| PATCH | `/api/v1/responses/{id}` | Update response |
| GET | `/api/v1/analytics/dashboard` | Dashboard stats |
| GET | `/api/v1/analytics/heatmap` | GeoJSON heatmap |
| GET | `/api/v1/analytics/trends` | Daily trends |
| GET | `/api/v1/precautions` | Safety guidelines |
| GET | `/api/v1/notifications` | User notifications |
| PATCH | `/api/v1/notifications/read` | Mark read |
| GET | `/api/v1/search/reports` | Advanced search |
| WS | `/ws/{token}` | Real-time updates |

## Test Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@oceanwatch.io | Admin@123 |
| Authority | sharma@coastguard.gov | Authority@123 |
| Response Team | alpha@coastguard.gov | Team@123 |
| Citizen | raju@gmail.com | Citizen@123 |

## WebSocket Events

| Event | Description |
|-------|-------------|
| `new_report` | New hazard report submitted |
| `report_validated` | Report validated by authority |
| `new_alert` | New alert issued |
| `response_update` | Response team status change |
| `notification` | User notification |
| `repost` | Report reposted |
| `severity_changed` | Hazard severity updated |
