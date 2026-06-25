# QRMaster Pro

A modern QR Code Generator built with Flask. Generate, customize, save, search,
and track QR codes for URLs, text, phone numbers, emails, WhatsApp, WiFi,
contacts (vCard), social links, and business cards.

This is the **MVP core** of the larger QRMaster Pro spec: authentication,
QR generation + customization, history, and an analytics dashboard. See
[Roadmap](#roadmap--not-yet-implemented) below for what's deferred to a
follow-up phase.

## Features (this build)

- **Auth**: registration, login, logout, profile editing. Passwords hashed
  with PBKDF2 (werkzeug). CSRF protection on every form (Flask-WTF).
- **QR Generation**: URL, text, phone, email, WhatsApp, WiFi, vCard, social,
  business card.
- **Customization**: foreground/background color, size, border, rounded
  modules, error-correction level (L/M/Q/H), logo overlay, live client-side
  preview.
- **Download formats**: PNG, JPG, SVG.
- **History**: search by title, filter by type, sort, pagination, delete,
  detail view. Guests can generate/download but only registered users can
  save to history.
- **Dashboard**: total QR codes, total downloads, type distribution and
  6-month usage trend, rendered with Chart.js.
- **Dark / light mode** toggle (Bootstrap 5 `data-bs-theme`).
- **Tests**: pytest suite covering auth and QR generation/history (run
  against SQLite in-memory so no DB server is needed to test).

## Tech Stack

Flask 3, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate, MySQL
(PyMySQL driver), `qrcode` + Pillow, Bootstrap 5, Chart.js.

## Project Structure

```
qrmaster-pro/
├── app/
│   ├── __init__.py          # app factory
│   ├── extensions.py        # db, login_manager, csrf, migrate
│   ├── models/               # User, QRCode, Download, ActivityLog
│   ├── auth/                 # forms.py, routes.py
│   ├── qr/                   # forms.py, generator.py, routes.py
│   ├── dashboard/             # routes.py
│   ├── templates/
│   └── static/
│       ├── css/style.css
│       ├── js/main.js        # theme toggle
│       ├── js/qr_form.js     # dynamic fields + live preview
│       └── uploads/          # generated QR images + logos (gitignored)
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_qr.py
├── migrations/                # created by `flask db init`
├── config.py
├── run.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup

### 1. Clone & create a virtual environment

```bash
git clone <your-repo-url> qrmaster-pro
cd qrmaster-pro
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set:

```
SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">
DATABASE_URL=mysql+pymysql://<user>:<password>@<host>:3306/qrmaster_pro
```

### 3. Create the MySQL database

```sql
CREATE DATABASE qrmaster_pro CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'qrmaster_user'@'localhost' IDENTIFIED BY 'qrmaster_pass';
GRANT ALL PRIVILEGES ON qrmaster_pro.* TO 'qrmaster_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4. Run migrations

```bash
export FLASK_APP=run.py
flask db init        # first time only
flask db migrate -m "Initial schema"
flask db upgrade
```

### 5. Run the app

```bash
python run.py
# visit http://localhost:5000
```

### Production

```bash
gunicorn -w 4 -b 0.0.0.0:8000 "run:app"
```

Set `FLASK_CONFIG=production` and put Nginx in front of Gunicorn as a
reverse proxy (Docker/Nginx configs are part of the deferred deployment
phase — see Roadmap).

## Running Tests

Tests run against SQLite in-memory automatically (`TestingConfig` in
`config.py`), so no MySQL server is required to test:

```bash
pip install -r requirements.txt
pytest tests/ -v --cov=app
```

> **Note on verification**: every Python file and Jinja2 template in this
> project has been checked for syntax errors, but the test suite has **not**
> been executed end-to-end in the environment that generated this code,
> because that sandbox has no network access to install Flask-SQLAlchemy,
> Flask-Login, Flask-WTF, Flask-Migrate, or the `qrcode` package. Please run
> `pytest -v` yourself after installing requirements — if anything fails,
> it's almost certainly a small, fixable issue (e.g. a library version
> mismatch), not a structural problem with the app.

## Roadmap / Not Yet Implemented

These were in the original spec but are deferred to keep this MVP focused
and verifiable:

- Forgot-password flow & email verification (needs SMTP/mail provider config)
- REST API + JWT auth layer
- Reports module (PDF/CSV/Excel export)
- Dockerfile / docker-compose / Nginx config / Gunicorn config files
- Bonus features: QR scanner, dynamic/expiring QR codes, click tracking,
  URL shortener, bulk CSV generation, admin dashboard
- 80% formal coverage target (current suite covers core auth + QR flows,
  but hasn't been measured with `pytest-cov` since it couldn't run here)

Happy to build any of these next — just say which one.

## Security Notes

- Passwords hashed with PBKDF2-SHA256 (werkzeug), never stored in plain text.
- CSRF protection enabled globally via Flask-WTF.
- File uploads restricted to PNG/JPG, max 5MB (`MAX_CONTENT_LENGTH`).
- Use HTTPS in production and set `SESSION_COOKIE_SECURE = True`
  (already set in `ProductionConfig`).
- Rotate `SECRET_KEY` and DB credentials before deploying publicly; never
  commit `.env` (already in `.gitignore`).
