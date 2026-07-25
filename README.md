# 🚀 E-Cell Backend API

A production-ready, async RESTful API built for an Entrepreneurship Cell (E-Cell) platform. Powered by **Python 3.12+**, **FastAPI**, **SQLAlchemy 2.0 (Async)**, **PostgreSQL**, **Pydantic v2**, and **JWT Authentication**.

---

## 🏗️ Project Architecture

```
backend/
├── app/
│   ├── api/             # API Router endpoints (auth, users, events, registrations)
│   ├── core/            # App configuration, security, JWT auth dependencies
│   ├── db/              # SQLAlchemy engine, session maker, Base, ORM models
│   ├── dependencies/    # Reusable FastAPI dependencies (e.g. pagination)
│   ├── middleware/      # Global exception & validation error handlers
│   ├── repositories/    # Database repository layer (DB queries)
│   ├── schemas/         # Pydantic v2 validation & response schemas
│   ├── services/        # Business logic layer
│   ├── utils/           # Helper utilities
│   └── main.py          # FastAPI application entry point
├── migrations/          # Alembic database migration environment
├── tests/               # Pytest test suite (42 automated async tests)
├── Dockerfile           # Multi-stage production container build
├── docker-compose.yml   # Multi-container orchestration (FastAPI + PostgreSQL)
├── .env.example         # Template environment configuration
└── requirements.txt     # Locked project dependencies
```

---

## 🛠️ Prerequisites & Setup Guide

### 1. Requirements
- **Python 3.12+**
- **PostgreSQL 14+** (or Docker)
- **Git**

### 2. Local Virtual Environment Setup
```bash
# Navigate to backend directory
cd backend

# Create Python 3.12 virtual environment
python3.12 -m venv venv

# Activate virtual environment
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate          # Windows

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and adjust settings:
```bash
cp .env.example .env
```

`.env` configuration keys:
```ini
DATABASE_URL=postgresql+asyncpg://ecell_user:ecell_pass@localhost:5432/ecell_db
JWT_SECRET_KEY=super-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
RATE_LIMIT=100/minute

# Optional Email SMTP Settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 4. Run Database Migrations
```bash
# Apply migrations to create database tables
alembic upgrade head
```

### 5. Start Development Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- **API Docs (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🐳 Docker Deployment Setup

Run the full stack (PostgreSQL + FastAPI server) in isolated containers:

```bash
# Build and start services
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop services
docker-compose down
```

---

## 🧪 Running Automated Tests

The test suite uses an in-memory SQLite database (`aiosqlite`), so tests run without requiring a live PostgreSQL instance.

```bash
# Run all tests
python -m pytest tests/ -v

# Run a specific test file
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_events.py -v
python -m pytest tests/test_registrations.py -v
python -m pytest tests/test_users.py -v
```

---

## 📖 Complete API Reference & Request Structures

All requests requiring authentication must include the `Authorization` header:
`Authorization: Bearer <your_access_token>`

---

### 🔑 1. Authentication Routes (`/auth`)

#### `POST /auth/register` — Register User
Creates a new user account (Default Role: `Student`).

- **Request Body**:
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "StrongPassword@123",
  "phone": "+1234567890",
  "college": "XYZ Institute of Technology",
  "branch": "Computer Science",
  "year": 3
}
```
- **Response (201 Created)**:
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "college": "XYZ Institute of Technology",
  "branch": "Computer Science",
  "year": 3,
  "role": "Student",
  "profile_picture": null,
  "is_active": true,
  "created_at": "2026-07-25T10:00:00Z",
  "updated_at": "2026-07-25T10:00:00Z"
}
```
- **cURL Example**:
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","password":"StrongPassword@123"}'
```

---

#### `POST /auth/login` — User Login
Authenticates credentials and returns JWT tokens.

- **Request Body**:
```json
{
  "email": "john@example.com",
  "password": "StrongPassword@123"
}
```
- **Response (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1Ni...",
  "refresh_token": "eyJhbGciOiJIUzI1Ni...",
  "token_type": "bearer"
}
```
- **cURL Example**:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"StrongPassword@123"}'
```

---

#### `POST /auth/refresh` — Refresh Access Token
Exchanges a valid refresh token for a new token pair.

- **Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1Ni..."
}
```
- **Response (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1Ni...",
  "refresh_token": "eyJhbGciOiJIUzI1Ni...",
  "token_type": "bearer"
}
```

---

#### `GET /auth/me` — Get Current User
Returns profile of authenticated user.

- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: `UserResponse` object

---

#### `PUT /auth/change-password` — Change Password
Updates the authenticated user's password.

- **Headers**: `Authorization: Bearer <access_token>`
- **Request Body**:
```json
{
  "current_password": "StrongPassword@123",
  "new_password": "NewSecretPassword@456"
}
```
- **Response (200 OK)**:
```json
{
  "detail": "Password changed successfully"
}
```

---

#### `POST /auth/logout` — Logout
Blacklists the current access token.

- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
```json
{
  "detail": "Logged out successfully"
}
```

---

### 👤 2. User Profile Routes (`/users`)

#### `GET /users/me` — Get Profile
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: Returns profile of current user.

#### `PUT /users/me` — Update Profile
- **Headers**: `Authorization: Bearer <access_token>`
- **Request Body**:
```json
{
  "name": "John Updated",
  "phone": "+9876543210",
  "college": "ABC Engineering College",
  "branch": "Information Technology",
  "year": 4,
  "profile_picture": "https://example.com/avatar.jpg"
}
```
- **Response (200 OK)**: Updated `UserResponse` object.

#### `GET /users/{id}` — Get User Profile by ID
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: Returns public profile of specified user.

---

### 📅 3. Event Management Routes (`/events`)

#### `POST /events/` — Create Event
*(Allowed Roles: `Admin`, `Organizer`)*

- **Headers**: `Authorization: Bearer <access_token>`
- **Request Body**:
```json
{
  "title": "National Entrepreneurship Summit 2027",
  "description": "Annual flagship startup pitch & networking convention.",
  "venue": "Grand Auditorium, Block C",
  "date": "2027-04-15",
  "time": "09:30:00",
  "capacity": 500,
  "banner": "https://example.com/banners/summit2027.jpg"
}
```
- **Response (201 Created)**:
```json
{
  "id": 1,
  "title": "National Entrepreneurship Summit 2027",
  "description": "Annual flagship startup pitch & networking convention.",
  "venue": "Grand Auditorium, Block C",
  "date": "2027-04-15",
  "time": "09:30:00",
  "capacity": 500,
  "banner": "https://example.com/banners/summit2027.jpg",
  "created_by": 1,
  "created_at": "2026-07-25T10:30:00Z",
  "registered_count": 0
}
```

---

#### `GET /events/` — List Events (Paginated & Searchable)
- **Query Parameters**:
  - `page` (default: 1): Page number
  - `per_page` (default: 20): Items per page
  - `search`: Filter by title (`?search=Summit`)
  - `venue`: Filter by venue (`?venue=Auditorium`)
  - `date`: Filter by exact date (`?date=2027-04-15`)
  - `upcoming`: Only future events (`?upcoming=true`)
  - `sort_by`: Sort field (`date` or `title`)
  - `sort_order`: Sort direction (`asc` or `desc`)

- **Response (200 OK)**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "National Entrepreneurship Summit 2027",
      "description": "Annual flagship startup pitch...",
      "venue": "Grand Auditorium, Block C",
      "date": "2027-04-15",
      "time": "09:30:00",
      "capacity": 500,
      "banner": "https://example.com/banners/summit2027.jpg",
      "created_by": 1,
      "created_at": "2026-07-25T10:30:00Z",
      "registered_count": 42
    }
  ],
  "meta": {
    "total": 1,
    "page": 1,
    "per_page": 20,
    "total_pages": 1
  }
}
```

