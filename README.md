# 🚦 Smart Traffic Violation Logger

A production-structured Flask web application for traffic police to digitally manage
and track traffic violations. Officers can log challans, search records, update payment
status, and generate QR codes that link to a public-facing status page.

---

## 📁 Project Structure

```
smart_traffic_logger/
│
├── app.py                      # Application factory (entry point)
├── config.py                   # Dev / Prod / Test configuration
├── requirements.txt            # Python dependencies
├── seed_data.py                # Populate DB with 20 sample records
│
├── models/
│   ├── __init__.py             # Shared SQLAlchemy `db` instance
│   ├── violation.py            # Violation ORM model
│   └── user.py                 # Admin user ORM model (Flask-Login)
│
├── routes/
│   ├── __init__.py
│   ├── violations.py           # Blueprint: CRUD for violations
│   ├── admin.py                # Blueprint: login / logout / dashboard
│   └── public.py               # Blueprint: public QR scan status page
│
├── templates/
│   ├── base.html               # Master layout (navbar, flash, footer)
│   ├── add_violation.html      # Form to create a new challan
│   ├── history.html            # Searchable, filterable violation list
│   ├── challan.html            # Printable challan with QR code
│   ├── public_status.html      # Public page (no login) reached by QR scan
│   └── admin/
│       ├── login.html          # Officer login page
│       └── dashboard.html      # Statistics & recent violations dashboard
│
└── static/
    ├── css/style.css           # Custom styles (layered on Bootstrap 5)
    ├── js/main.js              # Client-side UX helpers
    └── qrcodes/                # Auto-generated QR PNG files (git-ignored)
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher
- pip

### 2. Clone / Download the project
```bash
git clone <repo-url> smart_traffic_logger
cd smart_traffic_logger
```

### 3. Create a virtual environment (recommended)
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the application
```bash
python app.py
```

The server starts at **http://127.0.0.1:5000**

> On first run, the SQLite database (`traffic_violations.db`) and the default
> admin account are created automatically.

### 6. (Optional) Load sample data
```bash
python seed_data.py
```
This inserts 20 realistic violation records with QR codes pre-generated.

---

## 🔐 Default Login Credentials

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

> ⚠️ Change the password in production by updating the hash in the database
> or adding a "change password" route.

---

## 🌐 URL Map

| URL                              | Access    | Description                        |
|----------------------------------|-----------|------------------------------------|
| `/`                              | Public    | Redirects to dashboard             |
| `/admin/login`                   | Public    | Officer login                      |
| `/admin/logout`                  | Auth      | Destroy session                    |
| `/admin/`                        | Auth      | Statistics dashboard               |
| `/violations/`                   | Auth      | List & search all violations       |
| `/violations/add`                | Auth      | Add new violation form             |
| `/violations/<id>/challan`       | Auth      | Printable challan + QR             |
| `/violations/<id>/pay`  (POST)   | Auth      | Mark challan as Paid               |
| `/violations/<id>/delete` (POST) | Auth      | Delete a record                    |
| `/public/status/<id>`            | **Public**| QR scan landing page (no login)    |

---

## ✨ Features

- **Add Violation** — vehicle number, type (13 categories), location, date, fine amount
- **Auto Status** — every new challan starts as `Unpaid`
- **QR Code** — generated on creation; links to `/public/status/<id>`
- **Public Status Page** — mobile-friendly, no login; accessible by QR scan
- **Search & Filter** — by vehicle number, type, status, date range
- **Pagination** — 10 records per page
- **Mark as Paid** — one-click from list or challan page
- **Delete Record** — also removes the QR code file
- **Admin Dashboard** — total/paid/unpaid counts, fine collection bar, violation type breakdown, recent 5 records
- **Admin Login** — Flask-Login with password hashing (Werkzeug)
- **Print Challan** — browser print button hides navbar/footer

---

## 🧪 Example Test Data

After running `python seed_data.py`:

| Vehicle     | Violation              | Fine    | Status |
|-------------|------------------------|---------|--------|
| TN09AB1234  | Wrong Side Driving     | ₹500    | Unpaid |
| TN22CD5678  | Drunk Driving          | ₹10,000 | Unpaid |
| KA01MN9876  | Overloading            | ₹2,000  | Unpaid |
| MH14PQ3456  | Triple Riding          | ₹1,000  | Paid   |
| DL7CAB0001  | Overspeeding           | ₹1,000  | Unpaid |
| AP29GH5555  | Using Mobile While Driving | ₹1,500 | Paid |

> 20 records total, ~35% pre-marked as Paid, spread across the last 90 days.

---

## 🔧 Configuration

Edit `config.py` or set environment variables:

| Variable      | Default                | Description                     |
|---------------|------------------------|---------------------------------|
| `SECRET_KEY`  | `dev-secret-key-…`     | Session signing key             |
| `DATABASE_URL`| `sqlite:///…/traffic_violations.db` | Database URI  |
| `BASE_URL`    | `http://127.0.0.1:5000`| Used in QR code links           |
| `FLASK_ENV`   | `development`          | Set to `production` to deploy   |

---

## 🚀 Production Notes

1. Set `SECRET_KEY` to a long random string in your environment.
2. Set `BASE_URL` to your public domain so QR codes link correctly.
3. Use Gunicorn or uWSGI behind Nginx instead of the dev server.
4. Back up `traffic_violations.db` regularly (or migrate to PostgreSQL).

```bash
# Example production start with Gunicorn
pip install gunicorn
SECRET_KEY="your-random-key" BASE_URL="https://yoursite.com" \
  gunicorn "app:create_app('production')" -w 2 -b 0.0.0.0:8000
```

---

## 📦 Dependencies

| Package            | Purpose                          |
|--------------------|----------------------------------|
| Flask              | Web framework                    |
| Flask-SQLAlchemy   | ORM / database integration       |
| Flask-Login        | Session-based authentication     |
| Flask-WTF          | CSRF protection                  |
| qrcode[pil]        | QR code image generation         |
| Pillow             | Image processing (required by qrcode) |
| Werkzeug           | Password hashing, WSGI utilities |
