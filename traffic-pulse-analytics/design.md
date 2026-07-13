# Design Document: TrafficPulse Analytics Platform

## Overview

TrafficPulse is a full-stack web analytics platform that lets website owners install a one-line JavaScript tracking snippet, collect visitor behavioural data, and analyse that data through an interactive dashboard. The system is composed of three layers:

1. **Tracker** — A client-side JavaScript file (`tracker.js`) embedded on third-party websites that collects and ships visit events.
2. **Backend API** — A Python Flask application that receives tracking events, stores them in a relational database, and exposes analytics endpoints.
3. **Frontend SPA** — Static HTML/CSS/JS pages (Bootstrap + Chart.js) that consume the REST API and render the analytics dashboard.

---

## Architecture

```mermaid
graph TD
    subgraph Third-Party Sites
        TW[Website visitor's browser]
        TS[tracker.js snippet]
    end

    subgraph TrafficPulse Frontend
        LP[Landing Page]
        AU[Auth Pages]
        DA[Dashboard]
        AN[Analytics Pages]
        RP[Reports]
        AP[Admin Panel]
    end

    subgraph TrafficPulse Backend - Flask
        AUT[auth.py - Auth Service]
        TRK[tracking.py - Track Endpoint]
        ANL[analytics.py - Analytics Service]
        RPT[reports.py - Reports Service]
        ADM[admin.py - Admin Service]
        APP[app.py - Flask App + Routes]
    end

    subgraph Data Layer
        DB[(SQLite / MySQL)]
        MOD[models.py - SQLAlchemy Models]
    end

    TW --> TS
    TS -->|POST /api/track| TRK
    DA -->|REST API calls| APP
    AN -->|REST API calls| APP
    RP -->|REST API calls| APP
    AU -->|POST /login /register| AUT
    AP -->|Admin API calls| ADM

    APP --> AUT
    APP --> TRK
    APP --> ANL
    APP --> RPT
    APP --> ADM
    TRK --> MOD
    ANL --> MOD
    RPT --> MOD
    ADM --> MOD
    MOD --> DB
```

### Request Flow

1. A visitor lands on a third-party website that has the tracking snippet installed.
2. `tracker.js` fires, collects visit metadata, and sends `POST /api/track`.
3. The Flask backend validates and stores the event.
4. A Website_Owner logs into TrafficPulse, selects a website, and applies filters.
5. The dashboard page calls `GET /dashboard`, `GET /traffic/{source}`, etc.
6. Flask queries the database (via SQLAlchemy + Pandas for aggregations), returns JSON.
7. Chart.js renders the charts; stat cards are updated via JS DOM manipulation.

---

## Components and Interfaces

### Backend Components

#### `app.py` — Flask Application Entry Point
Registers all blueprints, configures CORS, initialises the database, and sets up session management.

#### `auth.py` — Auth Service Blueprint
| Endpoint | Method | Auth Required | Description |
|---|---|---|---|
| `/register` | POST | No | Create new account |
| `/login` | POST | No | Authenticate, return session cookie |
| `/logout` | POST | Yes | Invalidate session |

Request/response shapes:
```
POST /register
Body: { name, email, password, company_name }
200: { user_id, message }
400: { error, fields }

POST /login
Body: { email, password }
200: { user_id, name, role }
401: { error }

POST /logout
200: { message }
```

#### `tracking.py` — Visitor Tracking Blueprint
| Endpoint | Method | Auth Required | Description |
|---|---|---|---|
| `/api/track` | POST | No (uses website_id) | Ingest a visitor event |

```
POST /api/track
Body: {
  website_id, visit_date, visit_time, traffic_source, referrer,
  country, city, device, browser, os, screen_resolution,
  session_duration, pages_viewed, bounce, conversion, revenue
}
200: { visitor_id }
400: { error }   // unknown website_id
422: { error, fields }  // missing required fields
```

#### `analytics.py` — Analytics Service Blueprint
| Endpoint | Method | Auth Required | Description |
|---|---|---|---|
| `/dashboard` | GET | Yes | Aggregated KPI metrics |
| `/traffic/<source>` | GET | Yes | Per-source breakdown |
| `/visitors` | GET | Yes | Paginated visitor table |
| `/insights` | GET | Yes | AI-generated text insights |
| `/charts/<chart_type>` | GET | Yes | Chart dataset endpoint |

