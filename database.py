"""
database.py - Database operations for E-Waste Collection System.
Uses Python's built-in sqlite3 module so no external database server is needed.
"""

import sqlite3
import random
import os
from datetime import datetime, timedelta

DB_FILE = os.path.join(os.path.dirname(__file__), 'ewaste.db')
SCHEMA_FILE = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_db_connection():
    """Establishes a connection to the SQLite database with dictionary-like row access."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def generate_tracking_id():
    """Generates a unique human-friendly tracking ID like EW-74920."""
    return f"EW-{random.randint(10000, 99999)}"


def init_db():
    """Initializes tables using schema.sql and seeds demo records if database is empty."""
    with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.executescript(schema_sql)

    # Check if requests table already has records; if not, insert initial sample records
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

        cursor.executemany("""
            INSERT INTO pickup_requests (
                tracking_id, full_name, phone, email, address, city, pincode,
                device_type, quantity, pickup_date, notes, status, admin_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_requests)

        conn.commit()

    conn.close()


def create_pickup_request(data):
    """Inserts a new pickup request into the database and returns the generated tracking ID."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Generate unique tracking ID
    while True:
        tracking_id = generate_tracking_id()
        cursor.execute("SELECT id FROM pickup_requests WHERE tracking_id = ?", (tracking_id,))
        if not cursor.fetchone():
            break

    cursor.execute("""
        INSERT INTO pickup_requests (
            tracking_id, full_name, phone, email, address, city, pincode,
            device_type, quantity, pickup_date, notes, status, admin_notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', '')
    """, (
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
    conn.close()
    return tracking_id


def get_request_by_tracking_id(tracking_id):
    """Fetches a single request using the unique tracking ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pickup_requests WHERE UPPER(tracking_id) = UPPER(?)", (tracking_id.strip(),))
    row = cursor.fetchone()
    conn.close()
    return row


def get_requests_by_phone(phone):
    """Fetches all pickup requests matching a given phone number."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Normalize phone search to match digits
    clean_phone = phone.strip()
    cursor.execute("SELECT * FROM pickup_requests WHERE phone LIKE ? ORDER BY created_at DESC", (f"%{clean_phone}%",))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_request_by_id(request_id):
    """Fetches a request by its primary key ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pickup_requests WHERE id = ?", (request_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def get_all_requests(status_filter=None, search_query=None):
    """Fetches all requests with optional status filtering and keyword search."""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM pickup_requests WHERE 1=1"
    params = []

    if status_filter and status_filter.lower() != 'all':
        query += " AND status = ?"
        params.append(status_filter)

    if search_query:
        query += " AND (tracking_id LIKE ? OR full_name LIKE ? OR phone LIKE ? OR city LIKE ? OR device_type LIKE ?)"
        term = f"%{search_query.strip()}%"
        params.extend([term, term, term, term, term])

    query += " ORDER BY created_at DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_request_status(request_id, new_status, admin_notes=""):
    """Updates the status and admin notes of a pickup request."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        UPDATE pickup_requests
        SET status = ?, admin_notes = ?, updated_at = ?
        WHERE id = ?
    """, (new_status, admin_notes.strip(), now, request_id))

    conn.commit()
    conn.close()


def delete_request(request_id):
    """Deletes a pickup request by its ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pickup_requests WHERE id = ?", (request_id,))
    conn.commit()
    conn.close()


def get_dashboard_stats():
    """Calculates summary statistics for the admin dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total FROM pickup_requests")
    total = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) AS pending FROM pickup_requests WHERE status = 'Pending'")
    pending = cursor.fetchone()['pending']

    cursor.execute("SELECT COUNT(*) AS scheduled FROM pickup_requests WHERE status = 'Scheduled'")
    scheduled = cursor.fetchone()['scheduled']

    cursor.execute("SELECT COUNT(*) AS collected FROM pickup_requests WHERE status = 'Collected'")
    collected = cursor.fetchone()['collected']

    cursor.execute("SELECT COUNT(*) AS completed FROM pickup_requests WHERE status = 'Completed'")
    completed = cursor.fetchone()['completed']

    cursor.execute("SELECT COALESCE(SUM(quantity), 0) AS total_items FROM pickup_requests WHERE status IN ('Collected', 'Completed')")
    items_recycled = cursor.fetchone()['total_items']

    conn.close()
    return {
        'total': total,
        'pending': pending,
        'scheduled': scheduled,
        'collected': collected,
        'completed': completed,
        'items_recycled': items_recycled
    }


def save_contact_message(name, email, phone, subject, message):
    """Saves a message submitted via the Contact Us form."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO contact_messages (name, email, phone, subject, message)
        VALUES (?, ?, ?, ?, ?)
    """, (name.strip(), email.strip(), phone.strip() if phone else '', subject.strip(), message.strip()))
    conn.commit()
    conn.close()
