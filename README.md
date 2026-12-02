# 🌱 EcoCycle - E-Waste Collection & Recycling Management System

A beginner-friendly, responsive, and database-backed web application built with **Python Flask**, **SQLite**, and **Vanilla HTML/CSS/JavaScript**. Designed as a college mini-project to streamline electronic waste recycling, doorstep pickups, and real-time status dispatch tracking.

---

## 📋 Features

1. **Modern Green & White Public Portal**:
   - Clean, accessible user interface built with semantic HTML5 and responsive CSS variables.
   - Educational guide explaining hazardous electronic waste (Lead, Mercury, Cadmium, BFRs) and the economic value of urban mining.
   - Dynamic impact statistics banner and a 4-step workflow guide.

2. **Responsive Navigation Bar**:
   - Navigation links: **Home**, **About E-Waste**, **Request Pickup**, **Check Status**, **Contact**, and **Admin**.
   - Mobile-friendly hamburger menu for smartphones and tablets.

3. **Pickup Request Form with Validation**:
   - Collects citizen name, 10-digit mobile number, address, city, pincode, device category, quantity, preferred pickup date, and notes.
   - Dual-layer validation (client-side in JavaScript & server-side in Python).
   - Generates a unique Tracking ID (e.g., `EW-10021`) upon submission with an instant copy-to-clipboard button.

4. **Real-Time Status Tracking**:
   - Citizens can track requests by **Tracking ID** or registered **Phone Number**.
   - Visual 4-stage progress timeline:
     $$\text{Request Placed} \longrightarrow \text{Agent Scheduled} \longrightarrow \text{Items Collected} \longrightarrow \text{Recycled \& Closed}$$
   - Displays real-time logistics remarks and scheduling updates from the administration.

5. **Campus Drop-Off Hubs & Contact**:
   - Highlights campus drop-off bins, lab collection hours, and department helpline.
   - Working contact inquiry form persisted in SQLite.

6. **Admin Operations Dashboard**:
   - Authenticated session management with secure string comparison (`hmac.compare_digest`).
   - Summary metric cards (Total, Pending, Scheduled, Collected, Completed).
   - Status filter tabs (`Pending`, `Scheduled`, `Collected`, `Completed`, `Cancelled`) and keyword search.
   - Modal popup to update pickup request lifecycle states and append logistics remarks.
   - Record deletion functionality with confirmation prompts.

7. **Zero-Configuration SQLite Persistence**:
   - Lightweight **SQLite3** database (`ewaste.db`) requiring no external database servers.
   - Self-bootstrapping schema (`schema.sql`) and sample seed generator on initial run.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | HTML5, CSS3 (Custom Responsive Flexbox & Grid), Vanilla JavaScript |
| **Backend** | Python 3, Flask |
| **Database** | SQLite3 (local) / PostgreSQL via `DATABASE_URL` (Vercel cloud) |
| **Testing** | Built-in Python integration test suite (`test_app.py`) |

---

## 📂 Project Structure

```text
ewaste-collection-system/
├── api/
│   └── index.py            # Vercel serverless WSGI entrypoint
├── app.py                  # Main Flask application (routes, validation, sessions)
├── database.py             # Dual-mode SQLite & PostgreSQL query layer
├── schema.sql              # SQLite schema definition
├── requirements.txt        # Python dependencies (Flask, psycopg2-binary)
├── vercel.json             # Vercel routing & serverless function configuration
├── .vercelignore           # Files excluded from Vercel deployment bundle
├── .env.example            # Environment variables configuration template
├── .gitignore              # Git ignore rules for Python, SQLite, OS, & secrets
├── run.bat                 # Windows one-click startup launcher
├── test_app.py             # Automated integration test suite
├── README.md               # Project documentation & setup guide
├── static/
│   ├── css/
│   │   └── style.css       # Green-and-white theme stylesheet & media queries
│   └── js/
│       └── main.js         # Mobile navbar, form validation, modal controls
└── templates/
    ├── base.html           # Master layout with navbar, alerts, & footer
    ├── index.html          # Public home page
    ├── about.html          # Educational guide on toxins & urban mining
    ├── request.html        # Doorstep pickup booking form
    ├── request_success.html# Confirmation receipt with unique tracking ID
    ├── status.html         # Live request tracking & visual timeline
    ├── contact.html        # Campus drop centers & inquiry form
    ├── admin_login.html    # Administrator authentication page
    └── admin_dashboard.html# Logistics control dashboard & status updater
```

