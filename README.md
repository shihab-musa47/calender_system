# 📅 Meeting Scheduler API

A production-grade backend service for managing meetings with automatic conflict detection, participant management, and ICS calendar export capabilities.

## ✨ Features

- **User Management**: Create, read, update, and delete user profiles
- **Meeting Management**: Full CRUD operations for meetings with organizer and participant tracking
- **Conflict Detection**: Automatic detection of scheduling conflicts when creating/updating meetings or adding participants
- **Calendar Export**: Export meetings as RFC 5545 compliant ICS calendar files
- **Async Notifications**: Background task notifications for meeting events and participant additions
- **Pagination Support**: Efficient pagination for list endpoints
- **Data Validation**: Comprehensive input validation using Pydantic
- **RESTful API**: Clean, documented REST API with OpenAPI/Swagger documentation
- **Docker Support**: Complete Docker and Docker Compose configuration for easy deployment
- **Database Migrations**: Alembic-based version-controlled database migrations

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────┐
│           FastAPI Application                    │
├─────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │  Users   │  │ Meetings │  │ Participants │  │
│  │ Router   │  │  Router  │  │   Router     │  │
│  └──────────┘  └──────────┘  └──────────────┘  │
├─────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐            │
│  │   Conflict   │  │     ICS      │  Notif.   │
│  │   Checker    │  │  Generator   │  Service  │
│  └──────────────┘  └──────────────┘            │
├─────────────────────────────────────────────────┤
│        SQLAlchemy ORM Layer                      │
│   (Users, Meetings, MeetingParticipants)        │
├─────────────────────────────────────────────────┤
│   SQLite / PostgreSQL Database                  │
└─────────────────────────────────────────────────┘
```

## 📊 Database Schema

```
┌─────────────────┐
│     users       │
├─────────────────┤
│ id (UUID) [PK]  │
│ email [UNIQUE]  │
│ full_name       │
│ is_active       │
│ created_at      │
│ updated_at      │
└─────────────────┘
        │
        │ organizes (1:N)
        │
        ▼
┌──────────────────────────┐
│       meetings           │
├──────────────────────────┤
│ id (UUID) [PK]           │
│ title                    │
│ description              │
│ start_time               │
│ end_time                 │
│ location                 │
│ organizer_id (FK)        │
│ created_at               │
│ updated_at               │
└──────────────────────────┘
        │
        │ has (M:N)
        │
        ▼
┌──────────────────────────┐
│ meeting_participants     │
├──────────────────────────┤
│ id (UUID) [PK]           │
│ meeting_id (FK)          │
│ user_id (FK)             │
│ created_at               │
└──────────────────────────┘
        │
        │ joins
        │
        ▼
┌─────────────────┐
│     users       │
└─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- PostgreSQL (optional, defaults to SQLite)

### Installation - Local Setup

1. **Clone the repository**:
```bash
cd meeting-scheduler
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Create `.env` file** from template:
```bash
cp .env.example .env
```

5. **Initialize database**:
```bash
python -m alembic upgrade head
```

6. **Run the server**:
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Installation - Docker

1. **Build and start services**:
```bash
docker-compose up -d
```

2. **Run migrations** (if needed):
```bash
docker-compose exec api python -m alembic upgrade head
```

3. **Access the API**:
```bash
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# PostgreSQL: localhost:5432
```

## 📚 API Documentation

Interactive API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

### Core Endpoints

#### Users

```bash
# List all users (paginated)
GET /api/v1/users?skip=0&limit=10

# Create a new user
POST /api/v1/users
Content-Type: application/json
{
  "email": "user@example.com",
  "full_name": "John Doe"
}

# Get user by ID
GET /api/v1/users/{user_id}

# Update user
PUT /api/v1/users/{user_id}
{
  "full_name": "Jane Doe"
}

# Delete user
DELETE /api/v1/users/{user_id}
```

#### Meetings

```bash
# List all meetings (paginated)
GET /api/v1/meetings?skip=0&limit=10

