import os
import uuid
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for, flash,
    session, jsonify, send_from_directory, abort
)
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash

import database
import resume_parser
import ats_matcher

# Application Configuration
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'smart-ats-secure-secret-key-2026')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max file upload size

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if uploaded file has allowed .pdf extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(f):
    """Decorator to protect recruiter-only routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'recruiter_id' not in session:
            flash("Please sign in to access the recruiter workspace.", "warning")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


# ==================== PUBLIC CANDIDATE PORTAL ====================

@app.route('/')
def index():
    """Home / Landing page."""
    featured_jobs = database.get_active_jobs()[:3]
    return render_template('index.html', featured_jobs=featured_jobs)


@app.route('/openings')
def public_jobs():
    """Public job directory for candidates."""
    jobs = database.get_active_jobs()
    return render_template('public_jobs.html', jobs=jobs)


@app.route('/openings/<int:job_id>')
def public_job_view(job_id):
    """View details of a specific job opening."""
    job = database.get_job_by_id(job_id)
    if not job or job['status'] != 'Active':
        flash("The requested job opening is not available.", "error")
        return redirect(url_for('public_jobs'))
    return render_template('public_job_view.html', job=job)


@app.route('/openings/<int:job_id>/apply', methods=['GET', 'POST'])
def apply_job(job_id):
    """Candidate job application submission with PDF resume upload and ATS parsing."""
    job = database.get_job_by_id(job_id)
    if not job or job['status'] != 'Active':
        flash("The requested job opening is no longer accepting applications.", "error")
        return redirect(url_for('public_jobs'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        
        try:
            experience_years = float(request.form.get('experience_years', 0))
        except (ValueError, TypeError):
            experience_years = 0.0

        # Input Validation
        if not full_name or not email or not phone:
            flash("Please fill in all required contact fields.", "error")
            return render_template('apply.html', job=job)

        # Resume File Validation
        if 'resume' not in request.files:
            flash("Please upload your resume document.", "error")
            return render_template('apply.html', job=job)

        file = request.files['resume']
        if file.filename == '' or not allowed_file(file.filename):
            flash("Only PDF format resumes (.pdf) are permitted.", "error")
            return render_template('apply.html', job=job)

        # Check Duplicate Application: candidate email + job_id
        candidate = database.get_or_create_candidate(full_name, email, phone, experience_years)
        candidate_id = candidate if isinstance(candidate, int) else candidate['id']

        if database.check_existing_application(job_id, candidate_id):
            flash("You have already submitted an application for this position. Duplicate applications are not allowed.", "error")
            return redirect(url_for('public_job_view', job_id=job_id))

        # Secure Unique Filename for PDF storage
        original_name = secure_filename(file.filename)
        unique_suffix = uuid.uuid4().hex[:8]
        safe_filename = f"{candidate_id}_{job_id}_{unique_suffix}_{original_name}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(file_path)

        # Smart ATS Resume Parsing
        try:
            parsed_data = resume_parser.parse_resume(file_path)
            extracted_skills = parsed_data['skills']
            extracted_skills_str = parsed_data['skills_str']
            resume_text = parsed_data['raw_text']
        except Exception as e:
            print(f"Error parsing resume: {e}")
            extracted_skills = []
            extracted_skills_str = ""
            resume_text = ""

        # Smart ATS Matching
        match_result = ats_matcher.calculate_match(
            job_required_skills_str=job['required_skills'],
            candidate_skills_list=extracted_skills,
            candidate_text=resume_text,
            candidate_exp=experience_years,
            required_exp=job['experience_years']
        )

        match_score = match_result['match_score']
        matched_skills_str = ", ".join(match_result['matched_skills'])
        missing_skills_str = ", ".join(match_result['missing_skills'])

        # Store Application Record
        app_id, err = database.create_application(
            job_id=job_id,
            candidate_id=candidate_id,
            resume_filename=safe_filename,
            extracted_skills=extracted_skills_str,
            match_score=match_score,
            matched_skills=matched_skills_str,
            missing_skills=missing_skills_str
        )

        if err:
            flash(err, "error")
            return redirect(url_for('public_job_view', job_id=job_id))

        candidate_obj = {'full_name': full_name, 'email': email, 'phone': phone}
        return render_template(
            'apply_success.html',
            job=job,
            candidate=candidate_obj,
            match_data=match_result,
            application_id=app_id
        )

    return render_template('apply.html', job=job)


# ==================== RECRUITER AUTHENTICATION ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Recruiter account registration."""
    if 'recruiter_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        company_name = request.form.get('company_name', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not email or not company_name or not password:
            flash("All fields are required.", "error")
            return render_template('register.html')

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template('register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template('register.html')

        recruiter_id, error = database.create_recruiter(name, email, company_name, password)
        if error:
            flash(error, "error")
            return render_template('register.html')

        flash("Account created successfully! You can now log in.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Recruiter login route."""
    if 'recruiter_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        recruiter = database.get_recruiter_by_email(email)
        if recruiter and check_password_hash(recruiter['password_hash'], password):
            session.clear()
            session['recruiter_id'] = recruiter['id']
            session['recruiter_name'] = recruiter['name']
            session['recruiter_email'] = recruiter['email']
            session['company_name'] = recruiter['company_name']
            flash(f"Welcome back, {recruiter['name']}!", "success")

            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash("Invalid email or password. Please try again.", "error")

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Recruiter logout."""
    session.clear()
    flash("You have been signed out safely.", "info")
    return redirect(url_for('login'))


# ==================== RECRUITER DASHBOARD & ANALYTICS ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """Recruiter overview dashboard."""
    recruiter_id = session['recruiter_id']
    stats = database.get_recruiter_dashboard_stats(recruiter_id)
    recent_apps = database.get_all_applications(recruiter_id=recruiter_id)[:6]
    jobs = database.get_all_jobs(recruiter_id=recruiter_id)
    return render_template(
        'dashboard.html',
        stats=stats,
        recent_apps=recent_apps,
        jobs=jobs,
        active_page='dashboard'
    )


@app.route('/analytics')
@login_required
def analytics_view():
    """Recruitment analytics dashboard with Chart.js."""
    recruiter_id = session['recruiter_id']
    stats = database.get_recruiter_dashboard_stats(recruiter_id)
    return render_template('analytics.html', stats=stats, active_page='analytics')


@app.route('/api/analytics-data')
@login_required
def api_analytics_data():
    """JSON API endpoint returning data for charts."""
    recruiter_id = session['recruiter_id']
    data = database.get_analytics_chart_data(recruiter_id)
    return jsonify(data)


# ==================== JOB MANAGEMENT ====================

@app.route('/jobs/manage')
@login_required
def jobs_manage():
    """Manage recruiter's job postings."""
    recruiter_id = session['recruiter_id']
    jobs = database.get_all_jobs(recruiter_id=recruiter_id)
    return render_template('jobs.html', jobs=jobs, active_page='jobs')


@app.route('/jobs/new', methods=['GET', 'POST'])
@login_required
def job_new():
    """Create a new job posting."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        department = request.form.get('department', '').strip()
        location = request.form.get('location', '').strip()
        job_type = request.form.get('job_type', 'Full-time')
        try:
            experience_years = int(request.form.get('experience_years', 0))
        except (ValueError, TypeError):
            experience_years = 0
        required_skills = request.form.get('required_skills', '').strip()
        description = request.form.get('description', '').strip()

        if not title or not department or not location or not required_skills or not description:
            flash("Please fill in all required job fields.", "error")
            return render_template('job_form.html', job=None, active_page='jobs')

        job_id = database.create_job(
            recruiter_id=session['recruiter_id'],
            title=title,
            department=department,
            location=location,
            job_type=job_type,
            experience_years=experience_years,
            required_skills=required_skills,
            description=description
        )

        flash(f"Job posting '{title}' published successfully!", "success")
        return redirect(url_for('job_detail', job_id=job_id))

    return render_template('job_form.html', job=None, active_page='jobs')


@app.route('/jobs/<int:job_id>')
@login_required
def job_detail(job_id):
    """View job details and ranked candidate applicants."""
    job = database.get_job_by_id(job_id)
    if not job:
        flash("Job not found.", "error")
        return redirect(url_for('jobs_manage'))

    # Security check: Recruiter can only inspect their own jobs
    if job['recruiter_id'] != session['recruiter_id']:
        abort(403)

    applications = database.get_applications_for_job(job_id, sort_by='score_desc')
    return render_template('job_detail.html', job=job, applications=applications, active_page='jobs')


@app.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
def job_edit(job_id):
    """Edit an existing job posting."""
    job = database.get_job_by_id(job_id)
    if not job or job['recruiter_id'] != session['recruiter_id']:
        abort(403)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        department = request.form.get('department', '').strip()
        location = request.form.get('location', '').strip()
        job_type = request.form.get('job_type', 'Full-time')
        try:
            experience_years = int(request.form.get('experience_years', 0))
        except (ValueError, TypeError):
            experience_years = 0
        required_skills = request.form.get('required_skills', '').strip()
        description = request.form.get('description', '').strip()
        status = request.form.get('status', 'Active')

        database.update_job(
            job_id=job_id,
            title=title,
            department=department,
            location=location,
            job_type=job_type,
            experience_years=experience_years,
            required_skills=required_skills,
            description=description,
            status=status
        )

        flash("Job posting updated successfully.", "success")
        return redirect(url_for('job_detail', job_id=job_id))

    return render_template('job_form.html', job=job, active_page='jobs')


@app.route('/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
def job_delete(job_id):
    """Delete a job posting."""
    job = database.get_job_by_id(job_id)
    if not job or job['recruiter_id'] != session['recruiter_id']:
        abort(403)

    database.delete_job(job_id)
    flash(f"Job posting '{job['title']}' deleted.", "info")
    return redirect(url_for('jobs_manage'))


# ==================== CANDIDATE & APPLICATION MANAGEMENT ====================

@app.route('/candidates')
@login_required
def candidates_list():
    """List all candidate applications with search and filters."""
    recruiter_id = session['recruiter_id']
    job_id = request.args.get('job_id', type=int)
    status = request.args.get('status', 'All')
    search = request.args.get('search', '').strip()

    applications = database.get_all_applications(
        recruiter_id=recruiter_id,
        job_id=job_id,
        status=status,
        search=search
    )
    jobs = database.get_all_jobs(recruiter_id=recruiter_id)

    return render_template(
        'candidates.html',
        applications=applications,
        jobs=jobs,
        selected_job_id=job_id,
        selected_status=status,
        search_term=search,
        active_page='candidates'
    )


@app.route('/candidates/<int:app_id>')
@login_required
def candidate_detail(app_id):
    """View candidate profile, match evaluation, notes, and resume."""
    application = database.get_application_by_id(app_id)
    if not application:
        flash("Application not found.", "error")
        return redirect(url_for('candidates_list'))

    # Security check
    if application['recruiter_id'] != session['recruiter_id']:
        abort(403)

    return render_template('candidate_detail.html', app=application, active_page='candidates')


@app.route('/applications/<int:app_id>/status', methods=['POST'])
@login_required
def update_status(app_id):
    """Update candidate application status and optional recruiter notes."""
    application = database.get_application_by_id(app_id)
    if not application or application['recruiter_id'] != session['recruiter_id']:
        abort(403)

    status = request.form.get('status')
    notes = request.form.get('notes')
    return_url = request.form.get('return_url')

    valid_statuses = {'Applied', 'Under Review', 'Shortlisted', 'Selected', 'Rejected'}
    if status in valid_statuses:
        database.update_application_status(app_id, status, notes)
        flash(f"Application for {application['full_name']} updated to '{status}'.", "success")
    else:
        flash("Invalid status selected.", "error")

    if return_url:
        return redirect(return_url)
    return redirect(url_for('candidate_detail', app_id=app_id))


# ==================== STATIC / UPLOADED RESUME SERVING ====================

@app.route('/uploads/<path:filename>')
@login_required
def uploaded_file(filename):
    """Safely serve uploaded PDF resumes to authenticated recruiters."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ==================== ERROR HANDLERS ====================

@app.errorhandler(403)
def forbidden(e):
    return render_template('base.html', content="<div class='content-body'><h2>403 Forbidden</h2><p>You do not have permission to access this resource.</p></div>"), 403


@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', content="<div class='content-body'><h2>404 Not Found</h2><p>The page you requested does not exist.</p><a href='/' class='btn btn-primary btn-sm'>Go to Home</a></div>"), 404


@app.errorhandler(413)
def request_entity_too_large(e):
    flash("The uploaded file exceeds the 16 MB maximum size limit.", "error")
    return redirect(request.url)


# ==================== APPLICATION RUNNER ====================

if __name__ == '__main__':
    # Initialize database tables and seed sample data if not yet created
    database.init_db()
    print("=" * 60)
    print("Smart Applicant Tracking System (ATS) running on http://127.0.0.1:5000")
    print("Demo Recruiter: recruiter@talentflow.com | password123")
    print("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)
