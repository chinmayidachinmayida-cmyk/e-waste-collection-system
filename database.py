"""
database.py - Database operations for E-Waste Collection System.
Supports:
  1. PostgreSQL when DATABASE_URL (or POSTGRES_URL) is configured (recommended for Vercel).
  2. SQLite locally (ewaste.db) or temporary /tmp/ewaste.db on Vercel when no DATABASE_URL is set.
"""

import sqlite3
import random
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(__file__)
SCHEMA_FILE = os.path.join(BASE_DIR, 'schema.sql')


def get_database_url():
    """Returns a normalized PostgreSQL URL if configured, else None."""
    url = os.environ.get('DATABASE_URL') or os.environ.get('POSTGRES_URL')
    if url and url.startswith('postgres://'):
        url = url.replace('postgres://', 'postgresql://', 1)
    return url


def is_postgres():
    """Returns True when using a hosted PostgreSQL database."""
    return bool(get_database_url())


def get_sqlite_path():
    """Returns the SQLite file path, using /tmp on read-only serverless filesystems."""
    if os.environ.get('VERCEL'):
        return '/tmp/ewaste.db'
    return os.path.join(BASE_DIR, 'ewaste.db')


def get_db_connection():
    """Establishes a connection to PostgreSQL or SQLite with dict-like row access."""
    db_url = get_database_url()
    if db_url:
        import psycopg2
        import psycopg2.extras
        conn = psycopg2.connect(db_url, cursor_factory=psycopg2.extras.RealDictCursor)
        return conn

    conn = sqlite3.connect(get_sqlite_path())
    conn.row_factory = sqlite3.Row
    return conn


def _format_sql(query):
    """Converts SQLite '?' placeholders to PostgreSQL '%s' when needed."""
    if is_postgres():
        return query.replace('?', '%s')
    return query


