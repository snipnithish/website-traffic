# Implementation Plan: TrafficPulse Analytics Platform

## Overview

Implement the TrafficPulse platform incrementally: database models and auth first, then tracking ingestion, then analytics endpoints, then frontend pages, then export/reports, and finally AI insights and admin. Each task builds on the previous and ends wired into the running app.

## Tasks

- [x] 1. Project scaffolding and configuration
  - Create the directory structure: `TrafficPulse/backend/`, `TrafficPulse/frontend/css/`, `TrafficPulse/frontend/js/`, `TrafficPulse/database/`
  - Create `backend/config.py` with `DevelopmentConfig` (SQLite) and `ProductionConfig` (MySQL), reading from environment variables
  - Create `backend/requirements.txt` pinning: Flask, Flask-Login, Flask-CORS, SQLAlchemy, bcrypt, pandas, hypothesis, pytest, reportlab, fpdf2
  - Create `backend/database.py` with engine factory and `init_db()` function
  - Create `backend/app.py` that initialises Flask, registers blueprints (stubs), and calls `init_db()` on startup
  - _Requirements: 2.4, 3.1_

- [ ] 2. Data models
  - [ ] 2.1 Implement SQLAlchemy ORM models in `backend/models.py`
    - Define `User` model: user_id, name, email, password_hash, company_name, role, created_at
    - Define `Website` model: id, website_id, user_id (FK→User cascade), website_name, website_url, category, country, tracking_code, created_at
    - Define `Visitor` model: visitor_id, website_id (FK→Website), visit_date, visit_time, traffic_source, referrer, country, city, browser, operating_system, device, screen_resolution, pages_viewed, session_duration, bounce, conversion, revenue
    - Add composite indexes: `(website_id, visit_date)`, `(website_id, traffic_source)`, `(user_id)` on websites
    - _Requirements: 3.1, 4.3, 11.3, 11.4_

  - [ ]* 2.2 Write property test for Website ID uniqueness and format (P4)
    - `# Feature: traffic-pulse-analytics, Property 4: Website ID uniqueness and format`
    - For any sequence of website creation calls, verify every generated website_id is unique and matches `^WEB\d{3,}$`
    - _Requirements: 3.1_

  - [ ]* 2.3 Write property test for tracking snippet well-formedness (P5)
    - `# Feature: traffic-pulse-analytics, Property 5: Tracking snippet well-formedness`
    - For any created website, verify snippet is `<script src="...tracker.js?id={website_id}"></script>`
    - _Requirements: 3.2_

- [ ] 3. Authentication service
  - [ ] 3.1 Implement `backend/auth.py` Flask blueprint
    - `POST /register`: validate required fields, reject if email exists or password < 8 chars, hash password with bcrypt, insert User, return user_id
    - `POST /login`: look up email, verify bcrypt hash, create Flask-Login session, return user details
    - `POST /logout`: call `logout_user()`, return confirmation
    - Apply `@login_required` decorator helper for protected routes
    - _Requirements: 1.1–1.5, 2.1–2.5_

  - [ ]* 3.2 Write property test for password hashing round trip (P1)
    - `# Feature: traffic-pulse-analytics, Property 1: Password hashing round trip`
    - For any password string of length >= 8, verify `bcrypt.check_password_hash(stored_hash, plaintext)` is True and hash != plaintext
    - _Requirements: 1.1_

  - [ ]* 3.3 Write property test for duplicate email rejection (P2)
    - `# Feature: traffic-pulse-analytics, Property 2: Duplicate email rejection`
    - For any email, register once (success), register again with same email (must fail with 409)
    - _Requirements: 1.2_

  - [ ]* 3.4 Write property test for data isolation per owner (P3)
    - `# Feature: traffic-pulse-analytics, Property 3: Data isolation per owner`
    - For any two owners A and B with separate websites, A's `/websites` and `/dashboard` calls must not include B's data
    - _Requirements: 2.4_

  - [ ]* 3.5 Write unit tests for auth edge cases
    - Missing fields → 400, short password → 400, wrong credentials → 401 (no field hint), unauthenticated → 401
    - _Requirements: 1.3, 1.5, 2.2, 2.5_

- [ ] 4. Checkpoint — ensure auth tests pass
  - Run `pytest tests/` and confirm all auth unit and property tests pass before proceeding.

- [ ] 5. Website management service
  - [ ] 5.1 Implement website CRUD in `backend/websites.py` Flask blueprint
    - `GET /websites`: return only websites owned by current user
    - `POST /website`: validate fields, reject duplicate URL for same owner (409), generate website_id (`WEB` + zero-padded integer), build tracking snippet string, insert Website
    - `PUT /website/<id>`: verify ownership, update allowed fields, return updated record
    - `DELETE /website/<id>`: verify ownership, delete record, return 200
    - _Requirements: 3.1–3.6_

  - [ ]* 5.2 Write property test for visitor persistence round trip (P6)
    - `# Feature: traffic-pulse-analytics, Property 6: Visitor record persistence round trip`
    - _Requirements: 4.3_

  - [ ]* 5.3 Write unit tests for website management
    - Creation with valid data, duplicate URL rejection, update, delete, owner isolation
    - _Requirements: 3.3–3.6_