# Create a new meeting
POST /api/v1/meetings
{
  "title": "Team Meeting",
  "description": "Weekly sync",
  "start_time": "2024-01-15T10:00:00",
  "end_time": "2024-01-15T11:00:00",
  "location": "Conference Room A",
  "organizer_id": "550e8400-e29b-41d4-a716-446655440000"
}

# Get meeting by ID
GET /api/v1/meetings/{meeting_id}

# Update meeting
PUT /api/v1/meetings/{meeting_id}
{
  "title": "Updated Meeting Title"
}

# Export meeting as ICS
GET /api/v1/meetings/{meeting_id}/export

# Delete meeting
DELETE /api/v1/meetings/{meeting_id}
```

#### Participants

```bash
# Add participant to meeting
POST /api/v1/participants
{
  "meeting_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "660e8400-e29b-41d4-a716-446655440001"
}

# Remove participant from meeting (by participant ID)
DELETE /api/v1/participants/{participant_id}

# Remove participant from meeting (by IDs)
DELETE /api/v1/participants/meeting/{meeting_id}/user/{user_id}
```

### Error Responses

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful GET/PUT request
- `201 Created`: Successful POST request
- `204 No Content`: Successful DELETE request
- `400 Bad Request`: Invalid input data
- `404 Not Found`: Resource not found
- `409 Conflict`: Scheduling conflict detected
- `500 Internal Server Error`: Server error

### Example Error Response

```json
{
  "detail": {
    "message": "Scheduling conflict detected",
    "conflicts": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Weekly Team Standup",
        "start": "2024-01-15T10:00:00",
        "end": "2024-01-15T11:00:00"
      }
    ]
  }
}
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_users.py

# Run specific test
pytest tests/test_users.py::test_create_user
```

## 🔒 Design Decisions & Security

### Key Decisions

1. **SQLAlchemy ORM**: Chosen for type safety, relationship management, and database abstraction
2. **Pydantic Validation**: Automatic request validation and OpenAPI schema generation
3. **UUID Primary Keys**: Better for distributed systems and data federation
4. **Soft Conflicts Only**: Tracks organizational conflicts; doesn't prevent overlapping personal time blocks
5. **Background Tasks**: Uses FastAPI BackgroundTasks for simulated notifications (no external queue needed initially)
6. **SQLite Default**: Development-friendly, easily switchable to PostgreSQL via environment variable
7. **Alembic Migrations**: Version control for schema changes with automatic migration tracking

### Security Considerations

- **Input Validation**: All inputs validated via Pydantic schemas
- **SQL Injection Prevention**: SQLAlchemy parameterized queries used throughout
- **CORS Middleware**: Configurable CORS origins in `.env`
- **Email Validation**: Built-in email format validation
- **UUID Usage**: Prevents sequential ID enumeration attacks

### Future Security Enhancements

- JWT authentication
- Role-based access control (RBAC)
- Rate limiting
- Request signing for API calls
- Audit logging for all modifications

## 📋 Database Migrations

### Running Migrations

```bash
# Upgrade to latest migration
alembic upgrade head

# Upgrade to specific migration
alembic upgrade 002

# Downgrade one migration
alembic downgrade -1

# Create new migration
alembic revision --autogenerate -m "Description of changes"
```

### Migration Files

- `001_initial_users.py`: Creates users table
- `002_create_meetings.py`: Creates meetings table with relationships
- `003_create_meeting_participants.py`: Creates join table for many-to-many relationship

## 🐛 cURL Examples

### Create a User

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "full_name": "Alice Johnson"
  }'
```

### Create a Meeting

```bash
curl -X POST http://localhost:8000/api/v1/meetings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q1 Planning",
    "description": "Quarterly planning session",
    "start_time": "2024-01-20T14:00:00",
    "end_time": "2024-01-20T15:00:00",
    "location": "Board Room",
    "organizer_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

### Add Participant to Meeting

```bash
curl -X POST http://localhost:8000/api/v1/participants \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "550e8400-e29b-41d4-a716-446655440001",
    "user_id": "550e8400-e29b-41d4-a716-446655440002"
  }'
