import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from datetime import datetime, timedelta
from app import app, ADMIN_USERNAME, ADMIN_PASSWORD
import database

def run_tests():
    print("Beginning integration tests for EcoCycle Flask app...")
    client = app.test_client()

    # 1. Test Public GET Routes
    endpoints = ['/', '/about', '/request', '/status', '/contact', '/admin/login']
    for ep in endpoints:
        resp = client.get(ep)
        assert resp.status_code == 200, f"Endpoint {ep} returned status {resp.status_code}"
        print(f"  ✓ GET {ep} returned 200 OK")

    # 2. Test Pickup Request Submission (POST /request)
    form_payload = {
        'full_name': 'Meera Krishnan',
        'phone': '9876543210',
        'email': 'meera@example.com',
        'address': '45 Lake View Road, Indiranagar',
        'city': 'Bengaluru',
        'pincode': '560038',
        'device_type': 'Smartphones / Tablets',
        'quantity': '2',
        'pickup_date': (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),
        'notes': 'Two old iPhones with cracked screens.'
    }
    resp = client.post('/request', data=form_payload, follow_redirects=True)
    assert resp.status_code == 200, f"Submit request returned status {resp.status_code}"
    assert b"EW-" in resp.data, "Tracking ID not found in confirmation page response"
    assert b"Meera Krishnan" in resp.data, "Citizen name not found in confirmation page"
    print("  ✓ POST /request successfully saved record and rendered confirmation with Tracking ID")

    # Extract the generated tracking ID from database
    requests = database.get_requests_by_phone('9876543210')
    assert len(requests) >= 2, "Expected saved record for Meera Krishnan"
    meera_req = [r for r in requests if r['full_name'] == 'Meera Krishnan'][0]
    tracking_id = meera_req['tracking_id']
    req_id = meera_req['id']
    print(f"  ✓ Extracted generated tracking ID: {tracking_id} (ID: {req_id})")

    # 3. Test Status Search by Tracking ID
    resp = client.get(f'/status?search={tracking_id}')
    assert resp.status_code == 200
    assert b"Smartphones / Tablets" in resp.data
    assert b"Pending" in resp.data
    print("  ✓ GET /status?search={tracking_id} successfully retrieved the record and timeline")

    # 4. Test Status Search by Phone Number
    resp = client.get('/status?search=9876543210')
    assert resp.status_code == 200
    assert b"Found" in resp.data or b"EW-" in resp.data
    print("  ✓ GET /status?search={phone} successfully returned matches")

    # 5. Test Admin Login
    login_resp = client.post('/admin/login', data={'username': ADMIN_USERNAME, 'password': ADMIN_PASSWORD}, follow_redirects=True)
    assert login_resp.status_code == 200
    assert b"Logistics Operations Dashboard" in login_resp.data
    print("  ✓ POST /admin/login successfully authenticated admin session")

    # 6. Test Admin Status Update (Update Meera's request to Scheduled)
    update_resp = client.post(f'/admin/update-status/{req_id}', data={
        'status': 'Scheduled',
        'admin_notes': 'Assigned to driver Suresh, pickup van #4.',
        'current_filter': 'all'
    }, follow_redirects=True)
    assert update_resp.status_code == 200
    print("  ✓ POST /admin/update-status successfully updated request state")

    # Verify updated status in SQLite
    updated_rec = database.get_request_by_id(req_id)
    assert updated_rec['status'] == 'Scheduled', f"Status not updated, got: {updated_rec['status']}"
    assert 'Suresh' in updated_rec['admin_notes']
    print("  ✓ Verified SQLite update: Status is now 'Scheduled' with custom logistics remarks")

    # 7. Test Contact Form Submission
    contact_payload = {
        'name': 'Prof. Swaminathan',
        'email': 'swami@college.edu',
        'phone': '9123456789',
        'subject': 'Laboratory CRT monitors disposal',
        'message': 'We have 25 legacy CRT monitors in Electronics Lab 3.'
    }
    contact_resp = client.post('/contact', data=contact_payload, follow_redirects=True)
    assert contact_resp.status_code == 200
    assert b"Thank you! Your message has been received" in contact_resp.data
    print("  ✓ POST /contact successfully saved contact message")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY! The application is fully functional and ready.")

if __name__ == '__main__':
    run_tests()
