# EventFlow — Event Registration and Management System

A web-based Event Registration and Management System built with **Flask**, **SQLite**, **Flask-SQLAlchemy**, **Flask-Login**, **Flask-WTF**, and **Bootstrap 5**.

---

## 1. Project Overview

EventFlow replaces manual spreadsheet and paper-form workflows with a centralized web platform that:
- Prevents duplicate attendee registrations.
- Strictly tracks and enforces maximum event capacity.
- Automates slot replenishment upon attendee cancellation.
- Safeguards historical registration and attendee audit trails when events are deleted/archived.
- Provides real-time dashboard analytics, search, and multidimensional filtering.

---

## 2. Architecture & Application Structure

The application adopts a modular factory pattern with blueprints and a dedicated service layer, separating business rules from database models, HTTP routing, and presentation:

```text
Event Management/
├── app/
│   ├── __init__.py               # Application factory (create_app), extension initialization & CLI commands
│   ├── config.py                 # Configuration classes (Development, Testing, Production)
│   ├── models/                   # Relational database models (Flask-SQLAlchemy)
│   │   ├── __init__.py           # Model exports & global time helpers
│   │   ├── user.py               # User authentication model (Werkzeug password hashing)
│   │   ├── category.py           # Event Category model
│   │   ├── event.py              # Event model with computed capacity properties
│   │   └── registration.py       # Registration model with audit timestamps & statuses
│   ├── forms/                    # Flask-WTF forms with server-side validations
│   │   ├── __init__.py
│   │   ├── auth_forms.py         # Login & Registration forms (email uniqueness validation)
│   │   ├── event_forms.py        # Event CRUD & search/filter forms (code uniqueness & capacity checks)
│   │   └── registration_forms.py # Attendee registration form (duplicate email & capacity checks)
│   ├── services/                 # Dedicated Business Logic & Rule Enforcement Layer
│   │   ├── __init__.py
│   │   ├── exceptions.py         # Domain-specific business exceptions
│   │   ├── event_service.py      # Event operations, capacity validation, search, dashboard stats
│   │   └── registration_service.py # Attendee registration, duplicate prevention, cancellation & slot freeing
│   ├── routes/                   # Modular Blueprints
│   │   ├── __init__.py
│   │   ├── auth.py               # Authentication routes (/auth/login, /auth/register, /auth/logout)
│   │   ├── dashboard.py          # Dashboard overview (/dashboard)
│   │   ├── events.py             # Event management routes (/events, /events/new, edit, delete)
│   │   ├── registrations.py      # Registration routes (/registrations, register, cancel, history)
│   │   └── errors.py             # Custom error handlers (404, 500)
│   ├── templates/                # Jinja2 templates styled with Bootstrap 5
│   │   ├── base.html             # Common layout, responsive navbar, flash notifications, footer
│   │   ├── auth/                 # Login & Registration views
│   │   ├── dashboard/            # Analytical dashboard with metrics and recent activity
│   │   ├── events/               # Event directory, creation, editing, and detail views
│   │   ├── registrations/        # Attendees table, registration form, detail, and audit history
│   │   └── errors/               # 404 & 500 error pages
│   └── static/                   # Static assets
│       ├── css/style.css         # Modern typography, progress bars, and status badge styling
│       └── js/main.js            # Auto-dismiss alerts & confirmation prompts
├── tests/                        # Automated Pytest Suite
│   ├── __init__.py
│   ├── conftest.py               # Test app, client, in-memory DB, auth client, & sample fixtures
│   ├── test_auth.py              # User authentication, password hashing, unauth access checks
│   ├── test_events.py            # Event CRUD, unique event codes, capacity calculation & rules
│   ├── test_registrations.py     # Registration, duplicate checks, full event checks, cancellation & slot restoration
│   ├── test_dashboard.py         # Summary metrics compilation & rendering
│   └── test_search_filter.py     # Search by name/code, category, date, availability & empty states
├── .gitignore
├── requirements.txt
├── run.py                        # Application entry point
└── README.md
```

---

## 3. Database Schema

The relational schema implements 4 entities with foreign key constraints, indexes, and relationship integrity:

```
+--------------------+       1:N       +------------------------+
|      Category      |----------------<|         Event          |
+--------------------+                 +------------------------+
| id (PK)            |                 | id (PK)                |
| name (VARCHAR)     |                 | event_code (VARCHAR,U) |
| description (TEXT) |                 | name (VARCHAR)         |
+--------------------+                 | description (TEXT)     |
                                       | category_id (FK)       |
+--------------------+       1:N       | venue (VARCHAR)        |
|        User        |----------------<| event_date (DATETIME)  |
+--------------------+                 | max_capacity (INT)     |
| id (PK)            |                 | created_by_id (FK)     |
| username (VARCHAR) |                 | is_deleted (BOOLEAN)   |
| email (VARCHAR, U) |                 | created_at (DATETIME)  |
| password_hash      |                 +------------------------+
| created_at         |                             | 1
+--------------------+                             |
                                                   | 1:N
                                                   v
                                       +------------------------+
                                       |      Registration      |
                                       +------------------------+
                                       | id (PK)                |
                                       | event_id (FK)          |
                                       | attendee_name (VARCHAR)|
                                       | attendee_email (VARCHAR|
                                       | status ('ACTIVE'/      |
                                       |         'CANCELLED')   |
                                       | registration_date (DT) |
                                       | cancelled_at (DATETIME)|
                                       | notes (TEXT)           |
                                       +------------------------+
```

