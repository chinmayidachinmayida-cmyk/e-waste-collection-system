"""
app.py - Main Flask Application for E-Waste Collection System.
College Mini-Project Implementation using Flask, SQLite, HTML5, CSS3, and JavaScript.
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime
import re
import os
import hmac
import database

app = Flask(__name__)
# Secret key for flash messages and session management
# In production, set the SECRET_KEY environment variable to a strong random value.
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Admin Credentials (configurable via environment variables for security)
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')


@app.before_request
def setup_database_once():
    """Ensure database tables and initial demo seeds are ready before any request."""
    if not hasattr(app, '_db_initialized'):
        database.init_db()
        app._db_initialized = True


# ==========================================
# PUBLIC ROUTES
# ==========================================

@app.route('/')
def home():
    """Home page explaining the critical importance of e-waste recycling."""
    stats = database.get_dashboard_stats()
    return render_template('index.html', stats=stats)


@app.route('/about')
def about():
    """About page detailing toxic hazards of e-waste, eco-benefits, and circular economy."""
    return render_template('about.html')


@app.route('/request', methods=['GET', 'POST'])
def request_pickup():
    """Pickup request form with comprehensive validation and SQLite database persistence."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        address = request.form.get('address', '').strip()
        city = request.form.get('city', '').strip()
        pincode = request.form.get('pincode', '').strip()
        device_type = request.form.get('device_type', '').strip()
        quantity_str = request.form.get('quantity', '').strip()
        pickup_date = request.form.get('pickup_date', '').strip()
        notes = request.form.get('notes', '').strip()

        # Validate form inputs
        errors = []

        if not full_name or len(full_name) < 2:
            errors.append("Please enter a valid full name (at least 2 characters).")

        # Phone validation: exactly 10 digits
        clean_phone = re.sub(r'[\s\-+]', '', phone)
        if not clean_phone or not clean_phone.isdigit() or len(clean_phone) < 10:
            errors.append("Please provide a valid 10-digit mobile phone number.")

        if email and not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
            errors.append("Please enter a valid email address.")

        if not address or len(address) < 6:
            errors.append("Please enter a detailed street/door address for the pickup team.")

        if not city:
            errors.append("Please specify your city or town.")

        if not pincode or not pincode.isdigit() or len(pincode) < 4:
            errors.append("Please provide a valid postal pincode / zip code.")

        valid_device_types = [
            'Smartphones / Tablets',
            'Laptops / Computers',
            'Home Appliances',
            'TV / Monitors / Screens',
            'Cables & Chargers',
            'Batteries & Powerbanks',
            'Printers & Scanners',
            'Other Electronics'
        ]
        if not device_type or device_type not in valid_device_types:
            errors.append("Please select a valid electronic device category.")

        try:
            quantity = int(quantity_str)
            if quantity < 1 or quantity > 500:
                errors.append("Quantity must be between 1 and 500 items.")
        except (ValueError, TypeError):
            errors.append("Please enter a valid numeric item quantity.")
            quantity = 1

        # Date validation: must be present and not in past
        if not pickup_date:
            errors.append("Please select a preferred pickup date.")
        else:
            try:
                selected_date = datetime.strptime(pickup_date, "%Y-%m-%d").date()
                if selected_date < datetime.now().date():
                    errors.append("Preferred pickup date cannot be in the past.")
            except ValueError:
                errors.append("Invalid date format. Please choose a valid calendar date.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template(
                'request.html',
                form_data=request.form,
                valid_device_types=valid_device_types,
                today_date=datetime.now().strftime("%Y-%m-%d")
            )

        # Insert into SQLite Database
        tracking_id = database.create_pickup_request({
            'full_name': full_name,
            'phone': clean_phone,
            'email': email,
            'address': address,
            'city': city,
            'pincode': pincode,
            'device_type': device_type,
            'quantity': quantity,
            'pickup_date': pickup_date,
            'notes': notes
        })

        flash("Your pickup request has been successfully scheduled!", "success")
        return redirect(url_for('request_success', tracking_id=tracking_id))

    valid_device_types = [
        'Smartphones / Tablets',
        'Laptops / Computers',
        'Home Appliances',
        'TV / Monitors / Screens',
        'Cables & Chargers',
        'Batteries & Powerbanks',
        'Printers & Scanners',
        'Other Electronics'
    ]
    return render_template(
        'request.html',
        form_data={},
        valid_device_types=valid_device_types,
        today_date=datetime.now().strftime("%Y-%m-%d")
    )


@app.route('/request-success/<tracking_id>')
def request_success(tracking_id):
    """Displays the confirmed pickup tracking card and unique reference ID."""
    request_data = database.get_request_by_tracking_id(tracking_id)
    if not request_data:
        flash("Tracking record not found.", "warning")
        return redirect(url_for('track_status'))
    return render_template('request_success.html', req=request_data)


