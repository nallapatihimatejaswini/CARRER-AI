import re
from typing import List, Dict, Any

from pypdf import PdfReader


# ============================================================
# CareerAI Resume Analyzer
# ============================================================

CAREER_SKILLS = {
    "Machine Learning Engineer": [
        "python",
        "machine learning",
        "pandas",
        "numpy",
        "scikit-learn",
        "tensorflow",
        "pytorch",
        "sql",
        "deep learning"
    ],

    "Data Scientist": [
        "python",
        "pandas",
        "numpy",
        "machine learning",
        "statistics",
        "sql",
        "matplotlib",
        "seaborn",
        "data visualization"
    ],

    "Frontend Developer": [
        "html",
        "css",
        "javascript",
        "react",
        "typescript",
        "redux",
        "tailwind",
        "next.js"
    ],

    "Backend Developer": [
        "python",
        "java",
        "sql",
        "fastapi",
        "node.js",
        "rest api",
        "postgresql",
        "mongodb"
    ],

    "Full Stack Developer": [
        "html",
        "css",
        "javascript",
        "react",
        "node.js",
        "sql",
        "mongodb",
        "rest api"
    ],

    "DevOps Engineer": [
        "linux",
        "git",
        "docker",
        "aws",
        "kubernetes",
        "ci/cd",
        "jenkins",
        "terraform"
    ]
}


# ============================================================
# Extract text from PDF
# ============================================================

def extract_resume_text(pdf_file) -> str:
    """
    Extract text from an uploaded PDF resume.
    """

    try:
        reader = PdfReader(pdf_file)

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text.strip()

    except Exception as error:
        raise ValueError(
            f"Could not read the PDF resume: {str(error)}"
        )


# ============================================================
# Clean text
# ============================================================

def clean_text(text: str) -> str:
    """
    Convert resume text to lowercase and normalize spaces.
    """

    text = text.lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# Find skills
# ============================================================

def find_skills(text: str) -> List[str]:
    """
    Find known technical skills in resume text.
    """

    cleaned_text = clean_text(text)

    found_skills = []

    all_skills = set()

    for skills in CAREER_SKILLS.values():
        for skill in skills:
            all_skills.add(skill)

    for skill in all_skills:

        # Escape special characters such as +, ., /
        pattern = re.escape(skill.lower())

        if re.search(r"(?<!\w)" + pattern + r"(?!\w)", cleaned_text):
            found_skills.append(skill)

    return sorted(found_skills)


# ============================================================
# Calculate career match
# ============================================================

def calculate_career_matches(
    found_skills: List[str]
) -> List[Dict[str, Any]]:
    """
    Calculate how strongly the resume matches each career.
    """

    found_set = set(skill.lower() for skill in found_skills)

    results = []

    for career, required_skills in CAREER_SKILLS.items():

        required_set = set(
            skill.lower()
            for skill in required_skills
        )

        matched = sorted(
            found_set.intersection(required_set)
        )

        missing = sorted(
            required_set - found_set
        )

        if len(required_set) > 0:
            percentage = (
                len(matched) / len(required_set)
            ) * 100
        else:
            percentage = 0

        results.append({
            "career": career,
            "match_percentage": round(percentage, 2),
            "matched_skills": matched,
            "missing_skills": missing
        })

    results.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return results


# ============================================================
# Resume quality score
# ============================================================

def calculate_resume_score(
    resume_text: str,
    found_skills: List[str]
) -> int:
    """
    Calculate a simple resume quality score.
    """

    score = 0

    text = clean_text(resume_text)

    # Skills
    if len(found_skills) >= 5:
        score += 30
    elif len(found_skills) >= 3:
        score += 20
    elif len(found_skills) >= 1:
        score += 10

    # Education
    education_keywords = [
        "education",
        "degree",
        "b.tech",
        "btech",
        "bachelor",
        "engineering",
        "university",
        "college"
    ]

    if any(word in text for word in education_keywords):
        score += 15

    # Projects
    project_keywords = [
        "project",
        "projects",
        "github"
    ]

    if any(word in text for word in project_keywords):
        score += 15

    # Experience
    experience_keywords = [
        "experience",
        "internship",
        "intern",
        "worked",
        "developer"
    ]

    if any(word in text for word in experience_keywords):
        score += 15

    # Certifications
    certification_keywords = [
        "certification",
        "certified",
        "certificate",
        "course"
    ]

    if any(word in text for word in certification_keywords):
        score += 10

    # Contact information
    if "@" in text:
        score += 5

    if re.search(r"\b\d{10}\b", text):
        score += 5

    # Resume length
    if len(text) >= 1000:
        score += 5

    return min(score, 100)


# ============================================================
# Generate suggestions
# ============================================================

def generate_suggestions(
    resume_text: str,
    found_skills: List[str],
    top_career: str
) -> List[str]:

    suggestions = []

    text = clean_text(resume_text)

    # Skills suggestion
    if len(found_skills) < 5:
        suggestions.append(
            "Add more relevant technical skills to your resume."
        )

    # Projects
    if "project" not in text:
        suggestions.append(
            "Add a Projects section with 2-3 strong technical projects."
        )

    # GitHub
    if "github" not in text:
        suggestions.append(
            "Add your GitHub profile and project repositories."
        )

    # Experience
    if (
        "experience" not in text
        and "internship" not in text
        and "intern" not in text
    ):
        suggestions.append(
            "Add internship, training, freelance, or practical experience."
        )

    # Education
    if "education" not in text:
        suggestions.append(
            "Add a clear Education section."
        )

    # Career-specific skills
    career_skills = CAREER_SKILLS.get(
        top_career,
        []
    )

    missing_career_skills = [
        skill
        for skill in career_skills
        if skill.lower() not in [
            found.lower()
            for found in found_skills
        ]
    ]

    if missing_career_skills:
        suggestions.append(
            "For "
            + top_career
            + ", consider learning: "
            + ", ".join(missing_career_skills[:5])
            + "."
        )

    if not suggestions:
        suggestions.append(
            "Your resume has a good technical foundation. "
            "Keep improving projects and measurable achievements."
        )

    return suggestions


# ============================================================
# Main resume analysis function
# ============================================================

def analyze_resume(pdf_file) -> Dict[str, Any]:
    """
    Complete resume analysis.
    """

    resume_text = extract_resume_text(pdf_file)

    if not resume_text:
        raise ValueError(
            "No readable text was found in the PDF."
        )

    found_skills = find_skills(resume_text)

    career_matches = calculate_career_matches(
        found_skills
    )

    if career_matches:

        top_career = career_matches[0]["career"]

        top_match = career_matches[0]["match_percentage"]

    else:

        top_career = "Not enough information"

        top_match = 0

    resume_score = calculate_resume_score(
        resume_text,
        found_skills
    )

    suggestions = generate_suggestions(
        resume_text,
        found_skills,
        top_career
    )

    return {
        "resume_score": resume_score,

        "detected_skills": found_skills,

        "top_career": top_career,

        "top_career_match": top_match,

        "career_matches": career_matches,

        "suggestions": suggestions,

        "text_length": len(resume_text)
    }


# ============================================================
# Simple terminal test
# ============================================================

if __name__ == "__main__":

    print("CareerAI Resume Analyzer loaded successfully!")
    print("Supported careers:")

    for career in CAREER_SKILLS:
        print("-", career)