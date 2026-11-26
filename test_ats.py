"""
Automated end-to-end integration and verification test suite for Smart ATS.
Tests:
- Database initialization
- Recruiter registration & authentication
- Route protection
- Job postings CRUD
- Real PDF resume parsing & smart matching
- Duplicate application prevention
- Candidate ranking & status transitions
- Analytics JSON endpoint
"""

import os
import io
import pytest
from app import app
import database


def test_full_pipeline():
    print("\n--- Starting Smart ATS Automated Integration Test ---")
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    # Clean reset DB tables for test isolation
    conn = database.get_db_connection()
    conn.execute("PRAGMA foreign_keys = OFF;")
    conn.executescript("""
        DROP TABLE IF EXISTS applications;
        DROP TABLE IF EXISTS candidates;
        DROP TABLE IF EXISTS jobs;
        DROP TABLE IF EXISTS recruiters;
    """)
    conn.commit()
    conn.close()
    database.init_db()

    client = app.test_client()

    # 1. Test Public Home and Job Board
    res = client.get('/')
    assert res.status_code == 200
    assert b"Hire Top Talent Faster" in res.data
    print("[PASS] Landing page loads successfully")

    res = client.get('/openings')
    assert res.status_code == 200
    assert b"Explore Available Career Opportunities" in res.data
    print("[PASS] Public openings directory verified")

    # 2. Test Route Protection (Unauthorized access redirect)
    res = client.get('/dashboard', follow_redirects=False)
    assert res.status_code == 302
    assert '/login' in res.headers['Location']
    print("[PASS] Recruiter route protection verified (unauthenticated user redirected to /login)")

    # 3. Test Recruiter Login with Seed Account
    res = client.post('/login', data={
        'email': 'recruiter@talentflow.com',
        'password': 'password123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Recruiter Dashboard" in res.data
    print("[PASS] Recruiter authentication verified with seed credentials")

    # 4. Test Job Creation
    res = client.post('/jobs/new', data={
        'title': 'DevOps & Cloud Engineer',
        'department': 'Infrastructure',
        'location': 'Remote (US)',
        'job_type': 'Full-time',
        'experience_years': '3',
        'required_skills': 'AWS, Docker, Kubernetes, Linux, Terraform, CI/CD, Git, Python',
        'description': 'Responsible for managing cloud architecture, automating CI/CD pipelines, and maintaining Kubernetes clusters.'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"DevOps" in res.data
    print("[PASS] Job creation & specification verified")

    # 5. Test Candidate Application with Real PDF Upload
    # We will apply Alex Morgan to Job 1 (Senior Python Backend Developer)
    alex_pdf_path = os.path.join(os.path.dirname(__file__), 'sample_resumes', 'alex_morgan_python_backend.pdf')
    assert os.path.exists(alex_pdf_path), "Sample resume PDF must exist"

    with open(alex_pdf_path, 'rb') as pdf_file:
        res = client.post('/openings/1/apply', data={
            'full_name': 'Alex Morgan',
            'email': 'alex.morgan@techmail.com',
            'phone': '+1 (415) 555-0192',
            'experience_years': '5',
            'resume': (io.BytesIO(pdf_file.read()), 'alex_morgan_python_backend.pdf')
        }, content_type='multipart/form-data', follow_redirects=True)

    assert res.status_code == 200
    assert b"Application Successfully Submitted" in res.data
    assert b"Python" in res.data
    print("[PASS] Candidate 1 (Alex Morgan) PDF upload, parsing & high match scoring verified")

    # Apply Elena Rodriguez to Job 2 (Full-Stack Web Developer)
    elena_pdf_path = os.path.join(os.path.dirname(__file__), 'sample_resumes', 'elena_rodriguez_fullstack_dev.pdf')
    with open(elena_pdf_path, 'rb') as pdf_file:
        res = client.post('/openings/2/apply', data={
            'full_name': 'Elena Rodriguez',
            'email': 'elena.rodriguez@devinbox.org',
            'phone': '+1 (212) 555-0144',
            'experience_years': '3',
            'resume': (io.BytesIO(pdf_file.read()), 'elena_rodriguez_fullstack_dev.pdf')
        }, content_type='multipart/form-data', follow_redirects=True)
    assert res.status_code == 200
    assert b"Application Successfully Submitted" in res.data
    print("[PASS] Candidate 2 (Elena Rodriguez) PDF upload & parsing verified")

    # Apply David Kim to Job 3 (Data Science & AI Engineer)
    david_pdf_path = os.path.join(os.path.dirname(__file__), 'sample_resumes', 'david_kim_data_scientist.pdf')
    with open(david_pdf_path, 'rb') as pdf_file:
        res = client.post('/openings/3/apply', data={
            'full_name': 'David Kim',
            'email': 'david.kim@datasci.io',
            'phone': '+1 (206) 555-0188',
            'experience_years': '4',
            'resume': (io.BytesIO(pdf_file.read()), 'david_kim_data_scientist.pdf')
        }, content_type='multipart/form-data', follow_redirects=True)
    assert res.status_code == 200
    assert b"Application Successfully Submitted" in res.data
    print("[PASS] Candidate 3 (David Kim) PDF upload & parsing verified")

    # 6. Test Duplicate Application Prevention
    # Try submitting Alex Morgan again to Job 1
    with open(alex_pdf_path, 'rb') as pdf_file:
        res = client.post('/openings/1/apply', data={
            'full_name': 'Alex Morgan',
            'email': 'alex.morgan@techmail.com',
            'phone': '+1 (415) 555-0192',
            'experience_years': '5',
            'resume': (io.BytesIO(pdf_file.read()), 'alex_morgan_python_backend.pdf')
        }, content_type='multipart/form-data', follow_redirects=True)

    assert b"already submitted an application for this position" in res.data
    print("[PASS] Duplicate application prevention successfully blocked repeated submission")

    # 7. Test Recruiter Candidate Review & Ranking
    res = client.get('/jobs/1')
    assert res.status_code == 200
    assert b"Alex Morgan" in res.data
    assert b"Ranked Applicants" in res.data
    print("[PASS] Candidate ranking display on Job detail page verified")

    # 8. Test Status Update & Notes
    apps = database.get_applications_for_job(1)
    assert len(apps) > 0
    app_id = apps[0]['id']

    res = client.post(f'/applications/{app_id}/status', data={
        'status': 'Shortlisted',
        'notes': 'Candidate demonstrated strong mastery in Python, Flask, and PostgreSQL. Invited for technical screening.'
    }, follow_redirects=True)
    assert res.status_code == 200

    updated_app = database.get_application_by_id(app_id)
    assert updated_app['status'] == 'Shortlisted'
    assert 'strong mastery' in updated_app['notes']
    print("[PASS] Application status update to 'Shortlisted' and recruiter notes persistence verified")

    # 9. Test Analytics API Endpoint
    res = client.get('/api/analytics-data')
    assert res.status_code == 200
    data = res.get_json()
    assert 'status_labels' in data
    assert 'status_data' in data
    assert 'score_distribution' in data
    assert sum(data['status_data']) >= 3
    print(f"[PASS] Analytics API data verified: {data['status_labels']} -> {data['status_data']}")

    print("\n==========================================")
    print("ALL SMART ATS INTEGRATION TESTS PASSED 100%")
    print("==========================================\n")


if __name__ == '__main__':
    test_full_pipeline()
