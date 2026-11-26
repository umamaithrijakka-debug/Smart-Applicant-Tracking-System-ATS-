import re

# Canonical Aliases to normalize skill variations
SKILL_ALIASES = {
    'reactjs': 'react',
    'react.js': 'react',
    'nodejs': 'node.js',
    'node': 'node.js',
    'vuejs': 'vue.js',
    'vue': 'vue.js',
    'nextjs': 'next.js',
    'golang': 'go',
    'py': 'python',
    'js': 'javascript',
    'ts': 'typescript',
    'postgres': 'postgresql',
    'mongo': 'mongodb',
    'k8s': 'kubernetes',
    'amazon web services': 'aws',
    'google cloud': 'gcp',
    'microsoft azure': 'azure',
    'rest': 'rest api',
    'restful': 'rest api',
    'restful api': 'rest api',
    'ml': 'machine learning',
    'ai': 'artificial intelligence',
    'dl': 'deep learning',
    'natural language processing': 'nlp',
    'scikit learn': 'scikit-learn',
    'sklearn': 'scikit-learn',
    'tdd': 'test-driven development',
    'ci / cd': 'ci/cd',
    'cicd': 'ci/cd'
}

ASSISTIVE_DISCLAIMER = (
    "Smart ATS matching scores are algorithmic relevance aids designed to assist recruiters in reviewing "
    "applications. They do not replace human judgment and do not make automated hiring decisions."
)


def normalize_skill(skill):
    """Normalize a skill string: strip, lowercase, replace separators, apply alias map."""
    if not skill:
        return ""
    clean = skill.strip().lower()
    # Normalize hyphens/underscores/slashes if needed, but preserve special ones like c++, c#, .net
    clean = re.sub(r'\s+', ' ', clean)
    return SKILL_ALIASES.get(clean, clean)


def parse_skills_string(skills_str):
    """Parse comma/newline/semicolon delimited skills string into a clean list."""
    if not skills_str:
        return []
    # Split by comma, semicolon, newline, pipe or bullet points
    raw_tokens = re.split(r'[,;\n|•·]+', skills_str)
    cleaned = []
    seen = set()
    for token in raw_tokens:
        tok = token.strip()
        if tok and tok.lower() not in seen:
            seen.add(tok.lower())
            cleaned.append(tok)
    return cleaned


def calculate_match(job_required_skills_str, candidate_skills_list, candidate_text="", candidate_exp=0, required_exp=0):
    """
    Calculate matching percentage and identify matched vs missing skills.
    
    Returns:
    {
        'match_score': float (0.0 to 100.0),
        'matched_skills': list of str (properly formatted),
        'missing_skills': list of str (properly formatted),
        'candidate_skills': list of str,
        'disclaimer': str
    }
    """
    required_raw_list = parse_skills_string(job_required_skills_str)
    
    if not required_raw_list:
        # If no skills required specified, default to 100% match
        return {
            'match_score': 100.0,
            'matched_skills': candidate_skills_list,
            'missing_skills': [],
            'candidate_skills': candidate_skills_list,
            'disclaimer': ASSISTIVE_DISCLAIMER
        }

    # Build normalized lookup for candidate skills
    candidate_norm_map = {}
    for cs in candidate_skills_list:
        norm = normalize_skill(cs)
        if norm:
            candidate_norm_map[norm] = cs

    matched_skills = []
    missing_skills = []

    for req_skill in required_raw_list:
        req_norm = normalize_skill(req_skill)
        if req_norm in candidate_norm_map:
            # Candidate has this skill
            matched_skills.append(req_skill)
        else:
            # Check if skill name appears anywhere directly in resume raw text
            if candidate_text and re.search(rf'\b{re.escape(req_norm)}\b', candidate_text.lower()):
                matched_skills.append(req_skill)
            else:
                missing_skills.append(req_skill)

    # 1. Base Coverage Score
    total_required = len(required_raw_list)
    base_score = (len(matched_skills) / total_required) * 100.0

    # 2. Experience Bonus (if candidate meets or exceeds job experience threshold)
    exp_bonus = 0.0
    try:
        cand_e = float(candidate_exp or 0)
        req_e = float(required_exp or 0)
        if req_e > 0 and cand_e >= req_e:
            exp_bonus = 5.0
        elif cand_e > 0 and req_e == 0:
            exp_bonus = 2.0
    except (ValueError, TypeError):
        pass

    # 3. Density / Bonus for additional skills
    additional_bonus = 0.0
    if len(candidate_skills_list) > len(matched_skills):
        # Rewarding a well-rounded skillset slightly (+1% per extra skill, max +5%)
        additional_bonus = min(5.0, (len(candidate_skills_list) - len(matched_skills)) * 1.0)

    # Calculate final composite score, capped between 0 and 100
    if len(matched_skills) == 0:
        final_score = 0.0
    else:
        final_score = base_score + (exp_bonus * (base_score / 100.0)) + (additional_bonus * (base_score / 100.0))
        final_score = min(100.0, max(0.0, final_score))

    final_score = round(final_score, 1)

    return {
        'match_score': final_score,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'candidate_skills': candidate_skills_list,
        'disclaimer': ASSISTIVE_DISCLAIMER
    }


def rank_candidates(applications):
    """
    Ranks list of application objects/dicts by match_score descending,
    with tie breaking on applied_at.
    """
    return sorted(
        applications,
        key=lambda app: (
            float(app.get('match_score', 0) if isinstance(app, dict) else app['match_score']),
            app.get('applied_at', '') if isinstance(app, dict) else app['applied_at']
        ),
        reverse=True
    )
