import pandas as pd
import matplotlib.pyplot as plt
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

import os

# ========================================== 
# Load Dataset
# ==========================================

df = pd.read_csv("mental_health_risk_dataset.csv")

print("Dataset Shape:", df.shape)

# Dataset info
# print("\nDataset Information:")
# print(df.info())

# Check missing values
# print("\nMissing Values:")
# print(df.isnull().sum())

# ==========================================
# Separate Features and Target
# ==========================================

X = df.drop("mental_health_risk", axis=1)
y = df["mental_health_risk"]

target_names = {
    0: "Low Risk",
    1: "Moderate Risk",
    2: "High Risk"
}

# ==========================================
# Identify Categorical Columns
# ==========================================

categorical_columns = [
    "gender",
    "marital_status",
    "employment_status"
]

ordinal_columns = ["education_level"]

numeric_columns = [
    col for col in X.columns
    if col not in categorical_columns + ordinal_columns
]

# ==========================================
# Preprocessing
# ==========================================

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])

education_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("ordinal", OrdinalEncoder(
        categories=[[
            "High School",
            "Bachelor",
            "Master",
            "PhD"
        ]],
        handle_unknown="use_encoded_value",
        unknown_value=-1
    ))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_columns),
    ("categorical", categorical_pipeline, categorical_columns),
    ("education", education_pipeline, ordinal_columns)
])

# ==========================================
# Train Test Split
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

print("\nTraining Samples:", len(X_train))
print("Testing Samples:", len(X_test))

# ==========================================
# Train Model
# ==========================================

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", DecisionTreeClassifier(
        criterion="gini",
        random_state=42
    ))
])

model.fit(X_train, y_train)

print("\nModel Training Completed!")

# ==========================================
# Prediction
# ==========================================

y_pred = model.predict(X_test)

# ==========================================
# Evaluation Metrics
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

print("\n================================")
print("MODEL EVALUATION")
print("================================")

print(f"Accuracy  : {accuracy * 100:.2f}%")
print(f"Precision : {precision * 100:.2f}%")
print(f"Recall    : {recall * 100:.2f}%")
print(f"F1 Score  : {f1 * 100:.2f}%")

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    target_names=[
        "Low Risk",
        "Moderate Risk",
        "High Risk"
    ],
    zero_division=0
))
