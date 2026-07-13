# Requirements Document

## Introduction

TrafficPulse is a multi-website traffic source analytics platform that enables website owners to register, add their websites, install a lightweight JavaScript tracking snippet, and view real-time visitor analytics across multiple traffic sources. The platform supports two user roles — Website Owner and Admin — and provides dashboards, charts, filters, reports, and AI-generated insights to help owners understand their audience and optimize their marketing channels.

## Glossary

- **System**: The TrafficPulse platform (backend + frontend + tracking layer)
- **Website_Owner**: A registered user who manages one or more websites and views their analytics
- **Admin**: A privileged user who oversees all users, websites, and platform health
- **Website**: A registered web property belonging to a Website_Owner, identified by a unique Website ID
- **Visitor**: A tracked end-user who visits a registered Website
- **Tracker**: The JavaScript snippet (`tracker.js`) embedded on a Website to collect visitor data
- **Traffic_Source**: The channel through which a Visitor arrived (e.g., Facebook, Google, Direct)
- **Session**: A single continuous visit by a Visitor to a Website
- **Bounce**: A Session in which the Visitor views only one page before leaving
- **Conversion**: A Session in which a desired goal action is completed
- **Dashboard**: The primary analytics view showing aggregated metrics and charts for a Website_Owner
- **Report**: A downloadable summary of analytics data for a specified date range
- **AI_Insight**: An automatically generated natural-language observation derived from analytics data
- **API**: The RESTful HTTP interface exposed by the backend
- **Auth_Service**: The component responsible for registration, login, and session management

---

## Requirements

### Requirement 1: User Registration

**User Story:** As a prospective Website_Owner, I want to register an account, so that I can access the platform and manage my websites.

#### Acceptance Criteria

1. WHEN a user submits a registration form with Full Name, Email, Password, and Company Name, THE Auth_Service SHALL create a new account and store a bcrypt hash of the password.
2. WHEN a registration request is received with an email that already exists, THE Auth_Service SHALL return a descriptive error and reject the request.
3. WHEN a registration request is received with any required field missing or empty, THE Auth_Service SHALL return a validation error specifying which fields are missing.
4. WHEN a user successfully registers, THE System SHALL assign a unique user_id and record the account creation timestamp.
5. WHEN a registration request is received with a password shorter than 8 characters, THE Auth_Service SHALL reject the request with an error indicating the minimum password length.

---

### Requirement 2: User Authentication

**User Story:** As a registered Website_Owner, I want to log in and log out securely, so that only I can access my data.

#### Acceptance Criteria

1. WHEN a user submits valid credentials (email and password), THE Auth_Service SHALL authenticate the user and return a session token.
2. WHEN a user submits an incorrect password or unregistered email, THE Auth_Service SHALL return an authentication error without revealing which field is wrong.
3. WHEN an authenticated user requests logout, THE Auth_Service SHALL invalidate the session token and confirm logout.
4. WHILE a user is authenticated, THE System SHALL restrict access to that user's own websites and analytics data only.
5. WHEN an unauthenticated request is made to a protected endpoint, THE System SHALL return a 401 Unauthorized response.

---

### Requirement 3: Website Management

**User Story:** As a Website_Owner, I want to add, update, and remove websites, so that I can manage which properties I track.

#### Acceptance Criteria

1. WHEN a Website_Owner submits a new website with Name, URL, Category, and Country, THE System SHALL create a Website record, assign a unique Website ID (format WEB{NNN}), and generate a tracking snippet.
2. WHEN a Website is created, THE System SHALL generate a tracking snippet of the form `<script src="https://yourdomain.com/tracker.js?id={website_id}"></script>`.
3. WHEN a Website_Owner updates a website's Name, URL, Category, or Country, THE System SHALL persist the changes and return the updated record.
4. WHEN a Website_Owner deletes a website, THE System SHALL remove the Website record and confirm deletion.
5. WHEN a Website_Owner requests their website list, THE System SHALL return only Websites belonging to that Website_Owner.
6. WHEN a website creation request is received with a duplicate URL for the same Website_Owner, THE System SHALL reject the request with a descriptive error.

