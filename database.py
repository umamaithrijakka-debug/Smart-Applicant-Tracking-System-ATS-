import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database', 'ats.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')


def get_db_connection():
    """Establish connection to SQLite database with Row factory enabled."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Initialize database tables using schema.sql and seed sample recruiter if empty."""
    conn = get_db_connection()
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    seed_demo_data()


def seed_demo_data():
    """Seed sample recruiter and initial jobs for demonstration purposes."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if recruiter already exists
    cursor.execute("SELECT id FROM recruiters WHERE email = ?", ('recruiter@talentflow.com',))
    recruiter = cursor.fetchone()

    if not recruiter:
        cursor.execute(
            """
            INSERT INTO recruiters (name, email, company_name, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                'Sarah Jenkins',
                'recruiter@talentflow.com',
                'TalentFlow Tech',
                generate_password_hash('password123')
            )
        )
        recruiter_id = cursor.lastrowid

        # Insert 3 sample jobs
        sample_jobs = [
            (
                recruiter_id,
                'Senior Python Backend Developer',
                'Engineering',
                'Remote / Hybrid (San Francisco, CA)',
                'Full-time',
                4,
                'Python, Flask, Django, SQL, PostgreSQL, Docker, REST API, Git, Redis',
                'We are seeking a seasoned Senior Python Backend Developer to design, build, and maintain high-performance microservices, RESTful APIs, and database models. The ideal candidate has deep expertise in Python web frameworks, robust database design, and containerized deployments.'
            ),
            (
                recruiter_id,
                'Full-Stack Web Developer',
                'Product Engineering',
                'New York, NY (On-site)',
                'Full-time',
                2,
                'JavaScript, TypeScript, React, Node.js, HTML5, CSS3, SQL, Git, REST API',
                'Join our product squad to build responsive, accessible web interfaces and scalable backend services. You will collaborate closely with UX designers and backend engineers to craft seamless experiences.'
            ),
            (
                recruiter_id,
                'Data Science & AI Engineer',
                'AI & Analytics',
                'Remote',
                'Full-time',
                3,
                'Python, Machine Learning, NLP, Pandas, NumPy, Scikit-learn, SQL, PyTorch, Data Analysis',
                'Help build intelligent algorithms, NLP pipelines, and data processing models that transform raw datasets into actionable predictive insights.'
            )
        ]

        cursor.executemany(
            """
            INSERT INTO jobs (recruiter_id, title, department, location, job_type, experience_years, required_skills, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_jobs
        )
        conn.commit()

    conn.close()


# ==================== RECRUITER QUERIES ====================

def get_recruiter_by_email(email):
    conn = get_db_connection()
    recruiter = conn.execute("SELECT * FROM recruiters WHERE LOWER(email) = LOWER(?)", (email.strip(),)).fetchone()
    conn.close()
    return recruiter


def get_recruiter_by_id(recruiter_id):
    conn = get_db_connection()
    recruiter = conn.execute("SELECT * FROM recruiters WHERE id = ?", (recruiter_id,)).fetchone()
    conn.close()
    return recruiter


def create_recruiter(name, email, company_name, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    try:
        cursor.execute(
            """
            INSERT INTO recruiters (name, email, company_name, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), email.strip().lower(), company_name.strip(), password_hash)
        )
        conn.commit()
        recruiter_id = cursor.lastrowid
        return recruiter_id, None
    except sqlite3.IntegrityError:
        return None, "An account with this email address already exists."
    finally:
        conn.close()


# ==================== JOB QUERIES ====================

def create_job(recruiter_id, title, department, location, job_type, experience_years, required_skills, description):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO jobs (recruiter_id, title, department, location, job_type, experience_years, required_skills, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (recruiter_id, title.strip(), department.strip(), location.strip(), job_type, experience_years, required_skills.strip(), description.strip())
    )
    conn.commit()
    job_id = cursor.lastrowid
    conn.close()
    return job_id


def get_all_jobs(recruiter_id=None):
    conn = get_db_connection()
    if recruiter_id:
        jobs = conn.execute(
            """
            SELECT j.*, 
                   COUNT(a.id) as total_applicants,
                   SUM(CASE WHEN a.status = 'Shortlisted' THEN 1 ELSE 0 END) as shortlisted_count
            FROM jobs j
            LEFT JOIN applications a ON j.id = a.job_id
            WHERE j.recruiter_id = ?
            GROUP BY j.id
            ORDER BY j.created_at DESC
            """,
            (recruiter_id,)
        ).fetchall()
    else:
        jobs = conn.execute(
            """
            SELECT j.*, r.company_name,
                   COUNT(a.id) as total_applicants
            FROM jobs j
            JOIN recruiters r ON j.recruiter_id = r.id
            LEFT JOIN applications a ON j.id = a.job_id
            GROUP BY j.id
            ORDER BY j.created_at DESC
            """
        ).fetchall()
    conn.close()
    return jobs


