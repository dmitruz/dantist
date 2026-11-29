# 🦷 Vash Stomatolog: Dental Clinic Website

[![Tests](https://github.com/dmitruz/dantist/actions/workflows/tests.yml/badge.svg)](https://github.com/dmitruz/dantist/actions/workflows/tests.yml)
[![Deploy](https://github.com/dmitruz/dantist/actions/workflows/deploy.yml/badge.svg)](https://github.com/dmitruz/dantist/actions/workflows/deploy.yml)

A full-stack website for a private dental practice in Khmelnytskyi, Ukraine: a service catalogue with price lists, real Google reviews, a photo gallery, contacts, and an **online appointment request form** that notifies the doctor in Telegram the moment a patient submits it.

**🌐 Live demo:** https://dmitruz.github.io/dantist/

> The site interface is in Ukrainian, as it targets local patients.

<!-- Add a screenshot: save it as docs/screenshot.png and uncomment the line below
![Home page](docs/screenshot.png)
-->

---

## Features

**For patients**

- Home page with a hero section, service overview, certificates, gallery, reviews and a contact block with a map.
- 10 service pages (consultation, anaesthesia, therapy, endodontics, whitening, periodontology, emergency care, prosthodontics, surgery, implantology). Each opens in the same window via React Router.
- Each service page shows an illustration, a description and the **full price list** for that service.
- Real Google reviews that link to the clinic's Google reviews page.
- "Book an appointment" modal form (first name, last name, phone, email) with validation.
- Responsive layout for phones, tablets and desktops.

**For the clinic**

- Requests are stored in PostgreSQL and managed in the Django admin panel (with a processing status).
- **Instant Telegram notifications** to the doctor and the owner for every new request.
- Content (services, prices, reviews, contact details) lives in plain files under `frontend/src/data` and `frontend/src/config`, so it can be updated without touching component code.

---

## Architecture

```mermaid
flowchart LR
    P[Patient] --> F["React SPA<br/>GitHub Pages"]
    F -->|"POST /api/appointments/"| B["Django REST API<br/>Render"]
    B --> D[("PostgreSQL<br/>Neon")]
    B -->|Bot API| T["Telegram<br/>doctor and owner"]
    A[Administrator] -->|/admin| B
```

The frontend and backend are deployed independently and communicate over a REST API. CORS is restricted to the frontend origin.

---

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | React 18, TypeScript, Vite, React Router v6, plain CSS (custom properties, no UI library) |
| Backend | Python 3.12, Django 5, Django REST Framework, django-cors-headers |
| Database | PostgreSQL (local), Neon (production), `psycopg`, `dj-database-url` |
| Server | gunicorn, WhiteNoise (static files) |
| Notifications | Telegram Bot API (standard library only, no extra dependencies) |
| Testing | pytest, pytest-django |
| CI/CD | GitHub Actions (backend tests, frontend deployment) |
| Hosting | Render (API), GitHub Pages (site), Neon (database) |

---

## Repository structure

```
dantist/
├── .github/workflows/
│   ├── deploy.yml          # build and deploy the frontend to GitHub Pages
│   └── tests.yml           # pytest on every push / pull request
├── backend/
│   ├── config/             # Django project (settings, urls, wsgi)
│   ├── appointments/       # appointments app
│   │   ├── models.py       # Appointment model
│   │   ├── serializers.py  # validation (including phone number)
│   │   ├── views.py        # public POST endpoint
│   │   ├── admin.py        # admin panel
│   │   ├── signals.py      # signal fired after a request is created
│   │   ├── notifications.py# Telegram delivery
│   │   └── test_api.py     # API tests
│   ├── build.sh            # Render build script
│   ├── conftest.py         # pytest fixtures
│   ├── pytest.ini
│   └── requirements*.txt
└── frontend/
    ├── public/
    └── src/
        ├── assets/         # photos, gallery, SVG service illustrations
        ├── components/     # Header, Hero, Services, Reviews, Gallery, PriceList…
        ├── pages/          # pages (home, service page, 404)
        ├── context/        # booking modal state
        ├── data/           # services, prices, reviews
        ├── config/         # clinic details (address, phone, links)
        ├── styles/         # global styles
        └── types/          # TypeScript types
```

---

## Getting started

### Requirements

Node.js 20+, Python 3.12+, PostgreSQL 14+.

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows (Git Bash): source .venv/Scripts/activate
# Linux / macOS:      source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-string
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173

# Local PostgreSQL
DB_NAME=dental
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Optional: Telegram notifications
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

Run migrations and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API: http://localhost:8000/api/appointments/ · Admin: http://localhost:8000/admin/

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Site: http://localhost:5173. Requests to `/api` are proxied to `localhost:8000` automatically.

To point the frontend at a different backend (for example the one on Render), create `frontend/.env.local`:

```env
VITE_API_URL=https://your-backend.onrender.com
```

---

## API

### `POST /api/appointments/`

Creates an appointment request. No authentication required.

```json
{
  "first_name": "Ivan",
  "last_name": "Petrenko",
  "phone": "+380681234567",
  "email": "ivan@example.com"
}
```

| Status | Meaning |
|---|---|
| `201 Created` | Request saved, notification sent |
| `400 Bad Request` | Invalid data (the response lists errors per field) |
| `429 Too Many Requests` | Rate limit exceeded: 20 requests per hour per IP address |

---

## Telegram notifications

1. Create a bot with [@BotFather](https://t.me/BotFather) and save the token.
2. Every recipient opens the bot and presses **Start**.
3. Find your chat ID, for example with [@userinfobot](https://t.me/userinfobot).
4. Set the environment variables (separate several recipients with commas):

```env
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=111111111,222222222
```

The message is sent from a separate thread after the request is committed to the database (`transaction.on_commit`), so a Telegram failure can never block a patient's submission. If the variables are not set, notifications are simply disabled.

---

## Testing

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```

The tests cover: creating a request, rejecting invalid data, triggering the Telegram notification only for valid requests, and the rate limit. Telegram is replaced with a stub in tests.

> The PostgreSQL user needs the `CREATEDB` privilege: pytest-django creates a separate `test_*` database, so real data is never touched. Never run the tests with a `DATABASE_URL` that points to a production database.

In GitHub Actions the tests run automatically on every push to `main` and on every pull request, against a temporary PostgreSQL container.

---

## Deployment

### Backend: Render + Neon

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn config.wsgi:application` |

Environment variables: `PYTHON_VERSION`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS` (the frontend origin, without a trailing slash), `DATABASE_URL` (the Neon connection string), `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, and `DJANGO_SUPERUSER_*` to create the admin account automatically. `build.sh` installs dependencies, collects static files and applies migrations.

### Frontend: GitHub Pages

Deployment runs automatically on every push to `main` (`deploy.yml`). The build uses the `pages` mode (`npm run build:pages`) with the base path `/dantist/`. The API address is passed to the workflow via `VITE_API_URL`. For SPA routing, `index.html` is copied to `404.html`.

For Netlify or any other host, a regular `npm run build` is enough (`public/_redirects` is already included).

---

## Security

- Secrets (bot token, Django secret key, database URL) live only in environment variables and are never committed.
- The public endpoint is rate limited and all input is validated on the server.
- In production `DEBUG` is off, secure cookies and HTTPS redirects are enabled.
- CORS and CSRF are configured for specific origins only.

---

## Roadmap

- [ ] Complete the price lists (whitening, implantology, emergency care)
- [ ] Opening hours and the clinic's email address
- [ ] Detailed descriptions for each service
- [ ] Deploy the frontend to a custom domain (Netlify)
- [ ] Load testing (Locust)
- [ ] Frontend build check in CI

---

## Author

**Dmytro**: [GitHub @dmitruz](https://github.com/dmitruz)

The design and structure were inspired by modern dental clinic websites. All texts, prices, reviews and photos belong to the clinic.