### Dynamic / Derived Properties
- **Active Registrations Count**: Filtered count of registrations where `status == 'ACTIVE'`.
- **Cancelled Registrations Count**: Filtered count of registrations where `status == 'CANCELLED'`.
- **Available Slots**: Calculated as `max(0, max_capacity - active_registrations_count)`.
- **Is Full**: Boolean flag indicating `active_registrations_count >= max_capacity`.
- **Occupancy Percentage**: Calculated percentage of confirmed seats.

---

## 4. Functional Modules & Business Rules

### Module 1: User Authentication
- Secure registration with validation of unique email addresses and username availability.
- Passwords hashed using Werkzeug (`generate_password_hash` with scrypt/pbkdf2).
- Protected dashboard and management endpoints guarded by `@login_required`.
- Unauthenticated attempts redirect to login with user-friendly warning messages.

### Module 2: Event Management
- Complete CRUD capabilities for events.
- Business rules enforced:
  - `event_code` is unique across all events.
  - `name` and `venue` are strictly required.
  - `max_capacity` must be greater than zero.
  - Event capacity cannot be updated below the number of currently active registrations.
  - When an event with existing registrations is deleted, it is safely **archived** (`is_deleted=True`), preserving historical attendee records.

### Module 3: Registration Management
- Attendee registration recording full name, email, event, status (`ACTIVE` or `CANCELLED`), and timestamps.
- Business rules enforced:
  - Prevention of duplicate active registrations for the same email and event.
  - Blocking registrations once the event has reached maximum capacity.
  - Cancelling an active registration marks it as `CANCELLED`, records `cancelled_at`, and immediately restores an available slot.
  - Attempting to cancel an already cancelled registration is rejected.
  - Complete chronological audit history is accessible at `/registrations/history`.

### Module 4: Dashboard
- Displays summary KPI cards:
  - Total number of active events.
  - Total active registrations across all events.
  - Number of scheduled upcoming events.
  - Number of events at full capacity.
- **Registrations per Event**: Tabular breakdown featuring occupancy bars, slot counts, and direct action shortcuts.
- **Recent Registration Activities**: Live feed of the latest attendee registrations and cancellations.

### Module 5: Search and Filtering
- Search by event name or unique event code (case-insensitive substring match).
- Filter by category dropdown.
- Filter by date schedule (`Upcoming`, `Past`, `Today`).
- Filter by availability status (`Spots Available`, `Fully Booked`).
- Empty state with reset controls when no events match the search criteria.

---

## 5. Edge Cases Handled

| # | Edge Case | Handling & Behavior |
|---|---|---|
| **1** | Registering an account with an existing email address | Form validation rejects submission and displays: *"An account with this email address already exists."* |
| **2** | Creating two events with the same event code | Form and service validation rejects duplicate code: *"Event code already exists. Please choose a unique code."* |
| **3** | Registering an attendee when an event is full | Service raises `EventFullError`; form blocks registration and displays: *"Event has reached its maximum capacity of X attendees."* |
| **4** | Registering the same email twice for the same event | Rejected by cross-field validator and service layer: *"An attendee with this email is already actively registered for this event."* |
| **5** | Cancelling an existing registration | Status transitions to `CANCELLED`, `cancelled_at` is stamped, and available slots increment by 1. |
| **6** | Cancelling a registration that is already cancelled | Rejected with a warning message: *"Registration #X is already cancelled."* |
| **7** | Reducing event capacity below existing active registrations | Form and service raise `CapacityReductionError`: *"Cannot reduce capacity to X. There are currently Y active registrations."* |
| **8** | Searching for an event that does not exist | Displays a clean empty state card: *"No Matching Events Found"* with a quick *"Reset All Filters"* button. |
| **9** | Accessing protected pages without authentication | Flask-Login intercepts request, stores `next` URL, and redirects to `/auth/login` with *"Please log in to access this page."* |
| **10** | Deleting an event that already has registrations | Event is soft-deleted/archived (`is_deleted=True`), preserving all historical registration records for audit reporting at `/registrations/history`. |

---

## 6. Installation & Setup

### Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Git

### 1. Clone or Open the Repository
```bash
cd "c:\Users\USER\Desktop\Event Management"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize Database & Seed Categories
```bash
flask --app run.py init-db
```
*(Default categories like Conference, Workshop, Seminar, Webinar, and Meetup are automatically seeded).*

### 4. Run the Application
```bash
python run.py
```
Open your browser at: **`http://localhost:5001`** (or `http://localhost:5000`)

### Default Administrator Account
A default admin user is seeded for quick login:
- **Email**: `admin@eventflow.com`
- **Password**: `admin123`
*(You can also register new accounts directly from `/auth/register`)*

---

## 7. Automated Testing with Pytest

The project includes an automated test suite covering all modules, models, services, routes, and all 10 edge cases.

To run all tests:
```bash
python -m pytest -v
```

### Test Suite Structure
- `tests/test_auth.py`: Password hashing, user registration, login, logout, unauthenticated redirection (Edge Cases 1 & 9).
- `tests/test_events.py`: Event CRUD, code uniqueness, capacity rules, capacity properties, deletion and historical preservation (Edge Cases 2, 7 & 10).
- `tests/test_registrations.py`: Attendee registration, duplicate prevention, capacity enforcement, cancellation, slot restoration, and history (Edge Cases 3, 4, 5 & 6).
- `tests/test_dashboard.py`: Analytical calculations, counts, upcoming and full event metrics.
- `tests/test_search_filter.py`: Keyword search, category filtering, date filtering, availability filtering, and empty search states (Edge Case 8).
