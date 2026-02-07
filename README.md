# Tracklyt

**A lightweight, self-hosted data tracking platform built with Django.**

Tracklyt lets you collect form submissions from any website via a simple REST API and view them through a clean, modern analytics dashboard. It was designed as a plug-and-play solution for developers who want to track webform data (orders, contact messages, signups, feedback) without relying on third-party analytics services.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Database Setup](#database-setup)
  - [Creating Your First Project](#creating-your-first-project)
  - [Running the Server](#running-the-server)
- [API Reference](#api-reference)
  - [Collect Data Endpoint](#collect-data-endpoint)
  - [Request Format](#request-format)
  - [Response Codes](#response-codes)
  - [Payload Conventions](#payload-conventions)
- [Dashboard](#dashboard)
  - [Dashboard Home](#dashboard-home)
  - [Submissions List](#submissions-list)
  - [Submission Detail](#submission-detail)
  - [Navigation](#navigation)
- [Integrating a Website](#integrating-a-website)
  - [Step 1: Get Your API Key](#step-1-get-your-api-key)
  - [Step 2: Add the Tracking Script](#step-2-add-the-tracking-script)
  - [Step 3: Send Form Data](#step-3-send-form-data)
  - [Example: Order Form](#example-order-form)
  - [Example: Contact Form](#example-contact-form)
- [Demo: La Croûte Dorée Bakery](#demo-la-croûte-dorée-bakery)
- [Configuration](#configuration)
  - [Timezone](#timezone)
  - [Multi-Project Support](#multi-project-support)
- [URL Routing](#url-routing)
- [Models Reference](#models-reference)
- [Views Reference](#views-reference)
- [Template Structure](#template-structure)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)
- [License](#license)

---

## Overview

Tracklyt works in three simple steps:

1. **Create a Project** in Django admin — this generates a unique API key.
2. **Add a JavaScript snippet** to your website that sends form data to Tracklyt's API.
3. **View submissions** in the Tracklyt dashboard with charts, filters, and detailed views.

```
┌─────────────────┐       POST /api/collect/       ┌──────────────────┐
│                  │  ───────────────────────────►  │                  │
│  Your Website    │     { api_key, data: {...} }   │   Tracklyt API   │
│  (any frontend)  │                                │   (Django)       │
│                  │  ◄───────────────────────────  │                  │
└─────────────────┘     { "status": "success" }     └────────┬─────────┘
                                                             │
                                                             ▼
                                                    ┌──────────────────┐
                                                    │   Dashboard      │
                                                    │   /dashboard/    │
                                                    │                  │
                                                    │  • Charts        │
                                                    │  • Filters       │
                                                    │  • Detail views  │
                                                    └──────────────────┘
```

---

## Features

**Data Collection API**
- Single REST endpoint for all form types
- UUID-based API key authentication per project
- Flexible JSON payload — no fixed schema required
- CORS-friendly, works from any frontend

**Analytics Dashboard**
- Real-time overview with stat cards (total submissions, today's count, orders, revenue)
- 7-day submission trend line chart
- Day-of-week distribution bar chart
- Recent submissions feed with click-through to details

**Submissions Management**
- Filterable list: by date range (today, yesterday, this week, month, custom), by form type, and full-text search
- Type-aware badges: Orders (green), Messages (blue), Unknown (gray)
- Click any row to see the full detail view

**Submission Detail View**
- Structured field cards (customer name, email, phone, notes)
- Order items table with quantities, unit prices, subtotals, and total
- Collapsible raw JSON payload with syntax highlighting and copy button
- Contextual "Back" link that returns to the correct filtered view

**Multi-Project Support**
- Sidebar project picker lets you switch between projects
- Each project has its own API key and isolated data
- All dashboard views are project-scoped

**Design**
- Light purple/blue theme with Roboto font
- SVG line icons throughout (no external icon libraries)
- Responsive layout with collapsible sidebar on mobile
- Smooth fade-up animations with staggered delays
- Chart.js integration for interactive visualizations

---

## Tech Stack

| Layer       | Technology                         |
|-------------|------------------------------------|
| Backend     | Python 3.x, Django 4.x+           |
| Database    | SQLite (default) / PostgreSQL      |
| Frontend    | Django Templates, vanilla CSS/JS   |
| Charts      | Chart.js 4.4                       |
| Fonts       | Google Fonts (Roboto, Roboto Mono) |
| Icons       | Inline SVG (no dependencies)       |

---

## Project Structure

```
tracklyt/                          # Django project root
├── tracklyt/                      # Project settings
│   ├── settings.py
│   ├── urls.py                    # Main URL config (includes app under 'api/')
│   └── wsgi.py
│
├── tracker/                       # Main app
│   ├── models.py                  # Project & Submission models
│   ├── views.py                   # API endpoint + dashboard views
│   ├── urls.py                    # App URL patterns
│   ├── admin.py                   # Admin registration
│   │
│   └── templates/
│       └── tracker/
│           ├── base.html              # Shared layout (sidebar, topbar, CSS, icons)
│           ├── dashboard_home.html    # Overview page with stats & charts
│           ├── submissions.html       # Filterable submissions list
│           └── submission_detail.html # Individual submission view
│
├── bakery-website/                # Demo site (optional)
│   └── index.html                 # La Croûte Dorée bakery frontend
│
├── db.sqlite3
├── manage.py
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.8 or later
- pip (Python package manager)
- Django 4.0 or later

### Installation

```bash
# Clone or create your project directory
mkdir tracklyt && cd tracklyt

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# Install Django
pip install django
```

### Database Setup

```bash
# Create the Django project (if starting fresh)
django-admin startproject tracklyt .
python manage.py startapp tracker

# After adding models to tracker/models.py, run:
python manage.py makemigrations tracker
python manage.py migrate

# Create an admin user
python manage.py createsuperuser
```

### Creating Your First Project

1. Start the server: `python manage.py runserver`
2. Go to `http://127.0.0.1:8000/admin/`
3. Log in with your superuser credentials
4. Click **Projects → Add Project**
5. Enter a name (e.g., "bakery_project")
6. Save — a UUID API key is auto-generated
7. Copy the API key from the project detail page

### Running the Server

```bash
python manage.py runserver
```

The dashboard is available at: `http://127.0.0.1:8000/api/dashboard/`

> **Note:** The `/api/` prefix comes from the main `tracklyt/urls.py` which includes the tracker app URLs under `path('api/', include('tracker.urls'))`. If your main `urls.py` uses a different prefix, adjust the URL accordingly.

---

## API Reference

### Collect Data Endpoint

```
POST /api/collect/
Content-Type: application/json
```

### Request Format

```json
{
  "api_key": "your-uuid-api-key-here",
  "data": {
    "form_type": "contact_message",
    "email": "user@example.com",
    "message": "Hello, I have a question.",
    "sent_at": "2026-02-07T12:30:00.000Z"
  }
}
```

| Field     | Type   | Required | Description                                      |
|-----------|--------|----------|--------------------------------------------------|
| `api_key` | string | Yes      | UUID API key from the Project model               |
| `data`    | object | Yes      | Arbitrary JSON payload (stored as-is in the database) |

### Response Codes

| Code | Response                              | Meaning                      |
|------|---------------------------------------|------------------------------|
| 200  | `{"status": "success"}`               | Submission saved             |
| 400  | `{"error": "POST only"}`             | Wrong HTTP method            |
| 400  | `{"error": "<message>"}`             | Malformed JSON or other error|
| 401  | `{"error": "Invalid API key"}`       | No project matches the key  |

### Payload Conventions

Tracklyt stores the `data` object as-is with no fixed schema. However, the dashboard recognizes certain field patterns for enhanced display:

**`form_type`** — The dashboard uses this to categorize submissions:
- `"bakery_order"` → Green "Order" badge, revenue tracking, order items table
- `"contact_message"` → Blue "Message" badge, email/message preview
- Any other value → Gray badge with the type name

**Order payload structure** (for full dashboard features):

```json
{
  "form_type": "bakery_order",
  "customer": {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@example.com",
    "phone": "+1 555-0123"
  },
  "items": [
    {
      "name": "Classic Baguette",
      "category": "Breads",
      "quantity": 2,
      "unit_price": 3.50,
      "subtotal": 7.00
    }
  ],
  "order_total": 7.00,
  "notes": "Pickup at 2pm",
  "ordered_at": "2026-02-07T12:00:00.000Z"
}
```

**Contact message payload structure:**

```json
{
  "form_type": "contact_message",
  "email": "user@example.com",
  "message": "I'd like to know about catering options.",
  "sent_at": "2026-02-07T12:00:00.000Z"
}
```

---

## Dashboard

All dashboard pages are accessible under `/api/dashboard/` (the `api/` prefix depends on your main URL configuration).

### Dashboard Home

**URL:** `/api/dashboard/`

The overview page displays:

- **4 Stat Cards:** Total submissions (all time), today's count, total orders, and cumulative revenue from orders. Each card has a colored accent bar and icon.
- **Line Chart:** 7-day submission trend showing daily counts with an area fill gradient.
- **Bar Chart:** Day-of-week distribution showing which days receive the most submissions.
- **Recent Submissions:** The latest 10 entries with type indicators (colored dots), preview text, and timestamps. Click any entry to view its details.

### Submissions List

**URL:** `/api/dashboard/submissions/`

A filterable, searchable table of all submissions:

- **Date Filters:** All, Today, Yesterday, This Week, This Month, or a custom date range picker
- **Type Filter:** Sidebar links pre-filter by form type (Orders, Messages), or view all
- **Search:** Full-text search across the entire JSON payload
- **Table Columns:** Type (badge), Day of Week, Date & Time, Preview (smart extraction of key fields), and a click-through arrow
- **Result Count:** Shows the total matching results

### Submission Detail

**URL:** `/api/dashboard/submissions/<id>/`

A detailed view of a single submission:

- **Hero Card:** Submission ID, type badge, date/time, and total (for orders)
- **Structured Fields:** Auto-extracted cards for customer name, email, phone, notes (adapts based on form type)
- **Order Items Table:** For bakery orders — shows each item with quantity, category, and price in a clean grid layout, with a purple-highlighted total row
- **Collapsible Raw JSON:** Click to expand/collapse the syntax-highlighted payload with a "Copy JSON" button

### Navigation

The sidebar provides quick access to:

- **Dashboard** — Overview page
- **All Submissions** — Unfiltered list
- **Orders** — Pre-filtered to `form_type=bakery_order`
- **Messages** — Pre-filtered to `form_type=contact_message`
- **Export CSV** — Downloads the current table view as a CSV file
- **Project Picker** — Switch between projects (bottom of sidebar)

---

## Integrating a Website

### Step 1: Get Your API Key

From Django admin, copy the UUID API key for your project. Or use the shell:

```bash
python manage.py shell -c "from tracker.models import Project; p=Project.objects.first(); print(p.api_key)"
```

### Step 2: Add the Tracking Script

At the top of your website's `<script>` section:

```javascript
const TRACKLYT_URL = 'http://127.0.0.1:8000/api/collect/';
const TRACKLYT_API_KEY = 'paste-your-uuid-here';
```

For production, replace `127.0.0.1:8000` with your deployed server URL.

### Step 3: Send Form Data

Use `fetch()` to POST form data to the API:

```javascript
fetch(TRACKLYT_URL, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    api_key: TRACKLYT_API_KEY,
    data: {
      form_type: 'your_form_type',
      // ... your form fields
    }
  })
})
.then(response => {
  if (!response.ok) {
    return response.json().then(err => { throw new Error(err.error); });
  }
  return response.json();
})
.then(data => {
  if (data.status === 'success') {
    console.log('Submission tracked!');
  }
})
.catch(err => {
  console.error('Tracklyt error:', err);
});
```

> **Important:** Always check `response.ok` before parsing JSON. If the API returns an error (401, 400), the response body contains an error message, not a success status.

### Example: Order Form

```javascript
function placeOrder(event) {
  event.preventDefault();
  const form = event.target;

  const orderData = {
    api_key: TRACKLYT_API_KEY,
    data: {
      form_type: 'bakery_order',
      customer: {
        first_name: form.firstName.value,
        last_name: form.lastName.value,
        email: form.email.value,
        phone: form.phone.value,
      },
      items: cartItems.map(item => ({
        name: item.name,
        category: item.category,
        quantity: item.qty,
        unit_price: item.price,
        subtotal: item.price * item.qty,
      })),
      order_total: calculateTotal(),
      notes: form.notes.value || '',
      ordered_at: new Date().toISOString(),
    }
  };

  fetch(TRACKLYT_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(orderData)
  })
  .then(response => {
    if (!response.ok) throw new Error('Server error');
    return response.json();
  })
  .then(data => {
    alert('Order placed successfully!');
  })
  .catch(err => {
    alert('Order failed: ' + err.message);
  });
}
```

### Example: Contact Form

```javascript
document.getElementById('contactForm').addEventListener('submit', function(e) {
  e.preventDefault();

  fetch(TRACKLYT_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      api_key: TRACKLYT_API_KEY,
      data: {
        form_type: 'contact_message',
        email: e.target.email.value,
        message: e.target.message.value,
        sent_at: new Date().toISOString(),
      }
    })
  })
  .then(response => {
    if (!response.ok) throw new Error('Server error');
    return response.json();
  })
  .then(() => alert('Message sent!'))
  .catch(err => alert('Failed: ' + err.message));
});
```

---

## Demo: La Croûte Dorée Bakery

The project includes a fully functional demo bakery website (`bakery-website/index.html`) that demonstrates Tracklyt integration. It features:

- **16 products** across 4 categories (Breads, Pastries, Desserts, Drinks)
- **Category tabs** with animated filtering
- **Shopping cart** with add/remove, quantity adjustment, and total calculation
- **Checkout modal** with customer form that sends `bakery_order` submissions to Tracklyt
- **Contact form** that sends `contact_message` submissions to Tracklyt
- **Responsive design** with scroll reveal animations and sticky navbar

**Setup:**
1. Open `bakery-website/index.html` in a text editor
2. Find line with `const TRACKLYT_API_KEY = 'PASTE_API_KEY_HERE';`
3. Replace `PASTE_API_KEY_HERE` with your actual project API key
4. Open the file in a browser (or serve via Live Server)
5. Place orders and send messages — they appear in the Tracklyt dashboard

---

## Configuration

### Timezone

Tracklyt respects Django's timezone settings. All datetimes are stored in UTC and converted to your local timezone for display using `timezone.localtime()`.

In your `settings.py`:

```python
TIME_ZONE = 'Asia/Kolkata'   # Your timezone
USE_TZ = True                # Required — keeps UTC in the database
```

Common timezone values: `'US/Eastern'`, `'US/Pacific'`, `'Europe/London'`, `'Asia/Tokyo'`, `'Asia/Kolkata'`

### Multi-Project Support

Tracklyt supports multiple projects out of the box. Each project has:

- A unique name
- An auto-generated UUID API key
- Its own isolated set of submissions

Switch between projects using the dropdown at the bottom of the sidebar. All dashboard views, stats, and charts are scoped to the selected project.

The project is also passed as a URL parameter (`?project=1`), so you can bookmark specific project dashboards.

---

## URL Routing

### Main URLs (`tracklyt/urls.py`)

```python
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('tracker.urls')),
]
```

### App URLs (`tracker/urls.py`)

| Pattern                              | View                    | Name                    |
|--------------------------------------|-------------------------|-------------------------|
| `collect/`                           | `collect_data`          | `collect_data`          |
| `dashboard/`                         | `dashboard_home`        | `dashboard_home`        |
| `dashboard/submissions/`             | `dashboard_submissions` | `dashboard_submissions` |
| `dashboard/submissions/<int:pk>/`    | `dashboard_detail`      | `dashboard_detail`      |

**Resulting full URLs** (with `api/` prefix from main urls):

| Full URL                                    | Description                    |
|---------------------------------------------|--------------------------------|
| `POST /api/collect/`                        | Data collection endpoint       |
| `GET /api/dashboard/`                       | Dashboard overview             |
| `GET /api/dashboard/submissions/`           | Submissions list (filterable)  |
| `GET /api/dashboard/submissions/5/`         | Detail for submission #5       |

---

## Models Reference

### Project

```python
class Project(models.Model):
    name       = models.CharField(max_length=100)
    api_key    = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

| Field        | Type         | Description                                    |
|--------------|--------------|------------------------------------------------|
| `name`       | CharField    | Human-readable project name                    |
| `api_key`    | UUIDField    | Auto-generated UUID, used for API auth         |
| `created_at` | DateTimeField| Timestamp of creation                          |

### Submission

```python
class Submission(models.Model):
    project    = models.ForeignKey(Project, on_delete=models.CASCADE)
    payload    = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
```

| Field        | Type          | Description                                    |
|--------------|---------------|------------------------------------------------|
| `project`    | ForeignKey    | Links to the parent Project                    |
| `payload`    | JSONField     | Arbitrary JSON data (the `data` from the API)  |
| `created_at` | DateTimeField | Timestamp of when the submission was received  |

---

## Views Reference

### `collect_data(request)` — API Endpoint

Receives POST requests with `api_key` and `data`. Authenticates via the Project's UUID and stores the payload as a new Submission. Decorated with `@csrf_exempt` for cross-origin access.

### `dashboard_home(request)` — Overview Page

Computes aggregate stats (total, today, orders, revenue), generates Chart.js data for the 7-day trend and day-of-week distribution, and fetches the 10 most recent submissions.

### `dashboard_submissions(request)` — List Page

Applies date, type, and search filters to the submission queryset. Supports pre-filtering via URL parameters (e.g., `?form_type=bakery_order`).

### `dashboard_detail(request, pk)` — Detail Page

Fetches a single submission by primary key, extracts structured fields based on `form_type`, and renders the full payload with syntax highlighting.

### Helper Functions

| Function      | Purpose                                                              |
|---------------|----------------------------------------------------------------------|
| `_base_ctx()` | Shared context for all views — projects list, selected project, counts |
| `_proc()`     | Converts a Submission into a template-friendly dict with local time   |
| `_filter()`   | Applies date range, form type, and search filters                     |

---

## Template Structure

### `base.html` — Shared Layout

Contains the complete page shell: sidebar with navigation, topbar with title and action buttons, CSS custom properties (theming), inline SVG icon definitions, and JavaScript utilities (project switcher, CSV export, JSON syntax highlighter).

### `dashboard_home.html` — Overview

Extends `base.html`. Renders the 4 stat cards, 2 Chart.js charts, and the recent submissions list. Chart configuration uses Django template variables for data injection.

### `submissions.html` — List View

Extends `base.html`. Contains the filter bar (date pills, type filter, search input) and the submissions table. Preserves filter state across navigation via hidden form inputs.

### `submission_detail.html` — Detail View

Extends `base.html`. Renders the hero card, structured field grid, order items table (for orders), and a collapsible raw JSON section.

---

## Troubleshooting

### Orders not appearing in the dashboard

**Cause:** The API key in your website doesn't match any Project in the database.

**Fix:** Verify the API key:
```bash
python manage.py shell -c "from tracker.models import Project; [print(p.name, p.api_key) for p in Project.objects.all()]"
```
Copy the exact UUID and paste it into your website's `TRACKLYT_API_KEY` constant.

### "Order failed: Unexpected token '<'" error

**Cause:** The fetch URL is wrong — the server is returning an HTML 404 page instead of JSON.

**Fix:** Check that `TRACKLYT_URL` in your website matches the actual endpoint. If your main `urls.py` includes the app under `api/`, the URL should be `http://127.0.0.1:8000/api/collect/` (not `/api/api/collect/`).

### Times showing in UTC instead of local timezone

**Cause:** `TIME_ZONE` or `USE_TZ` not set correctly in `settings.py`.

**Fix:** Ensure both are set:
```python
TIME_ZONE = 'Asia/Kolkata'
USE_TZ = True
```

### Duplicate submissions appearing

**Cause:** The form's submit handler is attached more than once (e.g., two `DOMContentLoaded` blocks calling `initContactForm()`).

**Fix:** Ensure you only have one `DOMContentLoaded` block in your website's JavaScript. Check with:
```javascript
// In browser console:
getEventListeners(document.getElementById('contactForm'))
```

### Dashboard shows no stat cards or charts

**Cause:** No project exists in the database, or no submissions yet.

**Fix:** Create a project via Django admin, then submit test data:
```bash
curl -X POST http://127.0.0.1:8000/api/collect/ \
  -H "Content-Type: application/json" \
  -d '{"api_key":"your-uuid-here","data":{"form_type":"contact_message","email":"test@test.com","message":"Hello"}}'
```

### Products not showing on the bakery demo site

**Cause:** The HTML file is truncated or the `DOMContentLoaded` init block is missing.

**Fix:** Re-download the bakery `index.html` and verify it ends with a proper `</script></body></html>` closing. The `DOMContentLoaded` block must call `renderProducts()`.

---

## Future Enhancements

- User authentication for the dashboard (currently open access)
- Webhook notifications for new submissions
- Email alerts for specific form types or thresholds
- Pagination for large submission sets
- API rate limiting per project
- Data export in JSON/Excel formats
- Custom form type definitions per project
- Real-time updates via WebSocket

---

## License

This project was built as a personal/educational project. Feel free to use, modify, and distribute as needed.

---

*Built with Django · Styled with care · Powered by Tracklyt*
