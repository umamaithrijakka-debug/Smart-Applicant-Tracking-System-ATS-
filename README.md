# Smart Applicant Tracking System (ATS) 🚀

A modern, responsive, full-stack recruitment management and intelligent candidate matching platform built with **Python (Flask)**, **SQLite**, **PyPDF2**, and modern **HTML5/CSS3/JavaScript (Chart.js)**.

Smart ATS bridges the gap between hiring managers and applicants. It automates candidate resume intake, extracts skills and contact information from PDF documents, computes algorithmic relevance scores against job specifications, ranks applicants transparently, and provides recruitment pipeline analytics.

---

## 📋 Table of Contents
1. [Core Features](#-core-features)
2. [Technology Stack](#-technology-stack)
3. [System Architecture](#-system-architecture)
4. [Project Directory Structure](#-project-directory-structure)
5. [Installation & Setup](#-installation--setup)
6. [Quick Demo & Test Walkthrough](#-quick-demo--test-walkthrough)
7. [Smart ATS Matching Engine Explained](#-smart-ats-matching-engine-explained)
8. [Screenshots Checklist](#-screenshots-checklist-for-portfolio)
9. [Project Description for Your Resume](#-project-description-for-your-resume)
10. [Technical Explanation for Internship Interviews](#-technical-explanation-for-internship-interviews)
11. [Frequently Asked Viva / Interview Questions & Answers](#-frequently-asked-viva--interview-questions--answers)

---

## ✨ Core Features

### 🏢 Recruiter Management
- **Secure Authentication**: Recruiter registration, password hashing with Werkzeug (`scrypt`/`pbkdf2`), session lifecycle, and route-level authorization guards (`@login_required`).
- **Dashboard & KPIs**: Real-time overview of active jobs, total applications, shortlisted pool, pending reviews, and average ATS match benchmarks.
- **Job Posting CRUD**: Create, view, edit, and close job openings with title, department, location, job type, minimum experience, and required skill criteria.
- **Ranked Candidate Screening**: Applicants are automatically ranked in descending order based on their computed ATS matching score.
- **Detailed Evaluation View**: Color-coded score meters (Green $\ge 80\%$, Amber $50-79\%$, Red $<50\%$), matched skills badges, missing qualifications list, and embedded PDF resume previewer.
- **Recruiter Notes & Pipeline Tracking**: Update statuses through 5 stages (`Applied` &rarr; `Under Review` &rarr; `Shortlisted` &rarr; `Selected` &rarr; `Rejected`) with notes.
- **Interactive Analytics**: Visual hiring metrics via Chart.js, including pipeline distribution doughnuts, candidate volume by job, and match score tier histograms.

### 💼 Candidate Job Portal
- **Public Career Directory**: Clean, mobile-responsive job board displaying active openings and skill requirements.
- **Job Detail View**: Complete description, responsibilities, and qualifications.
- **Online Application Form**: Seamless submission of name, email, phone number, years of experience, and resume PDF upload.
- **Duplicate Prevention**: Anti-duplicate logic blocks candidates from submitting multiple applications for the exact same job role.
- **Instant Scan Feedback**: Application confirmation screen with immediate ATS analysis summary.

---

## 🛠 Technology Stack

| Layer | Technologies Used | Description |
|---|---|---|
| **Frontend** | HTML5, CSS3 (Modern Flexbox & CSS Grid), Vanilla ES6+ JS | Clean SaaS UI with responsive sidebar, custom badges, and interactive modals |
| **Data Visualization** | Chart.js 4.x (CDN) | Interactive donut, bar, and histogram charts for recruitment analytics |
| **Backend** | Python 3 + Flask 3.x | Lightweight MVC web framework with Jinja2 templating |
| **Database** | SQLite3 | Relational database with foreign key cascades and parameterized SQL queries |
| **Resume Parsing** | `PyPDF2` / `pypdf` + Regular Expressions | Extracts clean text, contact info, and scans 300+ technical skill taxonomy |
| **Security** | Werkzeug Security, Secure Filenames | Password hashing, safe file storage, and extension validation |

---

## 📐 System Architecture

```mermaid
graph TD
    User([Candidate / Recruiter]) --> WebBrowser[Modern Web Browser]
    WebBrowser --> FlaskServer[Flask Web Server (app.py)]
    
    subgraph Backend Services
        FlaskServer --> AuthModule[Auth & Session Manager]
        FlaskServer --> JobManager[Job Management CRUD]
        FlaskServer --> ResumeParser[Resume Parser (PyPDF2)]
        FlaskServer --> Matcher[ATS Matching Engine (ats_matcher.py)]
        FlaskServer --> Analytics[Analytics Service (Chart.js API)]
    end
    
    subgraph Data Storage
        FlaskServer --> SQLiteDB[(SQLite DB: ats.db)]
        ResumeParser --> UploadsDir[/uploads/*.pdf/]
    end
```

---

## 📂 Project Directory Structure

```
smart_ats/
│
├── app.py                     # Main Flask routing, auth decorators & controllers
├── database.py                # SQLite connection pool, queries & demo seeder
├── resume_parser.py           # PyPDF2 extraction, contact regex & 300+ skill taxonomy
├── ats_matcher.py             # Normalization, alias resolution & matching score engine
├── generate_sample_resumes.py # Helper script generating test PDF resumes via ReportLab
├── test_ats.py                # Automated end-to-end integration test suite
├── requirements.txt           # Python package dependencies
├── .gitignore                 # Git ignore rules for virtualenvs, caches & uploads
├── README.md                  # Complete documentation & interview preparation
│
├── database/
│   ├── schema.sql             # SQL DDL for Recruiters, Jobs, Candidates & Applications
│   └── ats.db                 # SQLite database file
│
├── uploads/                   # Secure storage for uploaded candidate resumes
│   └── .gitkeep
│
├── sample_resumes/            # Pre-generated candidate resumes for instant testing
│   ├── alex_morgan_python_backend.pdf
│   ├── elena_rodriguez_fullstack_dev.pdf
│   └── david_kim_data_scientist.pdf
│
├── static/
│   ├── css/
│   │   └── style.css          # Modern SaaS CSS design system (responsive, accessible)
│   ├── js/
│   │   ├── main.js            # Client-side table search, filters & drag-drop upload
│   │   └── charts.js          # Chart.js initialization for analytics
│   └── images/
│
└── templates/
    ├── base.html              # Responsive base layout (Recruiter Sidebar + Public Navbar)
    ├── index.html             # Landing page with hero & platform highlights
    ├── login.html             # Recruiter login with demo credential auto-filler
    ├── register.html          # Recruiter account registration
    ├── dashboard.html         # Main recruiter KPI dashboard & recent applications
    ├── jobs.html              # Recruiter job management table
    ├── job_form.html          # Job create / edit form
    ├── job_detail.html        # Job overview & ranked candidate applicant list
    ├── candidates.html        # Global applicants pool with dynamic search & filters
    ├── candidate_detail.html  # In-depth candidate evaluation, resume & score meter
    ├── analytics.html         # Recruitment analytics dashboard with charts
    ├── public_jobs.html       # Candidate job directory
    ├── public_job_view.html   # Candidate job description view
    ├── apply.html             # Candidate application form with PDF upload
    └── apply_success.html     # Application confirmation & instant ATS preview
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9+ installed on your machine.
- Pip package manager.

### 1. Clone or Open the Repository
```bash
cd smart_ats
```

### 2. Create and Activate a Virtual Environment
- **Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 4. Generate Sample Test Resumes (Optional but Recommended)
```bash
python generate_sample_resumes.py
```
*This generates 3 realistic candidate PDF resumes inside `sample_resumes/` for testing.*

### 5. Run the Automated Test Suite
```bash
python test_ats.py
```
*Executes 9 automated integration tests verifying database integrity, auth, PDF parsing, matching scores, and ranking.*

### 6. Start the Application
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🎯 Quick Demo & Test Walkthrough

### Default Recruiter Credentials (Pre-seeded):
- **Email:** `recruiter@talentflow.com`
- **Password:** `password123`
*(Or click the "⚡ Auto-fill Demo Credentials" button on the login screen)*

### Test Flow:
1. **Candidate Perspective:**
   - Go to `http://127.0.0.1:5000/openings`.
   - Select **Senior Python Backend Developer**.
   - Click **Apply Now**, enter candidate details, and upload `sample_resumes/alex_morgan_python_backend.pdf`.
   - Submit and observe the instant ATS scan result (High Match Score ~100%).
   - Try applying again with the same email to see the duplicate prevention alert in action!
2. **Recruiter Perspective:**
   - Log in at `http://127.0.0.1:5000/login`.
   - Open **Job Openings** &rarr; select the job to view candidates ranked by matching score.
   - Click **Inspect Profile** to view the green matched skills badges, missing skills, embedded PDF resume, and change status to `Shortlisted`.
   - Visit **Analytics** to view the updated pipeline charts.

---

## 🧠 Smart ATS Matching Engine Explained

The Smart ATS matching algorithm (`ats_matcher.py`) executes a 4-stage pipeline:

1. **Token Normalization & Canonical Aliasing:**
   Skills frequently have semantic variations (e.g., `reactjs` vs `react`, `k8s` vs `kubernetes`, `golang` vs `go`). A canonical dictionary standardizes tokens before comparison.
2. **Boundary-Safe Keyword Extraction:**
   `resume_parser.py` scans candidate resume text using word-boundary regular expressions (`\btoken\b`) across a curated ontology of 300+ technical and professional skills.
3. **Relevance Scoring Formula:**
   $$\text{Base Score} = \left(\frac{|\text{Matched Required Skills}|}{|\text{Total Required Skills}|}\right) \times 100$$
   - **Experience Adjustment:** $+5\%$ bonus if candidate stated experience meets or exceeds the job's minimum requirement.
   - **Competency Breadth Bonus:** $+1\%$ per additional well-rounded skill, capped at $+5\%$.
   - **Cap:** Final score is clamped strictly between $0.0\%$ and $100.0\%$.
4. **Assistive AI Principle:**
   The UI prominently displays an assistive disclaimer: *"Matching scores are algorithmic decision aids highlighting skill alignment and do not replace human hiring judgment."*

---

## 📸 Screenshots Checklist (For Portfolio)

Capture the following 8 clean screenshots when showcasing your project on GitHub:
- [ ] **1. Landing Page (`/`):** Hero section, platform statistics, and featured jobs.
- [ ] **2. Public Job Portal (`/openings`):** Card-based grid of active job postings.
- [ ] **3. Candidate Application Form (`/openings/1/apply`):** Drag-and-drop file upload zone.
- [ ] **4. Application Success Screen (`/apply_success`):** Instant ATS parse summary and score badge.
- [ ] **5. Recruiter Dashboard (`/dashboard`):** 5 metric cards and recent applicant table.
- [ ] **6. Ranked Applicants View (`/jobs/1`):** Candidates ranked #1, #2, #3 with score tags.
- [ ] **7. Candidate Evaluation Detail (`/candidates/1`):** Score gauge, green matched skills, red missing skills, and embedded PDF viewer.
- [ ] **8. Recruitment Analytics (`/analytics`):** Chart.js status doughnut and applicant volume bars.

---

## 💼 Project Description for Your Resume

### 🔹 Bullet Points for Software Engineering / Full-Stack Resumes:
- **Smart Applicant Tracking System (ATS) | Python, Flask, SQLite, PyPDF2, JavaScript, Chart.js**
  - Engineered a full-stack recruitment platform featuring automated PDF resume parsing, candidate scoring, and hiring pipeline management across 5 stages.
  - Implemented an ATS matching algorithm with keyword normalization and alias resolution across 300+ skills, ranking applicants with calculated match percentages.
  - Architected a relational SQLite schema with foreign key constraints, parameterized queries, and anti-duplicate submission safeguards.
  - Built an interactive analytics dashboard utilizing Chart.js to visualize candidate pipeline stages, applicant volume per role, and match score distributions.
  - Developed a mobile-responsive SaaS interface using semantic HTML5, CSS Flexbox/Grid, and vanilla JavaScript without external heavyweight frontend frameworks.

---

## 🎙️ Technical Explanation for Internship Interviews

When an interviewer asks: *"Tell me about a full-stack project you built."*

> "I built the **Smart Applicant Tracking System (ATS)**, a web platform designed to solve the manual screening bottleneck recruiters face.
> 
> On the backend, I used **Python with Flask** following a clean modular architecture. When candidates submit applications, the system accepts their resume in PDF format. Using **PyPDF2**, I extract raw text from the document and pass it through a custom parsing engine that utilizes boundary-safe regular expressions to detect contact details and cross-reference competencies against a 300+ skill taxonomy.
> 
> To compare the candidate against the job criteria, I developed an ATS matching algorithm in `ats_matcher.py`. It normalizes skill variations—like handling aliases for React or Kubernetes—and calculates a composite match percentage, while explicitly categorizing matched vs. missing skills so recruiters have complete transparency.
> 
> For data storage, I designed a normalized **SQLite** database enforcing foreign key relationships and unique composite constraints to prevent duplicate applications. On the frontend, I crafted a modern, responsive SaaS dashboard with semantic HTML5, CSS variables, and **Chart.js** for pipeline visualization.
> 
> The project taught me a lot about document parsing edge cases, security best practices such as password hashing with Werkzeug and file extension validation, and designing transparent, assistive algorithms."

---

## ❓ Frequently Asked Viva / Interview Questions & Answers

### 1. What architecture does this application follow?
**Answer:** It follows the **Model-View-Controller (MVC)** architectural pattern:
- **Model:** SQLite database and queries in `database.py` managing entities (Recruiters, Jobs, Candidates, Applications).
- **View:** Jinja2 templates in `templates/` and stylesheets in `static/css/style.css`.
- **Controller:** Flask routes in `app.py` orchestrating business logic, file uploads, and rendering.

### 2. How does the resume parser extract skills accurately from PDF files?
**Answer:** `resume_parser.py` uses `PyPDF2.PdfReader` to extract text page-by-page. It normalizes whitespaces and linebreaks, then matches the text against a structured taxonomy of 300+ skills. For multi-character skills, it uses word-boundary regex (`\btoken\b`) and length-descending checks to ensure compound skills (e.g., "Machine Learning") take precedence over short abbreviations (e.g., "C").

### 3. How does the ATS calculate the candidate matching score?
**Answer:** It parses the job's required skills into normalized tokens and matches them against the candidate's extracted skills using canonical aliasing (e.g., mapping `reactjs` to `react`). The base score is computed as $(\text{matched} / \text{total required}) \times 100$. Minor bonuses are awarded if candidate experience meets the requirement (+5%) or for competency breadth, strictly capped at 100%.

### 4. How are duplicate applications prevented?
**Answer:** At the database level, a composite unique constraint `UNIQUE(job_id, candidate_id)` is defined on the `applications` table. In `app.py`, an application lookup query verifies whether the candidate email has already submitted an application for the targeted `job_id` before saving the PDF or inserting the record, flashing an informative error if duplicate.

### 5. How is user authentication secured?
**Answer:** Recruiter passwords are never stored in plaintext. They are hashed using Werkzeug's `generate_password_hash()`, which uses secure adaptive hashing (such as PBKDF2 with SHA-256 or Scrypt). When signing in, `check_password_hash()` compares hashes. Session state is managed via cryptographically signed Flask session cookies, and recruiter endpoints are protected with a custom `@login_required` decorator.

### 6. Why did you choose SQLite over MySQL or PostgreSQL for this project?
**Answer:** SQLite is a serverless, zero-configuration, ACID-compliant file-based database that requires no external daemon, making the application immediately portable and runnable on any developer machine. The database access layer uses parameterized queries (`?`) and standard SQL DDL, making migration to PostgreSQL or MySQL seamless for production scaling.

### 7. How are uploaded PDF files stored securely?
**Answer:**
1. Filenames are sanitized using `werkzeug.utils.secure_filename()` to prevent directory traversal attacks (`../`).
2. A random UUID prefix (`uuid.uuid4().hex[:8]`) is prepended to avoid filename collisions.
3. Allowed file extensions are strictly restricted to `.pdf`.
4. Max content length is capped at 16 MB (`MAX_CONTENT_LENGTH`) to protect against denial-of-service (DoS) memory exhaustion.
5. Resume download routes require recruiter session authentication.

### 8. What happens if a resume PDF is scanned or image-only?
**Answer:** `PyPDF2` extracts embedded digital text streams. If a PDF is a scanned bitmap image without an OCR layer, `PyPDF2` returns an empty string. In production, this can be extended by integrating an Optical Character Recognition (OCR) engine such as Tesseract (`pytesseract`).

### 9. Why is the ATS score described as "assistive"?
**Answer:** Algorithmic bias and automated rejection without human oversight are major ethical concerns in recruiting. By explicitly labeling scores as assistive indicators and presenting transparent lists of matched and missing skills, the system empowers recruiters to make informed human decisions rather than delegating final hiring actions to black-box automation.

### 10. How does the application prevent SQL Injection?
**Answer:** All database operations in `database.py` use parameterized queries (prepared statements) with placeholders `?`. User input is never concatenated directly into SQL strings, ensuring the database driver treats input strictly as data rather than executable SQL commands.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
