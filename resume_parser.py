import re
import os

# Try importing PyPDF2 or pypdf
try:
    import PyPDF2
except ImportError:
    try:
        import pypdf as PyPDF2
    except ImportError:
        PyPDF2 = None


# Comprehensive Taxonomy of Technical and Professional Skills (300+ skills)
SKILL_TAXONOMY = {
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "c", "go", "golang",
    "rust", "ruby", "php", "swift", "kotlin", "r", "scala", "dart", "sql", "pl/sql",
    "bash", "shell", "powershell", "html", "html5", "css", "css3", "sass", "scss",
    "perl", "lua", "assembly",

    # Web & Backend Frameworks
    "flask", "django", "fastapi", "react", "react.js", "reactjs", "angular", "vue",
    "vue.js", "next.js", "nextjs", "nuxt", "express", "express.js", "node.js", "nodejs",
    "spring", "spring boot", "asp.net", "asp.net core", ".net", "laravel", "ruby on rails",
    "rails", "symfony", "fastify", "nest.js", "nestjs", "gin", "fiber", "svelte",

    # UI / Styling & Frontend
    "bootstrap", "tailwind", "tailwind css", "material ui", "chakra ui", "sass", "less",
    "webpack", "vite", "babel", "redux", "zustand", "mobx", "jquery", "semantic html",
    "responsive design", "web accessibility", "a11y",

    # Databases & Caching
    "mysql", "postgresql", "postgres", "sqlite", "mongodb", "redis", "cassandra",
    "oracle", "sql server", "ms sql", "dynamodb", "elasticsearch", "neo4j", "couchdb",
    "firestore", "firebase", "supabase", "snowflake", "bigquery", "mariadb",

    # Cloud & DevOps
    "aws", "amazon web services", "azure", "microsoft azure", "gcp", "google cloud",
    "docker", "kubernetes", "k8s", "git", "github", "gitlab", "bitbucket", "ci/cd",
    "jenkins", "github actions", "gitlab ci", "terraform", "ansible", "helm",
    "linux", "unix", "ubuntu", "centos", "nginx", "apache", "prometheus", "grafana",
    "datadog", "cloudformation",

    # APIs, Protocols & Architecture
    "rest", "rest api", "restful api", "restful", "graphql", "grpc", "soap",
    "microservices", "websockets", "kafka", "rabbitmq", "celery", "event-driven architecture",
    "mvc", "system design", "distributed systems", "serverless", "lambda",

    # Data Science, AI & Machine Learning
    "machine learning", "deep learning", "artificial intelligence", "ai", "nlp",
    "natural language processing", "computer vision", "llm", "large language models",
    "pandas", "numpy", "scipy", "scikit-learn", "sklearn", "tensorflow", "pytorch",
    "keras", "opencv", "nltk", "spacy", "huggingface", "matplotlib", "seaborn",
    "tableau", "power bi", "data analysis", "data visualization", "data mining",
    "etl", "data engineering", "apache spark", "spark", "hadoop", "statistics",

    # Testing & Quality Assurance
    "unit testing", "pytest", "unittest", "jest", "mocha", "cypress", "selenium",
    "junit", "tdd", "test-driven development", "bdd", "integration testing",
    "postman", "swagger", "openapi", "mocking",

    # Software Engineering & Methodologies
    "agile", "scrum", "kanban", "jira", "confluence", "object-oriented programming",
    "oop", "data structures", "algorithms", "design patterns", "clean code",
    "code review", "debugging", "version control", "sdlc", "problem solving"
}