@app.route('/status', methods=['GET'])
def track_status():
    """Allows citizens to query status using their Tracking ID or Phone Number."""
    search_query = request.args.get('search', '').strip()
    result = None
    results_list = []
    has_searched = bool(search_query)

    if search_query:
        # Check if searching by tracking ID
        if search_query.upper().startswith('EW-'):
            result = database.get_request_by_tracking_id(search_query)
            if not result:
                flash(f"No pickup request found with Tracking ID '{search_query}'. Please check your spelling.", "warning")
        # Else check if searching by phone number
        elif re.sub(r'\D', '', search_query):
            phone_digits = re.sub(r'\D', '', search_query)
            matched_records = database.get_requests_by_phone(phone_digits)
            if matched_records:
                if len(matched_records) == 1:
                    result = matched_records[0]
                else:
                    results_list = matched_records
            else:
                # Fallback: check if user typed tracking ID without 'EW-'
                result = database.get_request_by_tracking_id(f"EW-{search_query}")
                if not result:
                    flash(f"No pickup requests found for '{search_query}'.", "warning")
        else:
            result = database.get_request_by_tracking_id(search_query)
            if not result:
                flash(f"No request found for '{search_query}'.", "warning")

    return render_template(
        'status.html',
        query=search_query,
        result=result,
        results_list=results_list,
        has_searched=has_searched
    )


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page with college collection hubs, helpline info, and inquiry submission."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not name or not email or not subject or not message:
            flash("Please fill in all mandatory fields before sending.", "danger")
            return render_template('contact.html', form_data=request.form)

        database.save_contact_message(name, email, phone, subject, message)
        flash("Thank you! Your message has been received. Our campus eco-coordinator will respond shortly.", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html', form_data={})


# ==========================================
# ADMIN ROUTES
# ==========================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin authentication using session."""
    if session.get('is_admin'):
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # Secure string comparison to prevent timing attacks
        if hmac.compare_digest(username, ADMIN_USERNAME) and hmac.compare_digest(password, ADMIN_PASSWORD):
            session['is_admin'] = True
            session['admin_user'] = username
            flash("Welcome back, Administrator!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid administrator credentials. Please try again.", "danger")

    return render_template('admin_login.html')


@app.route('/admin/logout')
def admin_logout():
    """Clears admin session."""
    session.pop('is_admin', None)
    session.pop('admin_user', None)
    flash("You have been safely logged out.", "info")
    return redirect(url_for('admin_login'))


@app.route('/admin')
def admin_dashboard():
    """Admin dashboard to inspect, filter, search, and update pickup request statuses."""
    if not session.get('is_admin'):
        flash("Please log in to access the Admin Control Dashboard.", "warning")
        return redirect(url_for('admin_login'))

    status_filter = request.args.get('status', 'all')
    search_query = request.args.get('q', '').strip()

    requests_list = database.get_all_requests(status_filter=status_filter, search_query=search_query)
    stats = database.get_dashboard_stats()

    return render_template(
        'admin_dashboard.html',
        requests=requests_list,
        stats=stats,
        current_filter=status_filter,
        search_query=search_query
    )


@app.route('/admin/update-status/<int:request_id>', methods=['POST'])
def admin_update_status(request_id):
    """Updates the status and logistics note for a specific pickup request."""
    if not session.get('is_admin'):
        flash("Unauthorized action.", "danger")
        return redirect(url_for('admin_login'))

    new_status = request.form.get('status', '').strip()
    admin_notes = request.form.get('admin_notes', '').strip()

    valid_statuses = ['Pending', 'Scheduled', 'Collected', 'Completed', 'Cancelled']
    if new_status in valid_statuses:
        database.update_request_status(request_id, new_status, admin_notes)
        flash(f"Request status successfully updated to '{new_status}'.", "success")
    else:
        flash("Invalid status selection provided.", "danger")

    # Maintain current filter when returning to dashboard
    current_filter = request.form.get('current_filter', 'all')
    return redirect(url_for('admin_dashboard', status=current_filter))


@app.route('/admin/delete/<int:request_id>', methods=['POST'])
def admin_delete(request_id):
    """Deletes a pickup request record."""
    if not session.get('is_admin'):
        flash("Unauthorized action.", "danger")
        return redirect(url_for('admin_login'))

    database.delete_request(request_id)
    flash("Pickup request record permanently deleted.", "info")
    return redirect(url_for('admin_dashboard'))


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', not_found=True), 404


if __name__ == '__main__':
    # Initialize DB upon direct execution
    database.init_db()
    print("=" * 60)
    print(" 🌱 E-Waste Collection System is running successfully!")
    print(" 🌐 Local URL: http://127.0.0.1:5000")
    print(f" 🛡️  Admin Portal: http://127.0.0.1:5000/admin/login (User: {ADMIN_USERNAME})")
    print("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)
