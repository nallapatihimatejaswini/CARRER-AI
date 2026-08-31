import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier


# --------------------------------------------------
# Load Dataset
# --------------------------------------------------

data = pd.read_csv("dataset.csv")

print("\nDataset loaded successfully!")
print("Dataset shape:", data.shape)


# --------------------------------------------------
# Separate Features and Target
# --------------------------------------------------

X = data.drop("career", axis=1)
y = data["career"]


# --------------------------------------------------
# Create Machine Learning Model
# --------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)


# --------------------------------------------------
# Train Model
# --------------------------------------------------

print("\nTraining CareerAI ML model...")

model.fit(X, y)


# --------------------------------------------------
# Training Accuracy
# --------------------------------------------------

training_predictions = model.predict(X)

training_accuracy = (
    training_predictions == y
).mean() * 100


print("\nModel training completed!")

print(
    "Training accuracy:",
    round(training_accuracy, 2),
    "%"
)


# --------------------------------------------------
# Save Model
# --------------------------------------------------

joblib.dump(
    model,
    "model.pkl"
)


print("\nModel saved successfully!")
print("File: model.pkl")


# --------------------------------------------------
# Show Career Classes
# --------------------------------------------------

print("\nCareer classes learned by the model:")

for career in model.classes_:
    print("-", career)


print("\nCareerAI ML model is ready! 🚀")