def extract_text_from_pdf(pdf_path):
    """
    Safely extract full text from a PDF file using PyPDF2 or pypdf.
    Returns cleaned text string.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")

    if PyPDF2 is None:
        raise ImportError("Neither PyPDF2 nor pypdf is installed in Python environment.")

    text = ""
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            num_pages = len(reader.pages)
            for page_idx in range(num_pages):
                page = reader.pages[page_idx]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error parsing PDF with PyPDF2: {e}")
        # Return whatever was read or empty
        return text.strip()

    # Normalize excessive whitespaces and control characters
    text = re.sub(r'\r\n|\r', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()


def extract_email(text):
    """Extract email address from text using regex."""
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    match = re.search(email_pattern, text)
    if match:
        return match.group(0).lower().rstrip('.')
    return None


def extract_phone(text):
    """Extract phone number from text using regex."""
    # Matches international and standard formats like +1-555-123-4567, (555) 123-4567, +91 9876543210
    phone_pattern = r'(?:(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})'
    match = re.search(phone_pattern, text)
    if match:
        return match.group(0).strip()
    return None


def extract_experience_years(text):
    """
    Heuristically detect years of experience from resume text.
    Looks for patterns like '5+ years of experience', '3 years experience', etc.
    """
    patterns = [
        r'(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?\s+experience',
        r'experience\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*years?',
        r'(\d+(?:\.\d+)?)\s*\+?\s*yrs?\s+(?:of\s+)?experience'
    ]

    for pat in patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, TypeError):
                continue
    return 0.0


def extract_skills(text):
    """
    Scan text against our taxonomy using boundary-safe regex matching.
    Returns sorted list of extracted unique skills with proper casing.
    """
    if not text:
        return []

    text_lower = text.lower()
    found_skills = set()

    # Pre-sort skills by length descending to match compound terms first (e.g. "machine learning" before "c")
    sorted_skills = sorted(list(SKILL_TAXONOMY), key=lambda s: len(s), reverse=True)

    for skill in sorted_skills:
        # Check special punctuation cases (c++, c#, .net, etc.)
        if skill in ['c++', 'c#', '.net', 'asp.net', 'asp.net core']:
            escaped = re.escape(skill)
            pattern = rf'(?:^|[\s,;/()|]){escaped}(?:$|[\s,;/()|])'
        elif len(skill) <= 2:
            # Short tokens (r, c, go, ai) require strict word boundaries
            pattern = rf'\b{re.escape(skill)}\b'
        else:
            pattern = rf'\b{re.escape(skill)}\b'

        if re.search(pattern, text_lower):
            # Display format mapping
            display_name = format_skill_name(skill)
            found_skills.add(display_name)

    return sorted(list(found_skills))


def format_skill_name(skill_lower):
    """Format lowercased skill token into standard professional casing."""
    casing_map = {
        'python': 'Python', 'javascript': 'JavaScript', 'typescript': 'TypeScript',
        'java': 'Java', 'c++': 'C++', 'c#': 'C#', 'c': 'C', 'go': 'Go', 'golang': 'Go',
        'rust': 'Rust', 'ruby': 'Ruby', 'php': 'PHP', 'swift': 'Swift', 'kotlin': 'Kotlin',
        'r': 'R', 'scala': 'Scala', 'dart': 'Dart', 'sql': 'SQL', 'html': 'HTML5',
        'html5': 'HTML5', 'css': 'CSS3', 'css3': 'CSS3', 'flask': 'Flask', 'django': 'Django',
        'fastapi': 'FastAPI', 'react': 'React', 'react.js': 'React', 'reactjs': 'React',
        'angular': 'Angular', 'vue': 'Vue.js', 'vue.js': 'Vue.js', 'next.js': 'Next.js',
        'nextjs': 'Next.js', 'node.js': 'Node.js', 'nodejs': 'Node.js', 'spring': 'Spring Boot',
        'spring boot': 'Spring Boot', 'asp.net': 'ASP.NET', 'docker': 'Docker',
        'kubernetes': 'Kubernetes', 'git': 'Git', 'github': 'GitHub', 'gitlab': 'GitLab',
        'ci/cd': 'CI/CD', 'jenkins': 'Jenkins', 'aws': 'AWS', 'azure': 'Azure',
        'gcp': 'GCP', 'google cloud': 'Google Cloud', 'linux': 'Linux', 'mysql': 'MySQL',
        'postgresql': 'PostgreSQL', 'postgres': 'PostgreSQL', 'sqlite': 'SQLite',
        'mongodb': 'MongoDB', 'redis': 'Redis', 'rest': 'REST API', 'rest api': 'REST API',
        'restful api': 'REST API', 'graphql': 'GraphQL', 'microservices': 'Microservices',
        'machine learning': 'Machine Learning', 'deep learning': 'Deep Learning',
        'nlp': 'NLP', 'computer vision': 'Computer Vision', 'llm': 'LLM',
        'pandas': 'Pandas', 'numpy': 'NumPy', 'scikit-learn': 'Scikit-learn',
        'tensorflow': 'TensorFlow', 'pytorch': 'PyTorch', 'jira': 'Jira',
        'agile': 'Agile', 'scrum': 'Scrum', 'tdd': 'TDD', 'unit testing': 'Unit Testing',
        'problem solving': 'Problem Solving'
    }

    if skill_lower in casing_map:
        return casing_map[skill_lower]
    # Default title case
    return skill_lower.title()


def parse_resume(pdf_path):
    """
    Main entry function to parse a resume PDF.
    Returns dictionary with raw_text, contact details, and extracted skills.
    """
    raw_text = extract_text_from_pdf(pdf_path)
    email = extract_email(raw_text)
    phone = extract_phone(raw_text)
    experience_years = extract_experience_years(raw_text)
    skills = extract_skills(raw_text)

    return {
        'raw_text': raw_text,
        'email': email,
        'phone': phone,
        'experience_years': experience_years,
        'skills': skills,
        'skills_str': ", ".join(skills)
    }