```

### Export Meeting as ICS

```bash
curl -X GET http://localhost:8000/api/v1/meetings/550e8400-e29b-41d4-a716-446655440001/export \
  -H "Accept: text/calendar" \
  -o meeting.ics
```

### List Users with Pagination

```bash
curl -X GET "http://localhost:8000/api/v1/users?skip=0&limit=10" \
  -H "Accept: application/json"
```

## ⚙️ Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Application settings
DEBUG=false
APP_TITLE=Meeting Scheduler API
APP_VERSION=1.0.0

# Database
DATABASE_URL=sqlite:///./meeting_scheduler.db
# For PostgreSQL: DATABASE_URL=postgresql://user:password@localhost:5432/meeting_scheduler

# CORS settings
CORS_ORIGINS=http://localhost,http://localhost:3000,http://localhost:8080
CORS_ALLOW_CREDENTIALS=true

# API settings
API_PREFIX=/api/v1
```

## 📦 Dependencies

- **fastapi**: Modern web framework
- **uvicorn**: ASGI application server
- **sqlalchemy**: SQL toolkit and ORM
- **pydantic**: Data validation using Python annotations
- **alembic**: Database schema migration tool
- **ics**: RFC 5545 calendar format support
- **pytest**: Testing framework

## 🚀 Production Deployment

### Recommended Setup

1. **Use PostgreSQL** instead of SQLite:
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/meeting_scheduler
```

2. **Environment-specific configuration**:
```bash
DEBUG=false
LOG_LEVEL=info
```

3. **Container Orchestration**:
   - Use Kubernetes for scaling
   - Configure resource limits
   - Set up health checks

4. **Monitoring & Logging**:
   - Integrate with ELK stack or Datadog
   - Set up error tracking (Sentry)
   - Configure log aggregation

5. **Database**:
   - Enable automated backups
   - Configure replication
   - Monitor performance

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

### Database Connection Error

```bash
# Check database URL in .env
cat .env | grep DATABASE_URL

# Test connection
python -c "from app.database import engine; engine.connect()"
```

### Alembic Migration Issues

```bash
# Check migration history
alembic current
alembic history

# Reset (development only)
alembic downgrade base
alembic upgrade head
```

## 📝 Assumptions & Limitations

### Assumptions

1. Users are uniquely identified by email
2. One user can organize multiple meetings
3. One user can participate in multiple meetings
4. Meeting times are in UTC (ISO 8601 format)
5. Conflicts checked only for organized and participated meetings
6. Notifications are simulated (logged); production would integrate with email service

### Limitations

1. No authentication/authorization layer (future enhancement)
2. Notifications are in-process background tasks (use Celery/Redis for production)
3. No soft-delete support (permanent deletion)
4. No meeting recurrence/repeat patterns
5. No timezone handling (all times assumed UTC)
6. No meeting room capacity management
7. No calendar publishing/sharing features

## 🚧 Future Improvements

1. **Authentication & Authorization**
   - JWT-based authentication
   - OAuth2 integration
   - Role-based access control

2. **Enhanced Notifications**
   - Email notifications via SMTP
   - Slack/Teams integration
   - SMS alerts
   - Push notifications

3. **Advanced Features**
   - Recurring meetings
   - Meeting templates
   - Attendee availability suggestions
   - Timezone support
   - Video conference links

4. **Integrations**
   - Google Calendar sync
   - Outlook Calendar sync
   - Slack commands
   - Teams integration

5. **Performance**
   - Redis caching for frequent queries
   - Database query optimization
   - Elasticsearch for full-text search

6. **Monitoring**
   - Application performance monitoring (APM)
   - Distributed tracing
   - Real-time alerting

## 📄 License

MIT License - See LICENSE file for details

## 👥 Contributing

Contributions are welcome! Please follow these guidelines:

1. Create a feature branch
2. Write tests for new functionality
3. Ensure all tests pass
4. Submit a pull request

## 📞 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI, SQLAlchemy, and Python 3.11+**