---

### Requirement 4: Visitor Tracking

**User Story:** As a Website_Owner, I want visitor data to be collected automatically via the tracking snippet, so that I can see who visits my websites and how they behave.

#### Acceptance Criteria

1. WHEN the Tracker is loaded on a page, THE Tracker SHALL collect Website ID, Visit Date/Time, Traffic Source, Referrer URL, Country, City, Device Type, Browser, OS, Screen Resolution, Session Duration, Pages Viewed, Bounce Status, Conversion Status, and Revenue.
2. WHEN the Tracker has collected visit data, THE Tracker SHALL send a POST request to `/api/track` with all collected fields as a JSON payload.
3. WHEN `/api/track` receives a valid tracking payload with a recognised Website ID, THE System SHALL persist the Visitor record to the database.
4. WHEN `/api/track` receives a payload with an unknown Website ID, THE System SHALL return a 400 error and not persist any data.
5. WHEN `/api/track` receives a payload with missing required fields (Website ID, Visit Date/Time, Traffic Source), THE System SHALL return a 422 error with field-level details.
6. THE Tracker SHALL infer Traffic Source from the `document.referrer` and UTM parameters present in the page URL, mapping to one of: Facebook, Google, Instagram, LinkedIn, Twitter, YouTube, Email, Direct, or Referral.

---

### Requirement 5: Dashboard Metrics

**User Story:** As a Website_Owner, I want to see key performance metrics on a dashboard, so that I can quickly assess my websites' health.

#### Acceptance Criteria

1. WHEN a Website_Owner requests the dashboard for a website, THE System SHALL return Total Visitors, Today's Visitors, Active Users, Bounce Rate, Conversion Rate, Revenue, Average Session Duration, and Pages Per Session.
2. WHEN filters (date range, country, device, browser, traffic source) are applied, THE System SHALL recalculate and return all dashboard metrics scoped to those filters.
3. THE System SHALL support the following date range filters: Today, Last 7 Days, Last 30 Days, and Custom Date Range.
4. WHEN a custom date range filter is applied with an end date before the start date, THE System SHALL return a 400 error with a descriptive message.
5. WHILE no data exists for a website in the selected filter period, THE System SHALL return zero values for all metrics rather than an error.

---

### Requirement 6: Traffic Source Analytics

**User Story:** As a Website_Owner, I want to view analytics broken down by traffic source, so that I can understand which channels drive the most valuable traffic.

#### Acceptance Criteria

1. WHEN a Website_Owner requests analytics for a specific Traffic_Source, THE System SHALL return Visitors, Bounce Rate, Average Session Duration, Pages Per Session, Conversion Rate, Revenue, New Users, and Returning Users for that source.
2. THE System SHALL support the following Traffic_Sources: Facebook, Google, Instagram, LinkedIn, Twitter, YouTube, Email, Direct, and Referral.
3. WHEN filters are applied to a traffic source view, THE System SHALL apply them consistently to all returned metrics.
4. WHEN a Website_Owner requests the traffic source overview, THE System SHALL return summary cards for all supported Traffic_Sources simultaneously.

---

### Requirement 7: Data Visualisation

**User Story:** As a Website_Owner, I want to see interactive charts of my traffic data, so that I can identify trends and patterns visually.

#### Acceptance Criteria

1. THE System SHALL provide the following chart types: Pie (Traffic Source Distribution), Bar (Visitors by Source), Line (Daily Visitors), Doughnut (Device Usage), Horizontal Bar (Top Countries), Area (Revenue Growth), and Line (Bounce Rate Trend).
2. WHEN a filter is changed, THE System SHALL update all charts to reflect the new filtered dataset without requiring a full page reload.
3. WHEN chart data is fetched, THE System SHALL return data in a format compatible with Chart.js datasets.
4. WHEN no data exists for a chart in the selected filter period, THE System SHALL return empty datasets so the chart renders without errors.

---

### Requirement 8: Visitor Table

**User Story:** As a Website_Owner, I want to browse individual visitor records in a searchable, sortable table, so that I can investigate specific sessions.

#### Acceptance Criteria