---

## 🚀 Getting Started

### Prerequisites
* **Python 3.8 or newer** installed on your system.
* **Git** installed on your machine.

---

### Step 1: Clone the Repository
```bash
git clone https://github.com/<your-username>/ewaste-collection-system.git
cd ewaste-collection-system
```

---

### Step 2: (Recommended) Create a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

### Step 4: Configure Environment Variables

Copy the provided `.env.example` file to create your local `.env`:

**Windows:**
```cmd
copy .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Customize the values in `.env` as needed:
```env
SECRET_KEY=your-random-secret-key-here
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-strong-password-here
```

*(If environment variables are not set during local testing, sensible development defaults are used automatically).*

---

### Step 5: Run the Application

**Using the Windows Batch Runner:**
Double-click `run.bat` or run:
```cmd
run.bat
```

**Using the Command Line:**
```bash
python app.py
```

Open your browser and navigate to:
* **Public Site**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
* **Admin Login**: [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login)

---

## ☁️ Deploying to Vercel (With Permanent Cloud Database)

This repository includes `vercel.json`, `api/index.py`, and PostgreSQL support in `database.py` so you can deploy directly from GitHub to Vercel:

1. **Create a Free PostgreSQL Database** (e.g., via [Neon](https://neon.tech) or Vercel Marketplace Postgres) and copy its `DATABASE_URL` connection string (`postgresql://...`).
2. **Import Repository on Vercel**:
   - Go to [vercel.com/new](https://vercel.com/new) and import your GitHub repository.
   - Leave the Framework Preset as **Other** (Vercel automatically detects `vercel.json` and `api/index.py`).
3. **Add Environment Variables** in **Project Settings → Environment Variables**:
   - `DATABASE_URL` = your Neon/PostgreSQL connection string
   - `SECRET_KEY` = a strong random string
   - `ADMIN_USERNAME` = your chosen admin username
   - `ADMIN_PASSWORD` = your chosen strong admin password
4. **Deploy**: Click **Deploy** (or redeploy after saving environment variables). Tables and initial demo records are created automatically on first request.

*(Note: If `DATABASE_URL` is omitted on Vercel, the app falls back to temporary `/tmp/ewaste.db` storage so it won't crash, though records in `/tmp` reset across serverless restarts).*

---

## 🧪 Running Automated Tests

Run the built-in test suite to verify routes, validation, database operations, and admin controls:

```bash
python test_app.py
```

Expected output:
```text
Beginning integration tests for EcoCycle Flask app...
  ✓ GET / returned 200 OK
  ✓ GET /about returned 200 OK
  ✓ GET /request returned 200 OK
  ✓ GET /status returned 200 OK
  ✓ GET /contact returned 200 OK
  ✓ GET /admin/login returned 200 OK
  ✓ POST /request successfully saved record and rendered confirmation with Tracking ID
  ✓ GET /status?search={tracking_id} successfully retrieved the record and timeline
  ✓ POST /admin/login successfully authenticated admin session
  ✓ POST /admin/update-status successfully updated request state
  ✓ POST /contact successfully saved contact message

🎉 ALL TESTS PASSED SUCCESSFULLY! The application is fully functional and ready.
```

---

## 🔒 Security & Best Practices

1. **Environment Variables**: Secret keys and admin credentials are read via `os.environ` so secrets are never hardcoded in source control.
2. **Timing Attack Protection**: Admin authentication utilizes `hmac.compare_digest` for constant-time string comparison.
3. **Database Isolation**: The SQLite database file (`ewaste.db`) is excluded in `.gitignore` to prevent committing local data.
4. **Input Sanitization**: Server-side validation enforces telephone digit constraints, non-negative item quantities, and date sanity checks.

---

## 📜 License & Academic Notice

This project was developed as a college mini-project in Computer Science / Information Technology. Open-sourced under the MIT License for educational and community recycling initiatives.