---

#### `GET /events/{id}` — Get Event Details
- **Response (200 OK)**: Returns detailed event object.

#### `PUT /events/{id}` — Update Event
*(Allowed Roles: Creator of Event or `Admin`)*
- **Headers**: `Authorization: Bearer <access_token>`
- **Request Body**: Any partial fields of `EventCreate` schema.
- **Response (200 OK)**: Updated event object.

#### `DELETE /events/{id}` — Delete Event
*(Allowed Roles: Creator of Event or `Admin`)*
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: `{"detail": "Event deleted successfully"}`

---

### 🎟️ 4. Event Registration Routes

#### `POST /events/{event_id}/register` — Register for Event
- **Headers**: `Authorization: Bearer <access_token>`
- **Behavior**:
  - Checks if user is already registered (`409 Conflict` if duplicate).
  - Checks event capacity. If capacity is full, sets `is_waitlisted: true`.
  - Sends a confirmation email asynchronously if SMTP is enabled.
- **Response (201 Created)**:
```json
{
  "id": 10,
  "user_id": 1,
  "event_id": 1,
  "registered_at": "2026-07-25T11:00:00Z",
  "attendance": false,
  "certificate_issued": false,
  "is_waitlisted": false
}
```

---

#### `DELETE /events/{event_id}/register` — Unregister from Event
- **Headers**: `Authorization: Bearer <access_token>`
- **Behavior**: Cancels registration. If a confirmed spot opens up, automatically promotes the first waitlisted user to confirmed status.
- **Response (200 OK)**: `{"detail": "Successfully unregistered from the event"}`

---

#### `GET /users/me/events` — My Registered Events
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: List of `RegistrationResponse` objects for the logged-in user.

---

#### `GET /events/{event_id}/participants` — List Event Participants
*(Allowed Roles: `Admin`, `Organizer`)*
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
```json
[
  {
    "user_id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "college": "XYZ Institute of Technology",
    "registered_at": "2026-07-25T11:00:00Z",
    "attendance": false,
    "is_waitlisted": false
  }
]
```

---

#### `GET /events/{event_id}/status` — Registration & Waitlist Status
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
```json
{
  "is_registered": true,
  "is_waitlisted": true,
  "position": 2
}
```

---

#### `GET /events/{event_id}/ticket` — Download Ticket QR Code
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
```json
{
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
}
```
*(Base64 PNG string ready to render directly in `<img>` tags)*.

---

## ⚡ Error Response Format

All error responses return a standardized JSON structure:

```json
{
  "detail": "Description of error",
  "status_code": 400
}
```

Common HTTP status codes used:
- `400 Bad Request`: Invalid parameters or invalid operations (e.g. wrong current password).
- `401 Unauthorized`: Invalid credentials, expired token, or missing bearer token.
- `403 Forbidden`: Insufficient role permissions.
- `404 Not Found`: Requested resource (user, event, registration) does not exist.
- `409 Conflict`: Unique constraint violation (e.g. email already registered, user already registered for event).
- `422 Unprocessable Entity`: Request body validation error.
- `500 Internal Server Error`: Unexpected server exception.