1. THE System SHALL return visitor records with columns: Visitor ID, Visit Date, Website, Traffic Source, Country, Device, Browser, Session Duration, Pages Viewed, Bounce status, and Conversion status.
2. WHEN a search term is submitted, THE System SHALL return only visitor records where at least one text field matches the search term (case-insensitive).
3. WHEN a sort field and direction are specified, THE System SHALL return visitor records ordered by that field.
4. THE System SHALL support pagination: WHEN a page number and page size are specified, THE System SHALL return the corresponding page of results along with the total record count.
5. WHEN a Website_Owner requests a CSV export, THE System SHALL return all matching visitor records (respecting active filters) as a downloadable CSV file.
6. WHEN a Website_Owner requests a PDF export, THE System SHALL return a formatted PDF document containing all matching visitor records.

---

### Requirement 9: Reports

**User Story:** As a Website_Owner, I want to download analytics reports for different time periods, so that I can share data with stakeholders.

#### Acceptance Criteria

1. THE System SHALL support report generation for Daily, Weekly, Monthly, and Custom Date Range periods.
2. WHEN a report is requested, THE System SHALL aggregate all relevant metrics for the specified period and return a downloadable file.
3. WHEN a custom date range report is requested with an end date before the start date, THE System SHALL return a 400 error.
4. WHEN a report is requested for a period with no data, THE System SHALL return an empty report file rather than an error.

---

### Requirement 10: AI Insights

**User Story:** As a Website_Owner, I want automatically generated text insights about my traffic data, so that I can quickly understand key takeaways without manually analysing charts.

#### Acceptance Criteria

1. WHEN a Website_Owner requests AI insights for a website and date range, THE System SHALL return a list of natural-language insight strings derived from the analytics data.
2. THE System SHALL generate insights covering at minimum: top traffic source by visitor count, traffic source with highest conversion rate, traffic source with lowest bounce rate, and dominant device type.
3. WHEN insufficient data exists to generate a meaningful insight, THE System SHALL omit that insight rather than return a misleading statement.
4. WHEN analytics data changes (new visits tracked), THE System SHALL recalculate insights on the next request so they reflect current data.

---

### Requirement 11: Admin Panel

**User Story:** As an Admin, I want to manage all users and websites on the platform, so that I can maintain service quality and handle policy violations.

#### Acceptance Criteria

1. WHEN an Admin requests the user list, THE System SHALL return all registered users with their account details and website counts.
2. WHEN an Admin requests the website list, THE System SHALL return all registered websites across all users.
3. WHEN an Admin deletes a website, THE System SHALL remove the Website record and all associated Visitor records.
4. WHEN an Admin deletes a user account, THE System SHALL remove the user and all associated websites and visitor data.
5. WHEN a non-Admin user attempts to access Admin endpoints, THE System SHALL return a 403 Forbidden response.

---

### Requirement 12: Settings

**User Story:** As a Website_Owner, I want to manage my account settings, so that I can keep my profile and preferences up to date.

#### Acceptance Criteria

1. WHEN a Website_Owner updates their Full Name, Company Name, or password via the settings page, THE System SHALL persist the changes and return a success response.
2. WHEN a Website_Owner changes their password, THE System SHALL require the current password for verification before accepting the new password.
3. WHEN a password change request is received with an incorrect current password, THE System SHALL reject the request with a 401 error.
4. THE System SHALL support toggling between dark mode and light mode, persisting the preference in the user's browser.

---

### Requirement 13: UI and Responsiveness

**User Story:** As a Website_Owner, I want a modern, responsive interface, so that I can use the platform on any device.

#### Acceptance Criteria

1. THE System SHALL render all pages correctly on screen widths from 320px to 2560px without horizontal scrolling.
2. THE System SHALL provide a sidebar navigation on desktop and a collapsible mobile menu on screens narrower than 768px.
3. THE System SHALL display loading animations while data is being fetched from the API.
4. THE System SHALL apply smooth CSS transitions when switching between pages or updating chart data.
5. WHERE dark mode is enabled, THE System SHALL apply a consistent dark colour scheme across all pages and components.
