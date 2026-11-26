"""
Helper script to generate sample candidate resumes in PDF format
using ReportLab, ready to test in Smart Applicant Tracking System.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample_resumes')
os.makedirs(SAMPLE_DIR, exist_ok=True)

RESUMES_DATA = [
    {
        'filename': 'alex_morgan_python_backend.pdf',
        'name': 'Alex Morgan',
        'title': 'Senior Python Backend Developer',
        'email': 'alex.morgan@techmail.com',
        'phone': '+1 (415) 555-0192',
        'location': 'San Francisco, CA',
        'summary': 'Dedicated Senior Python Backend Developer with 5+ years of experience designing robust microservices, scalable REST APIs, and database architectures. Proven track record in Flask, Django, Docker containerization, PostgreSQL optimization, and CI/CD pipelines.',
        'skills': [
            'Python', 'Flask', 'Django', 'FastAPI', 'SQL', 'PostgreSQL', 'Redis',
            'Docker', 'Kubernetes', 'REST API', 'Git', 'GitHub', 'Linux', 'Microservices',
            'CI/CD', 'Unit Testing', 'PyTest', 'Agile', 'Scrum', 'Problem Solving'
        ],
        'experience': [
            {
                'role': 'Senior Backend Engineer - CloudScale Systems (2022 - Present)',
                'desc': 'Architected and deployed high-throughput Flask and FastAPI microservices processing 12M+ daily requests. Streamlined database queries in PostgreSQL and implemented Redis caching, reducing API latency by 45%. Containerized services with Docker and managed Kubernetes clusters.'
            },
            {
                'role': 'Python Developer - Apex FinTech (2019 - 2022)',
                'desc': 'Built secure RESTful APIs using Python, Django, and SQL. Spearheaded automated testing suites using PyTest, achieving 92% code coverage. Collaborated in Agile sprints to deliver financial analytics dashboards.'
            }
        ],
        'education': 'B.S. in Computer Science - University of California, Berkeley (2015 - 2019)'
    },
    {
        'filename': 'elena_rodriguez_fullstack_dev.pdf',
        'name': 'Elena Rodriguez',
        'title': 'Full-Stack Web Developer',
        'email': 'elena.rodriguez@devinbox.org',
        'phone': '+1 (212) 555-0144',
        'location': 'New York, NY',
        'summary': 'Passionate Full-Stack Web Developer with 3+ years of experience building modern, responsive, and accessible web applications. Highly proficient in JavaScript, TypeScript, React, Node.js, HTML5, CSS3, Tailwind CSS, REST APIs, and SQL databases.',
        'skills': [
            'JavaScript', 'TypeScript', 'React', 'Node.js', 'Express', 'HTML5', 'CSS3',
            'Tailwind CSS', 'Redux', 'SQL', 'MySQL', 'MongoDB', 'REST API', 'Git',
            'GitHub', 'Next.js', 'Responsive Design', 'A11y', 'Jest', 'Postman'
        ],
        'experience': [
            {
                'role': 'Full-Stack Developer - Nova Studio (2023 - Present)',
                'desc': 'Developed responsive front-end SPAs using React, TypeScript, and Tailwind CSS. Built RESTful microservices with Node.js and Express, integrating with MySQL and MongoDB databases. Improved Core Web Vitals and Lighthouse accessibility scores to 98%.'
            },
            {
                'role': 'Frontend Developer - PixelCraft Media (2021 - 2023)',
                'desc': 'Created dynamic user interfaces using HTML5, CSS3, and JavaScript (React). Implemented client-side state management with Redux. Integrated third-party REST APIs and automated unit tests with Jest.'
            }
        ],
        'education': 'B.S. in Software Engineering - Columbia University (2017 - 2021)'
    },
    {
        'filename': 'david_kim_data_scientist.pdf',
        'name': 'David Kim',
        'title': 'Data Scientist & AI Engineer',
        'email': 'david.kim@datasci.io',
        'phone': '+1 (206) 555-0188',
        'location': 'Seattle, WA',
        'summary': 'Results-driven Data Scientist & Machine Learning Engineer with 4+ years of experience applying Machine Learning, Deep Learning, and NLP algorithms to solve high-impact industry problems. Deep expertise in Python, Pandas, NumPy, Scikit-learn, PyTorch, and SQL.',
        'skills': [
            'Python', 'Machine Learning', 'Deep Learning', 'NLP', 'Natural Language Processing',
            'Pandas', 'NumPy', 'Scikit-learn', 'PyTorch', 'TensorFlow', 'SQL', 'Data Analysis',
            'Data Visualization', 'Matplotlib', 'Seaborn', 'Git', 'Docker', 'ETL', 'Statistics'
        ],
        'experience': [
            {
                'role': 'Data Scientist - Insight AI Labs (2022 - Present)',
                'desc': 'Designed and implemented end-to-end NLP and machine learning pipelines in Python using PyTorch and Scikit-learn. Performed advanced statistical data analysis on multi-gigabyte datasets using Pandas, NumPy, and SQL. Deployed predictive models into Docker containers.'
            },
            {
                'role': 'Junior Data Analyst - QuantMetrics Inc (2020 - 2022)',
                'desc': 'Created predictive statistical models and automated data visualization dashboards with Python, Matplotlib, and SQL. Cleaned, structured, and normalized complex unstructured datasets.'
            }
        ],
        'education': 'M.S. in Data Science - University of Washington (2018 - 2020)'
    }
]


def generate_resumes():
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1E293B')
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#2563EB')
    )

    contact_style = ParagraphStyle(
        'ContactInfo',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#64748B')
    )

    section_header = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    bold_body = ParagraphStyle(
        'BoldBody',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#1E293B')
    )

    for data in RESUMES_DATA:
        filepath = os.path.join(SAMPLE_DIR, data['filename'])
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        story = []

        # Name and Title
        story.append(Paragraph(data['name'], title_style))
        story.append(Paragraph(data['title'], subtitle_style))
        story.append(Spacer(1, 4))

        # Contact line
        contact_line = f"{data['email']} &nbsp;|&nbsp; {data['phone']} &nbsp;|&nbsp; {data['location']}"
        story.append(Paragraph(contact_line, contact_style))
        story.append(Spacer(1, 8))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceBefore=2, spaceAfter=8))

        # Summary
        story.append(Paragraph("PROFESSIONAL SUMMARY", section_header))
        story.append(Paragraph(data['summary'], body_style))
        story.append(Spacer(1, 8))

        # Technical Skills
        story.append(Paragraph("TECHNICAL & CORE SKILLS", section_header))
        skills_str = ", ".join(data['skills'])
        story.append(Paragraph(f"<b>Key Competencies:</b> {skills_str}", body_style))
        story.append(Spacer(1, 8))

        # Professional Experience
        story.append(Paragraph("PROFESSIONAL EXPERIENCE", section_header))
        for exp in data['experience']:
            story.append(Paragraph(exp['role'], bold_body))
            story.append(Paragraph(exp['desc'], body_style))
            story.append(Spacer(1, 4))
        story.append(Spacer(1, 4))

        # Education
        story.append(Paragraph("EDUCATION", section_header))
        story.append(Paragraph(data['education'], body_style))

        doc.build(story)
        print(f"Generated sample resume: {filepath}")


if __name__ == '__main__':
    generate_resumes()