def _execute(query, params=(), fetchone=False, fetchall=False, commit=False):
    """Runs a database query safely across both SQLite and PostgreSQL."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(_format_sql(query), params)
        result = None
        if fetchone:
            result = cursor.fetchone()
        elif fetchall:
            result = cursor.fetchall()
        if commit:
            conn.commit()
        return result
    finally:
        cursor.close()
        conn.close()


def generate_tracking_id():
    """Generates a unique human-friendly tracking ID like EW-74920."""
    return f"EW-{random.randint(10000, 99999)}"


def init_db():
    """Initializes tables and seeds initial demo records if the database is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        if is_postgres():
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pickup_requests (
                    id SERIAL PRIMARY KEY,
                    tracking_id TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    address TEXT NOT NULL,
                    city TEXT NOT NULL,
                    pincode TEXT NOT NULL,
                    device_type TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    pickup_date TEXT NOT NULL,
                    notes TEXT,
                    status TEXT NOT NULL DEFAULT 'Pending',
                    admin_notes TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contact_messages (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT,
                    subject TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
        else:
            with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            cursor.executescript(schema_sql)

        cursor.execute("SELECT COUNT(*) AS count FROM pickup_requests")
        count = cursor.fetchone()['count']

        if count == 0:
            sample_requests = [
                (
                    "EW-10021",
                    "Aarav Sharma",
                    "9876543210",
                    "aarav.sharma@example.com",
                    "Flat 402, Green Meadows, MG Road",
                    "Bengaluru",
                    "560001",
                    "Laptops / Computers",
                    2,
                    (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                    "Old Dell laptop with swollen battery and an unworking monitor.",
                    "Pending",
                    "Assigned to Zone 1 logistics team.",
                ),
                (
                    "EW-10022",
                    "Priya Patel",
                    "9823456789",
                    "priya.p@example.com",
                    "House No. 12, Sector 15, Vashi",
                    "Navi Mumbai",
                    "400703",
                    "Smartphones / Tablets",
                    3,
                    (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
                    "Three broken Android phones without chargers.",
                    "Scheduled",
                    "Pickup vehicle scheduled for 10:30 AM.",
                ),
                (
                    "EW-10023",
                    "Rohan Kulkarni",
                    "9911223344",
                    "rohan.k@example.com",
                    "Plot 88, Kothrud",
                    "Pune",
                    "411038",
                    "Home Appliances",
                    1,
                    (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
                    "Defunct microwave oven.",
                    "Collected",
                    "Received at recycling center sorting hub.",
                ),
                (
                    "EW-10024",
                    "Sneha Verma",
                    "9845012345",
                    "sneha.v@example.com",
                    "Block C, Indiranagar",
                    "Bengaluru",
                    "560038",
                    "Cables & Chargers",
                    8,
                    (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "Box of tangled charging cords, adapters, and VGA wires.",
                    "Completed",
                    "Extracted copper & safely shredded remaining plastics.",
                )
            ]

            if is_postgres():
                insert_sql = """
                    INSERT INTO pickup_requests (
                        tracking_id, full_name, phone, email, address, city, pincode,
                        device_type, quantity, pickup_date, notes, status, admin_notes
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (tracking_id) DO NOTHING
                """
            else:
                insert_sql = """
                    INSERT OR IGNORE INTO pickup_requests (
                        tracking_id, full_name, phone, email, address, city, pincode,
                        device_type, quantity, pickup_date, notes, status, admin_notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """

            cursor.executemany(insert_sql, sample_requests)
            conn.commit()
    finally:
        cursor.close()
        conn.close()


def create_pickup_request(data):
    """Inserts a new pickup request into the database and returns the generated tracking ID."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        while True:
            tracking_id = generate_tracking_id()
            cursor.execute(_format_sql("SELECT id FROM pickup_requests WHERE tracking_id = ?"), (tracking_id,))
            if not cursor.fetchone():
                break

        cursor.execute(_format_sql("""
            INSERT INTO pickup_requests (
                tracking_id, full_name, phone, email, address, city, pincode,
                device_type, quantity, pickup_date, notes, status, admin_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', '')
        """), (
            tracking_id,
            data['full_name'].strip(),
            data['phone'].strip(),
            data.get('email', '').strip(),
            data['address'].strip(),
            data['city'].strip(),
            data['pincode'].strip(),
            data['device_type'],
            int(data['quantity']),
            data['pickup_date'],
            data.get('notes', '').strip()
        ))

        conn.commit()
        return tracking_id
    finally:
        cursor.close()
        conn.close()


def get_request_by_tracking_id(tracking_id):
    """Fetches a single request using the unique tracking ID."""
    return _execute(
        "SELECT * FROM pickup_requests WHERE UPPER(tracking_id) = UPPER(?)",
        (tracking_id.strip(),),
        fetchone=True
    )


def get_requests_by_phone(phone):
    """Fetches all pickup requests matching a given phone number."""
    clean_phone = phone.strip()
    return _execute(
        "SELECT * FROM pickup_requests WHERE phone LIKE ? ORDER BY created_at DESC",
        (f"%{clean_phone}%",),
        fetchall=True
    )


def get_request_by_id(request_id):
    """Fetches a request by its primary key ID."""
    return _execute(
        "SELECT * FROM pickup_requests WHERE id = ?",
        (request_id,),
        fetchone=True
    )


def get_all_requests(status_filter=None, search_query=None):
    """Fetches all requests with optional status filtering and keyword search."""
    query = "SELECT * FROM pickup_requests WHERE 1=1"
    params = []

    if status_filter and status_filter.lower() != 'all':
        query += " AND status = ?"
        params.append(status_filter)

    if search_query:
        query += (
            " AND (LOWER(tracking_id) LIKE LOWER(?) OR LOWER(full_name) LIKE LOWER(?)"
            " OR phone LIKE ? OR LOWER(city) LIKE LOWER(?) OR LOWER(device_type) LIKE LOWER(?))"
        )
        term = f"%{search_query.strip()}%"
        params.extend([term, term, term, term, term])

    query += " ORDER BY created_at DESC"
    return _execute(query, tuple(params), fetchall=True)


def update_request_status(request_id, new_status, admin_notes=""):
    """Updates the status and admin notes of a pickup request."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _execute("""
        UPDATE pickup_requests
        SET status = ?, admin_notes = ?, updated_at = ?
        WHERE id = ?
    """, (new_status, admin_notes.strip(), now, request_id), commit=True)


def delete_request(request_id):
    """Deletes a pickup request by its ID."""
    _execute("DELETE FROM pickup_requests WHERE id = ?", (request_id,), commit=True)


def get_dashboard_stats():
    """Calculates summary statistics for the admin dashboard in a single query."""
    row = _execute("""
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END), 0) AS pending,
            COALESCE(SUM(CASE WHEN status = 'Scheduled' THEN 1 ELSE 0 END), 0) AS scheduled,
            COALESCE(SUM(CASE WHEN status = 'Collected' THEN 1 ELSE 0 END), 0) AS collected,
            COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0) AS completed,
            COALESCE(SUM(CASE WHEN status IN ('Collected', 'Completed') THEN quantity ELSE 0 END), 0) AS items_recycled
        FROM pickup_requests
    """, fetchone=True)

    return {
        'total': row['total'],
        'pending': row['pending'],
        'scheduled': row['scheduled'],
        'collected': row['collected'],
        'completed': row['completed'],
        'items_recycled': row['items_recycled']
    }


def save_contact_message(name, email, phone, subject, message):
    """Saves a message submitted via the Contact Us form."""
    _execute("""
        INSERT INTO contact_messages (name, email, phone, subject, message)
        VALUES (?, ?, ?, ?, ?)
    """, (name.strip(), email.strip(), phone.strip() if phone else '', subject.strip(), message.strip()), commit=True)
