from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from pypdf import PdfReader
import io
import re

from ml.predictor import predict_career


# ============================================================
# CareerAI Backend
# ============================================================

app = FastAPI(
    title="CareerAI API",
    description="AI-powered student career recommendation platform",
    version="2.1.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5179",
        "http://127.0.0.1:5179",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Student Input Model
# ============================================================

class StudentProfile(BaseModel):
    name: str
    skills: List[str]
    interests: List[str]
    cgpa: float


# ============================================================
# Career Information
# ============================================================

CAREER_DETAILS = {

    "Machine Learning Engineer": {
        "description":
            "Build and deploy machine learning models and intelligent applications.",

        "salary": "₹6L - ₹18L",

        "demand": "Very High",

        "skills": [
            "Python",
            "Machine Learning",
            "Pandas",
            "NumPy",
            "SQL",
            "TensorFlow"
        ],

        "roadmap": [
            "Learn Python",
            "Learn NumPy and Pandas",
            "Learn Statistics",
            "Learn Machine Learning",
            "Learn Deep Learning",
            "Build ML projects",
            "Deploy ML models"
        ],

        "links": {
            "Google Machine Learning":
                "https://developers.google.com/machine-learning",

            "Kaggle":
                "https://www.kaggle.com/learn",

            "Scikit-learn":
                "https://scikit-learn.org/"
        }
    },


    "Data Scientist": {
        "description":
            "Analyze data and build predictive models to solve real-world problems.",

        "salary": "₹6L - ₹20L",

        "demand": "High",

        "skills": [
            "Python",
            "Pandas",
            "NumPy",
            "Machine Learning",
            "Statistics",
            "SQL"
        ],

        "roadmap": [
            "Learn Python",
            "Learn SQL",
            "Learn Statistics",
            "Learn Pandas and NumPy",
            "Learn Data Visualization",
            "Learn Machine Learning",
            "Build data science projects"
        ],

        "links": {
            "Kaggle Learn":
                "https://www.kaggle.com/learn",

            "Python":
                "https://www.python.org/",

            "Pandas":
                "https://pandas.pydata.org/"
        }
    },


    "Frontend Developer": {
        "description":
            "Create modern, responsive and interactive web interfaces.",

        "salary": "₹4L - ₹14L",

        "demand": "High",

        "skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "TypeScript"
        ],

        "roadmap": [
            "Learn HTML",
            "Learn CSS",
            "Learn JavaScript",
            "Learn responsive design",
            "Learn React",
            "Learn TypeScript",
            "Build frontend projects"
        ],

        "links": {
            "React":
                "https://react.dev/",

            "MDN Web Docs":
                "https://developer.mozilla.org/",

            "TypeScript":
                "https://www.typescriptlang.org/"
        }
    },


    "DevOps Engineer": {
        "description":
            "Automate deployment, infrastructure and software delivery pipelines.",

        "salary": "₹6L - ₹18L",

        "demand": "High",

        "skills": [
            "Linux",
            "Docker",
            "AWS",
            "Git",
            "CI/CD",
            "Kubernetes"
        ],

        "roadmap": [
            "Learn Linux",
            "Learn Git",
            "Learn Docker",
            "Learn CI/CD",
            "Learn AWS",
            "Learn Kubernetes",
            "Deploy cloud applications"
        ],

        "links": {
            "Docker":
                "https://www.docker.com/",

            "AWS":
                "https://aws.amazon.com/",

            "Kubernetes":
                "https://kubernetes.io/"
        }
    },


    "Backend Developer": {
        "description":
            "Build scalable server-side applications, APIs and databases.",

        "salary": "₹5L - ₹15L",

        "demand": "High",

        "skills": [
            "Python",
            "Java",
            "SQL",
            "API",
            "FastAPI",
            "Node.js"
        ],

        "roadmap": [
            "Learn programming fundamentals",
            "Learn SQL",
            "Learn REST APIs",
            "Learn FastAPI or Node.js",
            "Learn databases",
            "Learn authentication",
            "Deploy backend applications"
        ],

        "links": {
            "FastAPI":
                "https://fastapi.tiangolo.com/",

            "Node.js":
                "https://nodejs.org/",

            "PostgreSQL":
                "https://www.postgresql.org/"
        }
    },


    "Full Stack Developer": {
        "description":
            "Develop complete web applications using frontend and backend technologies.",

        "salary": "₹5L - ₹16L",

        "demand": "Very High",

        "skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Node.js",
            "SQL"
        ],

        "roadmap": [
            "Learn HTML",
            "Learn CSS",
            "Learn JavaScript",
            "Learn React",
            "Learn Node.js",
            "Learn SQL",
            "Build full-stack applications"
        ],

        "links": {
            "React":
                "https://react.dev/",

            "MDN Web Docs":
                "https://developer.mozilla.org/",

            "Node.js":
                "https://nodejs.org/"
        }
    }
}