Query parameters shared across analytics endpoints:
- `website_id` (required)
- `start_date`, `end_date`
- `country`, `device`, `browser`, `traffic_source` (optional)
- `page`, `page_size`, `sort_by`, `sort_dir` (visitor table)
- `search` (visitor table)

#### `reports.py` — Reports Blueprint
| Endpoint | Method | Auth Required | Description |
|---|---|---|---|
| `/report/daily` | GET | Yes | Daily report download |
| `/report/weekly` | GET | Yes | Weekly report download |
| `/report/monthly` | GET | Yes | Monthly report download |
| `/report/custom` | GET | Yes | Custom date range report |

Reports are returned as file downloads (`Content-Disposition: attachment`).

#### `admin.py` — Admin Blueprint
| Endpoint | Method | Auth Required | Description |
|---|---|---|---|
| `/admin/users` | GET | Admin | List all users |
| `/admin/websites` | GET | Admin | List all websites |
| `/admin/user/<id>` | DELETE | Admin | Delete user + cascade |
| `/admin/website/<id>` | DELETE | Admin | Delete website + cascade |

#### `models.py` — SQLAlchemy Models
Defines `User`, `Website`, and `Visitor` ORM models (see Data Models section).

#### `database.py` — DB Initialisation
Creates engine, session factory, and initialises tables on startup.

#### `config.py` — Configuration
Environment-based config: `DevelopmentConfig` (SQLite), `ProductionConfig` (MySQL). Reads from environment variables.

### Frontend Components

| Page | File | Description |
|---|---|---|
| Landing | `index.html` | Product marketing page |
| Register | `register.html` | Registration form |
| Login | `login.html` | Login form |
| Dashboard | `dashboard.html` | KPI cards + charts |
| Websites | `websites.html` | Website CRUD + snippet |
| Analytics | `analytics.html` | Visitor table + source cards |
| Reports | `reports.html` | Report download buttons |
| Settings | `settings.html` | Profile + preferences |
| Admin | `admin.html` | Admin panel |

#### `js/api.js`
Centralised fetch wrapper: adds base URL, credentials, handles 401 redirect to login.

#### `js/dashboard.js`
Fetches KPI metrics, initialises Chart.js instances, wires up filter controls.

#### `js/analytics.js`
Renders visitor table with pagination, search, sort; handles CSV/PDF export.

#### `js/charts.js`
Chart factory functions for each chart type. Accepts Chart.js-compatible dataset objects.

#### `js/tracker.js` (served by backend)
The embeddable tracking script. Self-contained, no external dependencies.

---

## Data Models

### User
```
users
  user_id         INTEGER PRIMARY KEY AUTOINCREMENT
  name            VARCHAR(120) NOT NULL
  email           VARCHAR(255) UNIQUE NOT NULL
  password_hash   VARCHAR(255) NOT NULL
  company_name    VARCHAR(120)
  role            VARCHAR(20) DEFAULT 'owner'   -- 'owner' | 'admin'
  created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
```

### Website
```
websites
  id              INTEGER PRIMARY KEY AUTOINCREMENT
  website_id      VARCHAR(10) UNIQUE NOT NULL   -- e.g. WEB001
  user_id         INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE
  website_name    VARCHAR(255) NOT NULL
  website_url     VARCHAR(500) NOT NULL
  category        VARCHAR(100)
  country         VARCHAR(100)
  tracking_code   TEXT NOT NULL
  created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
```

Website ID generation: query `MAX(id)` from websites, zero-pad to 3 digits, prefix `WEB`.

