import joblib
import pandas as pd
import os


# --------------------------------------------------
# Find the trained model
# --------------------------------------------------

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "model.pkl"
)


# --------------------------------------------------
# Load trained ML model
# --------------------------------------------------

model = joblib.load(MODEL_PATH)


# --------------------------------------------------
# Features used during training
# --------------------------------------------------

FEATURES = [
    "python",
    "machine_learning",
    "sql",
    "pandas",
    "numpy",
    "tensorflow",
    "statistics",
    "react",
    "javascript",
    "nodejs",
    "html",
    "css",
    "java",
    "api",
    "fastapi",
    "linux",
    "docker",
    "aws",
    "git",
    "kubernetes",
    "ci_cd"
]


# --------------------------------------------------
# Convert student skills into ML features
# --------------------------------------------------

def create_features(student_skills):

    normalized_skills = set()

    for skill in student_skills:

        skill = skill.strip().lower()

        normalized_skills.add(skill)

        # Convert common variations
        normalized_skills.add(
            skill.replace(" ", "_")
        )

        normalized_skills.add(
            skill.replace("_", " ")
        )

        normalized_skills.add(
            skill.replace("-", "_")
        )


    values = []

    for feature in FEATURES:

        if feature in normalized_skills:

            values.append(1)

        else:

            values.append(0)


    return pd.DataFrame(
        [values],
        columns=FEATURES
    )


# --------------------------------------------------
# Predict career
# --------------------------------------------------

def predict_career(student_skills):

    features = create_features(student_skills)

    prediction = model.predict(features)[0]

    probabilities = model.predict_proba(features)[0]

    classes = model.classes_

    probability_map = dict(
        zip(classes, probabilities)
    )


    # --------------------------------------------------
    # Sort careers by probability
    # --------------------------------------------------

    sorted_careers = sorted(
        probability_map.items(),
        key=lambda item: item[1],
        reverse=True
    )


    recommendations = []


    for career, probability in sorted_careers:

        recommendations.append(
            {
                "career": career,
                "confidence": round(
                    probability * 100,
                    2
                )
            }
        )


    return {
        "predicted_career": prediction,
        "confidence": round(
            probability_map[prediction] * 100,
            2
        ),
        "recommendations": recommendations
    }