"""
Deterministic (non-AI) resume signals: skill keyword detection and a rough
experience-level estimate. No API call needed.
"""
import re

SKILLS_LIBRARY = [
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "go", "rust", "php", "swift", "kotlin", "scala",
    "react", "angular", "vue", "next.js", "nextjs", "svelte", "html", "css", "tailwind", "bootstrap", "jquery",
    "node.js", "nodejs", "express", "django", "flask", "fastapi", "spring", "rails", "sql", "postgresql", "mysql",
    "mongodb", "redis", "elasticsearch", "sqlite", "graphql",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "git", "github", "gitlab", "cicd", "ci/cd",
    "machine learning", "tensorflow", "pytorch", "keras", "scikit-learn", "numpy", "pandas", "data science",
    "nlp", "computer vision", "opencv", "spark", "hadoop", "tableau", "power bi",
    "project management", "agile", "scrum", "product management", "jira", "figma", "ui/ux", "product design"
]


def detect_skills(text_lower: str) -> list:
    detected_skills = []
    for skill in SKILLS_LIBRARY:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if skill in ["c++", "c#"]:
            pattern = re.escape(skill)
        if re.search(pattern, text_lower):
            if skill in ["aws", "gcp", "sql", "cicd", "ci/cd", "nlp", "ui/ux", "html", "css", "api"]:
                display_name = skill.upper()
            elif skill in ["next.js", "nextjs"]:
                display_name = "Next.js"
            elif skill in ["node.js", "nodejs"]:
                display_name = "Node.js"
            else:
                display_name = skill.title()
            detected_skills.append(display_name)

    detected_skills = list(set(detected_skills))
    if not detected_skills:
        detected_skills = ["Communication", "Problem Solving", "Teamwork", "Adaptability"]
    return detected_skills


def estimate_experience_level(text_lower: str) -> str:
    experience_level = "Entry Level"
    senior_kws = ["senior", "sr.", "lead", "architect", "manager", "director", "principal"]
    senior_hits = sum(1 for kw in senior_kws if kw in text_lower)

    years_matches = re.findall(r'(\d+)\+?\s*years?', text_lower)
    max_years = 0
    for m in years_matches:
        try:
            val = int(m)
            if val < 30:
                max_years = max(max_years, val)
        except ValueError:
            pass

    if max_years >= 8 or senior_hits >= 3:
        experience_level = "Senior / Lead"
    elif max_years >= 3 or senior_hits >= 1:
        experience_level = "Intermediate"
    elif "intern" in text_lower or "student" in text_lower:
        experience_level = "Junior / Intern"

    return experience_level