### Visitor
```
visitors
  visitor_id        INTEGER PRIMARY KEY AUTOINCREMENT
  website_id        VARCHAR(10) NOT NULL REFERENCES websites(website_id)
  visit_date        DATE NOT NULL
  visit_time        TIME NOT NULL
  traffic_source    VARCHAR(50) NOT NULL
  referrer          VARCHAR(500)
  country           VARCHAR(100)
  city              VARCHAR(100)
  browser           VARCHAR(100)
  operating_system  VARCHAR(100)
  device            VARCHAR(50)
  screen_resolution VARCHAR(20)
  pages_viewed      INTEGER DEFAULT 1
  session_duration  INTEGER DEFAULT 0   -- seconds
  bounce            BOOLEAN DEFAULT FALSE
  conversion        BOOLEAN DEFAULT FALSE
  revenue           DECIMAL(10,2) DEFAULT 0.00
```

### Indexes
- `visitors(website_id, visit_date)` — primary analytics query pattern
- `visitors(website_id, traffic_source)` — source breakdown queries
- `websites(user_id)` — website list per owner

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Password hashing round trip
*For any* plaintext password submitted at registration, the stored `password_hash` must verify correctly against that plaintext using bcrypt, and must not equal the plaintext string.
**Validates: Requirements 1.1**

### Property 2: Duplicate email rejection
*For any* email address that already exists in the users table, a second registration request using that email must be rejected with an error response.
**Validates: Requirements 1.2**

### Property 3: Data isolation per owner
*For any* Website_Owner A and Website_Owner B, requests by A to `/websites`, `/dashboard`, `/visitors`, and `/traffic/<source>` must never return data belonging to B's websites.
**Validates: Requirements 2.4**

### Property 4: Website ID uniqueness and format
*For any* sequence of website creation requests, every generated Website ID must be unique, match the pattern `WEB\d{3,}`, and be present in the generated tracking snippet.
**Validates: Requirements 3.1, 3.2**

### Property 5: Tracking snippet well-formedness
*For any* website creation, the generated tracking snippet must be a valid `<script>` tag containing the `website_id` as a query parameter of the `tracker.js` URL.
**Validates: Requirements 3.2**

### Property 6: Visitor record persistence round trip
*For any* valid tracking payload sent to `POST /api/track`, querying the visitors table by the returned `visitor_id` must yield a record whose fields match the submitted payload.
**Validates: Requirements 4.3**

### Property 7: Unknown website rejection
*For any* tracking payload where `website_id` does not exist in the websites table, the API must return a 4xx error and the visitor count for that website_id must remain unchanged.
**Validates: Requirements 4.4**

### Property 8: Dashboard metric consistency
*For any* website and any set of filter parameters, the `total_visitors` metric returned by `/dashboard` must equal the count of visitor records matching those same filters in the database.
**Validates: Requirements 5.1, 5.2**

### Property 9: Filter date range validation
*For any* request where `end_date` is strictly before `start_date`, the API must return a 400 error.
**Validates: Requirements 5.4, 9.3**

### Property 10: Traffic source completeness
*For any* request to the traffic source overview endpoint, the response must contain exactly one entry for each of the 9 supported traffic sources (Facebook, Google, Instagram, LinkedIn, Twitter, YouTube, Email, Direct, Referral).
**Validates: Requirements 6.2, 6.4**

### Property 11: Visitor table pagination correctness
*For any* dataset of N visitors and a page size of P, requesting page K must return exactly min(P, N - K*P) records (or 0 if K*P >= N), and the union of all pages must equal the full result set without duplicates.
**Validates: Requirements 8.4**

### Property 12: Search filter correctness
*For any* search term T and visitor dataset, every record returned must contain T as a case-insensitive substring in at least one text field, and no matching record may be omitted.
**Validates: Requirements 8.2**

### Property 13: CSV export completeness
*For any* set of active filters, the number of rows in the exported CSV (excluding the header) must equal the total record count returned by the same filters on the visitor table endpoint.
**Validates: Requirements 8.5**

### Property 14: AI insight accuracy
*For any* analytics dataset, the insight identifying the "top traffic source by visitor count" must name the source that has the highest `COUNT(visitor_id)` in the filtered dataset.
**Validates: Requirements 10.1, 10.2**

### Property 15: Admin privilege enforcement
*For any* request to an admin endpoint made with a non-admin session token, the system must return a 403 response and must not return or modify any data.
**Validates: Requirements 11.5**

---

## Error Handling