- [ ] 6. Visitor tracking ingestion
  - [ ] 6.1 Implement `backend/tracking.py` Flask blueprint
    - `POST /api/track`: no auth required; validate `website_id` exists (400 if not), validate required fields (`website_id`, `visit_date`, `visit_time`, `traffic_source`) returning 422 with field list if missing; insert Visitor record; return `visitor_id`
    - _Requirements: 4.3–4.5_

  - [ ] 6.2 Implement `backend/tracker.js` (served as static file)
    - On page load: read `website_id` from script `src` query param
    - Collect: visit_date/time (JS Date), traffic_source (infer from `document.referrer` and UTM params — map to Facebook/Google/Instagram/LinkedIn/Twitter/YouTube/Email/Direct/Referral), referrer, country/city (via browser timezone/locale as fallback), device type (user-agent), browser (user-agent parse), OS (user-agent parse), screen_resolution, pages_viewed, session_duration, bounce, conversion, revenue
    - Send POST to `/api/track` on `beforeunload`
    - _Requirements: 4.1, 4.2, 4.6_

- [ ] 7. Analytics service
  - [ ] 7.1 Implement `backend/analytics.py` Flask blueprint
    - `GET /dashboard`: return total_visitors, today_visitors, active_users, bounce_rate, conversion_rate, revenue, avg_session_duration, pages_per_session; support filters (date range, country, device, browser, traffic_source)
    - `GET /traffic/<source>`: per-source breakdown metrics
    - `GET /visitors`: paginated visitor table with search, sort, filter
    - `GET /insights`: AI-generated text insights (top source, best conversion, lowest bounce, dominant device)
    - `GET /charts/<chart_type>`: Chart.js-compatible dataset for each chart type
    - _Requirements: 5.1–5.5, 6.1–6.4, 7.1–7.4, 8.1–8.4, 10.1–10.4_

  - [ ] 7.2 Implement date range validation middleware
    - Reject requests where end_date < start_date with 400
    - _Requirements: 5.4, 9.3_

- [ ] 8. Reports service
  - [ ] 8.1 Implement `backend/reports.py` Flask blueprint
    - `GET /report/daily`, `/report/weekly`, `/report/monthly`, `/report/custom`
    - Aggregate metrics for the period, return downloadable file (CSV or PDF)
    - Reject inverted date ranges with 400
    - _Requirements: 9.1–9.4_

  - [ ] 8.2 Implement CSV and PDF export for visitor table
    - `GET /visitors/export/csv`: return all matching records as CSV
    - `GET /visitors/export/pdf`: return formatted PDF
    - _Requirements: 8.5, 8.6_

- [ ] 9. Admin service
  - [ ] 9.1 Implement `backend/admin.py` Flask blueprint
    - `GET /admin/users`: list all users with website counts (admin only)
    - `GET /admin/websites`: list all websites across all users (admin only)
    - `DELETE /admin/user/<id>`: delete user + cascade (admin only)
    - `DELETE /admin/website/<id>`: delete website + cascade (admin only)
    - Return 403 for non-admin requests
    - _Requirements: 11.1–11.5_

- [ ] 10. Frontend — Auth pages
  - [ ] 10.1 Create `frontend/index.html` (landing page)
  - [ ] 10.2 Create `frontend/register.html` and `frontend/login.html`
  - [ ] 10.3 Create `frontend/js/api.js` (centralised fetch wrapper, 401 redirect)
  - _Requirements: 1.1–1.5, 2.1–2.5, 13.1–13.5_

- [ ] 11. Frontend — Dashboard and Analytics
  - [ ] 11.1 Create `frontend/dashboard.html` with KPI cards and chart placeholders
  - [ ] 11.2 Create `frontend/js/dashboard.js` (fetch KPIs, init Chart.js, wire filters)
  - [ ] 11.3 Create `frontend/js/charts.js` (chart factory functions)
  - [ ] 11.4 Create `frontend/analytics.html` and `frontend/js/analytics.js` (visitor table, pagination, search, sort)
  - _Requirements: 5.1–5.5, 6.1–6.4, 7.1–7.4, 8.1–8.4, 13.1–13.5_

- [ ] 12. Frontend — Websites, Reports, Settings, Admin
  - [ ] 12.1 Create `frontend/websites.html` (website CRUD + snippet display)
  - [ ] 12.2 Create `frontend/reports.html` (report download buttons)
  - [ ] 12.3 Create `frontend/settings.html` (profile + dark mode toggle)
  - [ ] 12.4 Create `frontend/admin.html` (admin panel)
  - _Requirements: 3.1–3.6, 9.1–9.4, 11.1–11.5, 12.1–12.4, 13.1–13.5_

- [ ] 13. Frontend — CSS and responsiveness
  - Create `frontend/css/style.css` with responsive layout (320px–2560px), sidebar nav, mobile menu, dark/light mode, loading animations, CSS transitions
  - _Requirements: 13.1–13.5_
