import io
import re
from typing import Optional
from langchain_core.tools import tool


def extract_text_from_pdf(file_bytes: bytes) -> str:
    import pdfplumber
    text = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)


def extract_text_from_docx(file_bytes: bytes) -> str:
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(para.text for para in doc.paragraphs if para.text.strip())


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    ext = filename.lower().split(".")[-1]
    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        return extract_text_from_docx(file_bytes)
    else:
        return file_bytes.decode("utf-8", errors="ignore")


@tool
def analyze_resume_content(resume_text: str) -> str:
    """Analyze resume text and return structured feedback with scores."""
    word_count = len(resume_text.split())
    has_email = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resume_text))
    has_phone = bool(re.search(r"[\+]?[\d\s\-\(\)]{10,}", resume_text))
    has_linkedin = "linkedin" in resume_text.lower()
    has_github = "github" in resume_text.lower()

    sections = {
        "experience": any(kw in resume_text.lower() for kw in ["experience", "work history", "employment"]),
        "education": any(kw in resume_text.lower() for kw in ["education", "university", "degree", "bachelor", "master"]),
        "skills": any(kw in resume_text.lower() for kw in ["skills", "technologies", "tools", "proficient"]),
        "projects": any(kw in resume_text.lower() for kw in ["project", "built", "developed", "created"]),
        "summary": any(kw in resume_text.lower() for kw in ["summary", "objective", "profile", "about"]),
        "achievements": any(kw in resume_text.lower() for kw in ["achievement", "award", "certification", "accomplishment"]),
    }

    action_verbs = ["developed", "built", "led", "managed", "designed", "implemented",
                    "created", "improved", "increased", "reduced", "optimized", "delivered"]
    has_action_verbs = sum(1 for v in action_verbs if v in resume_text.lower())

    quantified = bool(re.search(r"\d+%|\$\d+|\d+\s*(million|billion|thousand|users|customers|projects)", resume_text.lower()))

    return f"""
RESUME_ANALYSIS:
word_count={word_count}
has_email={has_email}
has_phone={has_phone}
has_linkedin={has_linkedin}
has_github={has_github}
sections={sections}
action_verb_count={has_action_verbs}
has_quantified_results={quantified}
resume_text_preview={resume_text[:500]}
"""


@tool
def check_ats_compatibility(resume_text: str) -> str:
    """Check if the resume is ATS (Applicant Tracking System) compatible."""
    issues = []
    tips = []

    if len(resume_text) < 200:
        issues.append("Resume is too short — ATS may not extract enough information")
    if not re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resume_text):
        issues.append("Missing email address")
    if not re.search(r"[\+]?[\d\s\-\(\)]{10,}", resume_text):
        issues.append("Missing phone number")

    fancy_chars = re.findall(r"[^\x00-\x7F]", resume_text)
    if len(fancy_chars) > 20:
        issues.append("Contains many special characters — may confuse ATS parsers")

    if not any(kw in resume_text.lower() for kw in ["experience", "education", "skills"]):
        issues.append("Missing standard section headers (Experience, Education, Skills)")

    tips.append("Use standard fonts (Arial, Calibri, Times New Roman)")
    tips.append("Avoid tables, columns, and graphics — ATS can't read them")
    tips.append("Use keywords from the job description")
    tips.append("Save as .docx or simple PDF (not scanned image)")
    tips.append("Spell out abbreviations at least once")

    score = max(0, 100 - (len(issues) * 15))

    return f"""
ATS_COMPATIBILITY:
score={score}
issues={issues}
tips={tips}
"""


@tool
def match_job_roles(resume_text: str) -> str:
    """Match resume to suitable job roles based on skills and experience."""
    text_lower = resume_text.lower()

    role_keywords = {
        "Software Engineer": ["python", "java", "javascript", "react", "node", "api", "backend", "frontend", "fullstack", "git", "aws"],
        "Data Scientist": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "pandas", "numpy", "data analysis", "sql", "statistics"],
        "DevOps Engineer": ["docker", "kubernetes", "ci/cd", "jenkins", "terraform", "aws", "azure", "linux", "ansible", "monitoring"],
        "Product Manager": ["product", "roadmap", "stakeholder", "agile", "scrum", "requirements", "metrics", "user story", "backlog", "kpi"],
        "Data Analyst": ["sql", "excel", "tableau", "power bi", "data visualization", "analytics", "reporting", "dashboard", "python", "statistics"],
        "UI/UX Designer": ["figma", "sketch", "adobe", "prototyping", "wireframe", "user research", "design system", "ux", "ui", "usability"],
        "AI/ML Engineer": ["pytorch", "tensorflow", "llm", "langchain", "openai", "nlp", "computer vision", "model training", "neural network", "transformers"],
        "Cloud Architect": ["aws", "azure", "gcp", "cloud", "microservices", "serverless", "vpc", "iam", "s3", "lambda"],
        "Cybersecurity Analyst": ["security", "penetration", "vulnerability", "firewall", "siem", "encryption", "compliance", "iso", "threat", "soc"],
        "Business Analyst": ["requirements", "process improvement", "bpmn", "stakeholder", "documentation", "analysis", "workflow", "erp", "crm"],
    }

    matches = {}
    for role, keywords in role_keywords.items():
        matched = [kw for kw in keywords if kw in text_lower]
        score = round((len(matched) / len(keywords)) * 100)
        if score > 10:
            matches[role] = {"score": score, "matched_keywords": matched}

    top_matches = sorted(matches.items(), key=lambda x: x[1]["score"], reverse=True)[:5]

    return f"JOB_ROLE_MATCHES:\n" + "\n".join(
        f"{role}: {data['score']}% match — keywords: {', '.join(data['matched_keywords'])}"
        for role, data in top_matches
    )