def get_active_jobs():
    conn = get_db_connection()
    jobs = conn.execute(
        """
        SELECT j.*, r.company_name, r.name as recruiter_name
        FROM jobs j
        JOIN recruiters r ON j.recruiter_id = r.id
        WHERE j.status = 'Active'
        ORDER BY j.created_at DESC
        """
    ).fetchall()
    conn.close()
    return jobs


def get_job_by_id(job_id):
    conn = get_db_connection()
    job = conn.execute(
        """
        SELECT j.*, r.company_name, r.name as recruiter_name, r.email as recruiter_email
        FROM jobs j
        JOIN recruiters r ON j.recruiter_id = r.id
        WHERE j.id = ?
        """,
        (job_id,)
    ).fetchone()
    conn.close()
    return job


def update_job(job_id, title, department, location, job_type, experience_years, required_skills, description, status):
    conn = get_db_connection()
    conn.execute(
        """
        UPDATE jobs
        SET title = ?, department = ?, location = ?, job_type = ?,
            experience_years = ?, required_skills = ?, description = ?, status = ?
        WHERE id = ?
        """,
        (title.strip(), department.strip(), location.strip(), job_type, experience_years, required_skills.strip(), description.strip(), status, job_id)
    )
    conn.commit()
    conn.close()


def delete_job(job_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()


# ==================== CANDIDATE & APPLICATION QUERIES ====================

def get_or_create_candidate(full_name, email, phone, experience_years):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    existing = cursor.fetchone()

    if existing:
        # Update phone or experience if provided
        cursor.execute(
            """
            UPDATE candidates
            SET full_name = ?, phone = ?, experience_years = ?
            WHERE id = ?
            """,
            (full_name.strip(), phone.strip(), experience_years, existing['id'])
        )
        conn.commit()
        candidate_id = existing['id']
    else:
        cursor.execute(
            """
            INSERT INTO candidates (full_name, email, phone, experience_years)
            VALUES (?, ?, ?, ?)
            """,
            (full_name.strip(), email.strip().lower(), phone.strip(), experience_years)
        )
        conn.commit()
        candidate_id = cursor.lastrowid

    conn.close()
    return candidate_id


def check_existing_application(job_id, candidate_id):
    conn = get_db_connection()
    app = conn.execute(
        "SELECT id FROM applications WHERE job_id = ? AND candidate_id = ?",
        (job_id, candidate_id)
    ).fetchone()
    conn.close()
    return app is not None


def create_application(job_id, candidate_id, resume_filename, extracted_skills, match_score, matched_skills, missing_skills):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO applications 
            (job_id, candidate_id, resume_filename, extracted_skills, match_score, matched_skills, missing_skills, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Applied')
            """,
            (job_id, candidate_id, resume_filename, extracted_skills, match_score, matched_skills, missing_skills)
        )
        conn.commit()
        application_id = cursor.lastrowid
        return application_id, None
    except sqlite3.IntegrityError:
        return None, "You have already submitted an application for this position."
    finally:
        conn.close()


def get_application_by_id(application_id):
    conn = get_db_connection()
    app = conn.execute(
        """
        SELECT a.*, 
               c.full_name, c.email as candidate_email, c.phone as candidate_phone, c.experience_years as candidate_exp,
               j.title as job_title, j.department, j.location, j.job_type, j.experience_years as required_exp,
               j.required_skills, j.recruiter_id
        FROM applications a
        JOIN candidates c ON a.candidate_id = c.id
        JOIN jobs j ON a.job_id = j.id
        WHERE a.id = ?
        """,
        (application_id,)
    ).fetchone()
    conn.close()
    return app


def get_applications_for_job(job_id, sort_by='score_desc'):
    conn = get_db_connection()
    order_clause = "a.match_score DESC, a.applied_at DESC"
    if sort_by == 'score_asc':
        order_clause = "a.match_score ASC"
    elif sort_by == 'date_desc':
        order_clause = "a.applied_at DESC"
    elif sort_by == 'date_asc':
        order_clause = "a.applied_at ASC"

    apps = conn.execute(
        f"""
        SELECT a.*, 
               c.full_name, c.email as candidate_email, c.phone as candidate_phone, c.experience_years as candidate_exp,
               j.title as job_title
        FROM applications a
        JOIN candidates c ON a.candidate_id = c.id
        JOIN jobs j ON a.job_id = j.id
        WHERE a.job_id = ?
        ORDER BY {order_clause}
        """,
        (job_id,)
    ).fetchall()
    conn.close()
    return apps


def get_all_applications(recruiter_id=None, job_id=None, status=None, search=None):
    conn = get_db_connection()
    query = """
        SELECT a.*, 
               c.full_name, c.email as candidate_email, c.phone as candidate_phone, c.experience_years as candidate_exp,
               j.title as job_title, j.department, j.required_skills
        FROM applications a
        JOIN candidates c ON a.candidate_id = c.id
        JOIN jobs j ON a.job_id = j.id
        WHERE 1=1
    """
    params = []

    if recruiter_id:
        query += " AND j.recruiter_id = ?"
        params.append(recruiter_id)

    if job_id:
        query += " AND a.job_id = ?"
        params.append(job_id)

    if status and status != 'All':
        query += " AND a.status = ?"
        params.append(status)

    if search:
        query += " AND (LOWER(c.full_name) LIKE ? OR LOWER(a.extracted_skills) LIKE ? OR LOWER(c.email) LIKE ?)"
        term = f"%{search.strip().lower()}%"
        params.extend([term, term, term])

    query += " ORDER BY a.match_score DESC, a.applied_at DESC"

    apps = conn.execute(query, params).fetchall()
    conn.close()
    return apps


def update_application_status(application_id, status, notes=None):
    conn = get_db_connection()
    if notes is not None:
        conn.execute(
            "UPDATE applications SET status = ?, notes = ? WHERE id = ?",
            (status, notes, application_id)
        )
    else:
        conn.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (status, application_id)
        )
    conn.commit()
    conn.close()


# ==================== ANALYTICS & DASHBOARD METRICS ====================

def get_recruiter_dashboard_stats(recruiter_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total Jobs
    cursor.execute("SELECT COUNT(*) FROM jobs WHERE recruiter_id = ?", (recruiter_id,))
    total_jobs = cursor.fetchone()[0]

    # Active Jobs
    cursor.execute("SELECT COUNT(*) FROM jobs WHERE recruiter_id = ? AND status = 'Active'", (recruiter_id,))
    active_jobs = cursor.fetchone()[0]

    # Total Applicants
    cursor.execute(
        """
        SELECT COUNT(a.id)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ?
        """,
        (recruiter_id,)
    )
    total_applicants = cursor.fetchone()[0]

    # Shortlisted Applicants
    cursor.execute(
        """
        SELECT COUNT(a.id)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ? AND a.status = 'Shortlisted'
        """,
        (recruiter_id,)
    )
    shortlisted = cursor.fetchone()[0]

    # Selected Applicants
    cursor.execute(
        """
        SELECT COUNT(a.id)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ? AND a.status = 'Selected'
        """,
        (recruiter_id,)
    )
    selected = cursor.fetchone()[0]

    # Rejected Applicants
    cursor.execute(
        """
        SELECT COUNT(a.id)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ? AND a.status = 'Rejected'
        """,
        (recruiter_id,)
    )
    rejected = cursor.fetchone()[0]

    # Pending / Under Review Applications
    cursor.execute(
        """
        SELECT COUNT(a.id)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ? AND a.status IN ('Applied', 'Under Review')
        """,
        (recruiter_id,)
    )
    pending = cursor.fetchone()[0]

    # Average Match Score
    cursor.execute(
        """
        SELECT AVG(a.match_score)
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ?
        """,
        (recruiter_id,)
    )
    avg_score_row = cursor.fetchone()[0]
    avg_score = round(avg_score_row, 1) if avg_score_row is not None else 0.0

    conn.close()

    return {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'total_applicants': total_applicants,
        'shortlisted': shortlisted,
        'selected': selected,
        'rejected': rejected,
        'pending': pending,
        'avg_score': avg_score
    }


def get_analytics_chart_data(recruiter_id):
    """Fetch structured data for Chart.js rendering."""
    conn = get_db_connection()

    # 1. Pipeline Status Breakdown
    status_rows = conn.execute(
        """
        SELECT a.status, COUNT(a.id) as count
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ?
        GROUP BY a.status
        """,
        (recruiter_id,)
    ).fetchall()

    all_statuses = ['Applied', 'Under Review', 'Shortlisted', 'Selected', 'Rejected']
    status_map = {row['status']: row['count'] for row in status_rows}
    status_counts = [status_map.get(s, 0) for s in all_statuses]

    # 2. Applicants per Job
    job_rows = conn.execute(
        """
        SELECT j.title, COUNT(a.id) as count
        FROM jobs j
        LEFT JOIN applications a ON j.id = a.job_id
        WHERE j.recruiter_id = ?
        GROUP BY j.id
        ORDER BY count DESC
        LIMIT 6
        """,
        (recruiter_id,)
    ).fetchall()

    job_titles = [row['title'] for row in job_rows]
    job_counts = [row['count'] for row in job_rows]

    # 3. Match Score Brackets
    score_rows = conn.execute(
        """
        SELECT 
            SUM(CASE WHEN a.match_score >= 80 THEN 1 ELSE 0 END) as high,
            SUM(CASE WHEN a.match_score >= 50 AND a.match_score < 80 THEN 1 ELSE 0 END) as medium,
            SUM(CASE WHEN a.match_score < 50 THEN 1 ELSE 0 END) as low
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.recruiter_id = ?
        """,
        (recruiter_id,)
    ).fetchone()

    score_distribution = {
        'high': score_rows['high'] or 0,
        'medium': score_rows['medium'] or 0,
        'low': score_rows['low'] or 0
    }

    conn.close()

    return {
        'status_labels': all_statuses,
        'status_data': status_counts,
        'job_labels': job_titles,
        'job_data': job_counts,
        'score_distribution': score_distribution
    }
