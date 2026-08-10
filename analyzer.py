import re

# Library of skills to detect
SKILLS_LIBRARY = [
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "go", "rust", "php", "swift", "kotlin", "scala",
    # Frontend
    "react", "angular", "vue", "next.js", "nextjs", "svelte", "html", "css", "tailwind", "bootstrap", "jquery",
    # Backend & Databases
    "node.js", "nodejs", "express", "django", "flask", "fastapi", "spring", "rails", "sql", "postgresql", "mysql", 
    "mongodb", "redis", "elasticsearch", "sqlite", "graphql",
    # DevOps & Cloud
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "git", "github", "gitlab", "cicd", "ci/cd",
    # AI/ML & Data Science
    "machine learning", "tensorflow", "pytorch", "keras", "scikit-learn", "numpy", "pandas", "data science", 
    "nlp", "computer vision", "opencv", "spark", "hadoop", "tableau", "power bi",
    # Product & Management
    "project management", "agile", "scrum", "product management", "jira", "figma", "ui/ux", "product design"
]

def analyze_resume(text: str, file_name: str) -> dict:
    """
    Analyzes the extracted resume text and computes metrics and insights.
    Returns a dictionary structure matching the UI requirements.
    """
    if not text or len(text.strip()) < 50:
        # Fallback default if file is empty or too short
        text = "This is a default blank resume file."
    
    text_lower = text.lower()
    
    # 1. Detect Skills
    detected_skills = []
    for skill in SKILLS_LIBRARY:
        # Match using word boundaries to avoid false positives (e.g. "go" in "good")
        pattern = r'\b' + re.escape(skill) + r'\b'
        # Special cases for characters like c++, c#
        if skill in ["c++", "c#"]:
            pattern = re.escape(skill)
            
        if re.search(pattern, text_lower):
            # Title case the display skill
            display_name = skill
            if skill in ["aws", "gcp", "sql", "cicd", "ci/cd", "nlp", "ui/ux", "html", "css", "api"]:
                display_name = skill.upper()
            elif skill in ["next.js", "nextjs"]:
                display_name = "Next.js"
            elif skill in ["node.js", "nodejs"]:
                display_name = "Node.js"
            else:
                display_name = skill.title()
            
            detected_skills.append(display_name)
            
    # De-duplicate and fallback if no skills detected
    detected_skills = list(set(detected_skills))
    if not detected_skills:
        detected_skills = ["Communication", "Problem Solving", "Teamwork", "Adaptability"]

    # 2. Check for Sections
    has_experience = any(kw in text_lower for kw in ["experience", "work history", "employment", "professional background"])
    has_education = any(kw in text_lower for kw in ["education", "academic", "university", "college", "degree"])
    has_skills = any(kw in text_lower for kw in ["skills", "technologies", "technical expertise"])
    has_projects = any(kw in text_lower for kw in ["projects", "personal work", "key accomplishments"])
    has_summary = any(kw in text_lower for kw in ["summary", "profile", "objective", "about me"])

    # 3. Check for Action Verbs
    action_verbs = ["developed", "designed", "managed", "led", "built", "implemented", "coordinated", 
                    "optimized", "spearheaded", "accelerated", "created", "executed", "collaborated",
                    "engineered", "architected", "delivered", "facilitated", "improved"]
    detected_verbs = [v for v in action_verbs if v in text_lower]
    
    # 4. Check for Quantitative Metrics (%), $, million, etc.
    metric_patterns = [r'\b\d+%\b', r'\$\d+', r'\b\d+ million\b', r'\b\d+x\b', r'\bincreased\b', r'\breduced\b']
    has_metrics = any(re.search(pat, text_lower) for pat in metric_patterns)

    # 5. Score Calculations
    base_score = 65
    
    # Section presence increases score
    sections_score = (sum([has_experience, has_education, has_skills, has_projects, has_summary]) / 5) * 15
    
    # Action verbs diversity
    verbs_score = min(len(detected_verbs) * 1.5, 10)
    
    # Metrics score
    metrics_score = 10 if has_metrics else 2
    
    # Skill diversity
    skills_score = min(len(detected_skills) * 0.8, 10)
    
    ats_score = int(base_score + sections_score + verbs_score + metrics_score + skills_score)
    ats_score = min(max(ats_score, 45), 98) # Keep it realistic
    
    # Quality Score (scaled to 10)
    quality_score = round((ats_score / 10) + 0.1, 1)
    quality_score = min(quality_score, 9.8)

    # 6. Experience Level Estimation
    experience_level = "Entry Level"
    # Search for senior indicators
    senior_kws = ["senior", "sr.", "lead", "architect", "manager", "director", "principal"]
    senior_hits = sum(1 for kw in senior_kws if kw in text_lower)
    
    # Approximate years of experience patterns
    years_matches = re.findall(r'(\d+)\+?\s*years?', text_lower)
    max_years = 0
    for m in years_matches:
        try:
            val = int(m)
            if val < 30: # Filter out years like '2018'
                max_years = max(max_years, val)
        except ValueError:
            pass
            
    if max_years >= 8 or senior_hits >= 3:
        experience_level = "Senior / Lead"
    elif max_years >= 3 or senior_hits >= 1:
        experience_level = "Intermediate"
    elif "intern" in text_lower or "student" in text_lower:
        experience_level = "Junior / Intern"
        
    # 7. AI Summary Generation
    # Extract file name without extension to try to guess job title or domain
    domain_guess = "Professional"
    if "resume" in file_name:
        domain_guess = file_name.replace("resume", "").replace(".pdf", "").replace(".docx", "").strip(" _-")
        domain_guess = domain_guess.title() if domain_guess else "Professional"
    
    # Check top skills to refine domain
    tech_count = sum(1 for s in detected_skills if s in ["Python", "JavaScript", "TypeScript", "C++", "React", "Node.js", "SQL"])
    data_count = sum(1 for s in detected_skills if s in ["TensorFlow", "PyTorch", "Machine Learning", "Data Science", "Pandas"])
    design_count = sum(1 for s in detected_skills if s in ["Figma", "UI/UX", "Product Design"])
    
    profile_type = "Software Engineer"
    if data_count > tech_count:
        profile_type = "Data Scientist / ML Engineer"
    elif design_count > tech_count:
        profile_type = "Product Designer"
    elif "management" in text_lower or "project" in text_lower:
        profile_type = "Project / Product Manager"
    
    summary = (
        f"Dynamic and results-driven {profile_type} with a strong foundation in "
        f"{', '.join(detected_skills[:3])}. Demonstrated ability to apply analytical "
        f"thinking and modern methodologies to execute complex projects. Recognized for "
        f"driving operational efficiency, facilitating cross-functional collaboration, and "
        f"implementing best practices. Proactively adapts to new technological advancements "
        f"to deliver robust, user-centric solutions aligned with organizational objectives."
    )

    # 8. Strengths
    strengths = []
    if len(detected_skills) >= 6:
        strengths.append(f"Strong tech stack: Broad familiarity with key tools like {', '.join(detected_skills[:4])}.")
    else:
        strengths.append("Structured format: Resume is organized with readable and scannable blocks.")
        
    if has_experience:
        if len(detected_verbs) >= 5:
            strengths.append("Action-oriented descriptions: Uses strong verbs to convey role ownership.")
        else:
            strengths.append("Clear work history: Chronological presentation of previous roles.")
    
    if has_metrics:
        strengths.append("Quantitative impact: Demonstrates business value using measurable achievements.")
    else:
        strengths.append("Detail-oriented focus: Comprehensive descriptions of responsibilities and scope.")
        
    if has_education and has_projects:
        strengths.append("Balanced profile: Strong equilibrium between formal education and practical projects.")
    else:
        strengths.append("Focused career trajectory: Direct alignment between skills and targeted field.")

    # 9. Areas to Improve
    areas_to_improve = []
    if not has_metrics:
        areas_to_improve.append("Add measurable achievements: Quantify results using percentages or revenue impact.")
    if not has_summary:
        areas_to_improve.append("Strengthen professional summary: Add a clear positioning statement at the top.")
    if len(detected_skills) < 8:
        areas_to_improve.append("Improve ATS keyword targeting: Add more role-specific tools and methodologies.")
    if len(detected_verbs) < 6:
        areas_to_improve.append("Incorporate action-oriented verbs: Replace passive descriptions with active ownership verbs.")
        
    # Ensure we always have at least 3 improvements
    if len(areas_to_improve) < 3:
        areas_to_improve.append("Optimize layout hierarchy: Ensure skills are easily visible to the parser.")
    if len(areas_to_improve) < 3:
        areas_to_improve.append("Align formatting: Standardize bullet spacing and date formats for ATS systems.")

    # 10. AI Recommendations (Custom detailed structures)
    recommendations = []
    
    # Recommendation 1
    if not has_metrics:
        recommendations.append({
            "num": "01",
            "title": "Strengthen achievement-based descriptions",
            "desc": "Add measurable outcomes to demonstrate direct impact. Instead of writing 'Responsible for writing Python scripts', write 'Developed automated Python scripts that optimized data processing pipelines, reducing runtime by 35%.'"
        })
    else:
        recommendations.append({
            "num": "01",
            "title": "Structure bullets with the STAR method",
            "desc": "Ensure every project bullet point clearly explains the Situation, Task, Action, and Result, focusing primarily on the specific actions you took and the business outcomes achieved."
        })
        
    # Recommendation 2
    recommendations.append({
        "num": "02",
        "title": "Improve ATS keyword coverage and alignment",
        "desc": f"Map your detected skills ({', '.join(detected_skills[:5])}) directly to your target role requirements. Ensure standard variations of technologies (e.g. 'RESTful APIs', 'CI/CD') are written exactly as standard job descriptions represent them."
    })
    
    # Recommendation 3
    if not has_summary:
        recommendations.append({
            "num": "03",
            "title": "Strengthen your professional summary",
            "desc": "Construct a concise 3-line profile summary outlining your years of experience, core technical specialization, and a signature career achievement to grab recruiter attention in under 6 seconds."
        })
    else:
        recommendations.append({
            "num": "03",
            "title": "Refine summary positioning",
            "desc": "Tailor the professional summary at the top of your resume to specifically target the exact sub-domain or job tier you are applying for, utilizing search-friendly industry keywords."
        })

    return {
        "ats_score": ats_score,
        "quality_score": quality_score,
        "skills_count": len(detected_skills),
        "experience_level": experience_level,
        "summary": summary,
        "strengths": strengths,
        "areas_to_improve": areas_to_improve,
        "recommendations": recommendations,
        "skills": detected_skills
    }