# ============================================================
# Health Check
# ============================================================

@app.get("/")
def home():

    return {
        "message": "CareerAI Backend is running successfully 🚀",
        "status": "online",
        "ml_model": "Random Forest",
        "version": "2.1.0"
    }


# ============================================================
# Get All Careers
# ============================================================

@app.get("/api/careers")
def get_careers():

    careers = []

    for career_name, details in CAREER_DETAILS.items():

        careers.append({
            "career": career_name,
            "description": details["description"],
            "salary": details["salary"],
            "demand": details["demand"],
            "skills": details["skills"],
            "roadmap": details["roadmap"],
            "links": details["links"]
        })

    return {
        "count": len(careers),
        "careers": careers
    }


# ============================================================
# Career Recommendation
# ============================================================

@app.post("/api/recommend")
def recommend_career(profile: StudentProfile):

    # --------------------------------------------------------
    # Clean student skills
    # --------------------------------------------------------

    student_skills = [
        skill.strip().lower()
        for skill in profile.skills
        if skill and skill.strip()
    ]

    if not student_skills:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one skill."
        )

    # --------------------------------------------------------
    # ML Prediction
    # --------------------------------------------------------

    prediction = predict_career(student_skills)

    predicted_career = prediction["predicted_career"]

    confidence = float(prediction["confidence"])

    ml_recommendations = prediction["recommendations"]

    recommendations = []

    # --------------------------------------------------------
    # Build detailed recommendations
    # --------------------------------------------------------

    for item in ml_recommendations:

        career_name = item["career"]

        match_percentage = float(item["confidence"])

        details = CAREER_DETAILS.get(career_name)

        if details is None:
            continue

        career_skills = details["skills"]

        matched_skills = []
        missing_skills = []

        for skill in career_skills:

            if skill.lower() in student_skills:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        recommendations.append({

            "career": career_name,

            "match_percentage": match_percentage,

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "description": details["description"],

            "salary": details["salary"],

            "demand": details["demand"],

            "roadmap": details["roadmap"],

            "links": details["links"]
        })

    # --------------------------------------------------------
    # Final Response
    # --------------------------------------------------------

    return {

        "student": profile.name,

        "cgpa": profile.cgpa,

        "predicted_career": predicted_career,

        "ml_confidence": confidence,

        "recommendations": recommendations
    }


# ============================================================
# Resume Text Extraction
# ============================================================

def extract_resume_text(pdf_bytes: bytes) -> str:

    try:

        pdf_file = io.BytesIO(pdf_bytes)

        reader = PdfReader(pdf_file)

        text_parts = []

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text_parts.append(page_text)

        text = "\n".join(text_parts)

        return text

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Could not read PDF: {str(e)}"
        )


# ============================================================
# Skill Detection
# ============================================================

SUPPORTED_SKILLS = {

    "python": "Python",
    "java": "Java",
    "javascript": "JavaScript",
    "typescript": "TypeScript",

    "html": "HTML",
    "css": "CSS",

    "react": "React",
    "node.js": "Node.js",
    "nodejs": "Node.js",

    "sql": "SQL",

    "fastapi": "FastAPI",
    "api": "API",

    "pandas": "Pandas",
    "numpy": "NumPy",

    "machine learning": "Machine Learning",
    "machine-learning": "Machine Learning",

    "tensorflow": "TensorFlow",
    "statistics": "Statistics",

    "linux": "Linux",
    "docker": "Docker",
    "aws": "AWS",
    "git": "Git",
    "ci/cd": "CI/CD",
    "kubernetes": "Kubernetes"
}