### HTTP Status Code Conventions
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Resource created |
| 400 | Bad request (invalid parameters, date range inversion) |
| 401 | Unauthenticated (invalid or missing session) |
| 403 | Forbidden (insufficient role) |
| 404 | Resource not found |
| 409 | Conflict (duplicate email, duplicate website URL for same owner) |
| 422 | Unprocessable entity (missing required fields) |
| 500 | Internal server error |

### Error Response Shape
```json
{
  "error": "Human-readable message",
  "fields": ["field_name"]   // present only for validation errors
}
```

### Frontend Error Handling
- All API calls go through `js/api.js`, which intercepts 401 responses and redirects to `/login.html`.
- Non-200 responses surface a toast notification with the error message.
- Network failures show a generic "Connection error — please try again" toast.

### Tracker Error Handling
- `tracker.js` wraps its `POST /api/track` call in a try/catch and fails silently to avoid disrupting the host website.
- Retry logic: up to 2 retries with a 1-second delay on network failure.

---

## Testing Strategy

### Dual Testing Approach

Both unit tests and property-based tests are required. Unit tests verify specific examples and edge cases; property-based tests verify universal correctness across randomised inputs. Together they provide comprehensive coverage.

### Backend Testing

**Framework**: `pytest` for unit tests, `hypothesis` for property-based tests.

**Unit Tests** (`tests/unit/`):
- Auth: valid registration, duplicate email, missing fields, login success/failure, logout
- Website: creation, ID generation sequence, snippet format, owner isolation, duplicate URL
- Tracking: valid payload ingestion, unknown website_id, missing required fields
- Analytics: dashboard KPIs with known data, per-source breakdown, date filter edge cases
- Reports: daily/monthly/custom generation, inverted date range rejection
- Admin: user list, website list, cascade delete, non-admin 403

**Property Tests** (`tests/property/`):
Each correctness property from the design maps to exactly one property-based test using `hypothesis`.

| Property | Test | Hypothesis Strategy |
|---|---|---|
| P1 – Password hashing | `test_password_hash_round_trip` | `st.text(min_size=8)` |
| P2 – Duplicate email | `test_duplicate_email_rejected` | `st.emails()` |
| P3 – Data isolation | `test_owner_data_isolation` | Two generated users + websites |
| P4 – Website ID uniqueness | `test_website_id_unique_and_format` | `st.integers(min_value=1, max_value=500)` |
| P5 – Snippet well-formedness | `test_tracking_snippet_format` | Generated website records |
| P6 – Visitor persistence round trip | `test_visitor_round_trip` | Generated valid payloads |
| P7 – Unknown website rejection | `test_unknown_website_rejected` | `st.text()` for website_id |
| P8 – Dashboard metric consistency | `test_dashboard_total_equals_db_count` | Generated visitor sets + filters |
| P9 – Date range validation | `test_inverted_date_range_rejected` | `st.dates()` pairs |
| P10 – Traffic source completeness | `test_all_sources_present` | Generated visitor datasets |
| P11 – Pagination correctness | `test_pagination_covers_full_dataset` | `st.integers()` for N, P, K |
| P12 – Search correctness | `test_search_includes_all_matches` | `st.text()` search terms |
| P13 – CSV completeness | `test_csv_row_count_matches_total` | Generated visitor sets + filters |
| P14 – AI insight accuracy | `test_top_source_insight_correct` | Generated visitor distributions |
| P15 – Admin privilege enforcement | `test_non_admin_gets_403` | Generated non-admin sessions |

Minimum 100 iterations per property test.
Tag format: `# Feature: traffic-pulse-analytics, Property {N}: {property_text}`

### Frontend Testing

**Framework**: Manual smoke tests for UI interactions; `pytest` + `requests` for API contract tests.

- Each chart endpoint returns datasets verifiable against known seed data.
- Pagination controls are tested with Selenium or Playwright for smoke coverage.
- Dark/light mode toggle verified via CSS class inspection.

### Integration Tests

`tests/integration/` contains end-to-end scenarios:
1. Register → Login → Add Website → Get snippet → Simulate tracking → View dashboard
2. Apply filters → Verify chart data matches filtered visitor count
3. Export CSV → Verify row count matches paginated total