def detect_skills(text: str) -> List[str]:

    text_lower = text.lower()

    detected = []

    for keyword, display_name in SUPPORTED_SKILLS.items():

        if keyword in text_lower:

            if display_name not in detected:
                detected.append(display_name)

    return detected


# ============================================================
# Detect CGPA
# ============================================================

def detect_cgpa(text: str):

    patterns = [

        r"cgpa\s*[:\-]?\s*(\d+(?:\.\d+)?)",

        r"c\.g\.p\.a\s*[:\-]?\s*(\d+(?:\.\d+)?)",

        r"gpa\s*[:\-]?\s*(\d+(?:\.\d+)?)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            try:

                value = float(match.group(1))

                if 0 <= value <= 10:
                    return value

            except ValueError:
                pass

    return None


# ============================================================
# Resume Upload API
# ============================================================

@app.post("/api/resume/analyze")
async def analyze_resume(
    file: UploadFile = File(...)
):

    # --------------------------------------------------------
    # Check file type
    # --------------------------------------------------------

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a file."
        )

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF resume files are supported."
        )

    # --------------------------------------------------------
    # Read uploaded file
    # --------------------------------------------------------

    pdf_bytes = await file.read()

    if not pdf_bytes:

        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    # --------------------------------------------------------
    # Extract resume text
    # --------------------------------------------------------

    resume_text = extract_resume_text(pdf_bytes)

    if not resume_text.strip():

        raise HTTPException(
            status_code=400,
            detail=(
                "No readable text was found in the PDF. "
                "Please upload a text-based PDF."
            )
        )

    # --------------------------------------------------------
    # Detect skills
    # --------------------------------------------------------

    detected_skills = detect_skills(resume_text)

    # --------------------------------------------------------
    # Detect CGPA
    # --------------------------------------------------------

    detected_cgpa = detect_cgpa(resume_text)

    # --------------------------------------------------------
    # ML Prediction
    # --------------------------------------------------------

    prediction = None

    if detected_skills:

        prediction = predict_career(
            [skill.lower() for skill in detected_skills]
        )

    # --------------------------------------------------------
    # Prepare response
    # --------------------------------------------------------

    if prediction:

        predicted_career = prediction["predicted_career"]

        confidence = float(prediction["confidence"])

        recommendations = []

        for item in prediction["recommendations"]:

            career_name = item["career"]

            details = CAREER_DETAILS.get(career_name)

            if not details:
                continue

            career_skills = details["skills"]

            matched_skills = []

            missing_skills = []

            detected_lower = [
                skill.lower()
                for skill in detected_skills
            ]

            for skill in career_skills:

                if skill.lower() in detected_lower:

                    matched_skills.append(skill)

                else:

                    missing_skills.append(skill)

            recommendations.append({

                "career": career_name,

                "match_percentage":
                    float(item["confidence"]),

                "matched_skills":
                    matched_skills,

                "missing_skills":
                    missing_skills,

                "description":
                    details["description"],

                "salary":
                    details["salary"],

                "demand":
                    details["demand"],

                "roadmap":
                    details["roadmap"],

                "links":
                    details["links"]
            })

    else:

        predicted_career = "Unable to predict"

        confidence = 0.0

        recommendations = []

    # --------------------------------------------------------
    # Final Resume Response
    # --------------------------------------------------------

    return {

        "filename": file.filename,

        "message": "Resume analyzed successfully 🚀",

        "resume_text_length": len(resume_text),

        "detected_skills": detected_skills,

        "detected_cgpa": detected_cgpa,

        "predicted_career": predicted_career,

        "ml_confidence": confidence,

        "recommendations": recommendations
    }