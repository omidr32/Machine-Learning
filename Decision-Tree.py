import pandas as pd
import matplotlib.pyplot as plt
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.tree import DecisionTreeClassifier
from sklearn.tree import plot_tree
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
        criterion="entropy",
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

# ==========================================
# Confusion Matrix
# ==========================================

os.makedirs("outputs", exist_ok=True)

cm = confusion_matrix(y_test, y_pred)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=[
        "Low Risk",
        "Moderate Risk",
        "High Risk"
    ]
)

disp.plot(cmap="Blues")

plt.title("Decision Tree Confusion Matrix")
plt.tight_layout()

plt.savefig("outputs/confusion_matrix.png")
plt.show()

# ==========================================
# Feature Importance
# ==========================================

classifier = model.named_steps["classifier"]

feature_names = (
    model.named_steps["preprocessor"]
    .get_feature_names_out()
)

importance = pd.DataFrame({
    "Feature": feature_names,
    "Importance": classifier.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTop 15 Important Features:")
print(importance.head(15).to_string(index=False))

importance.to_csv(
    "outputs/feature_importance.csv",
    index=False
)

# importance.head(15).sort_values(
#     by="Importance"
# ).plot(
#     x="Feature",
#     y="Importance",
#     kind="barh",
#     legend=False,
#     figsize=(10, 7)
# )

# plt.title("Feature Importance - Decision Tree")
# plt.tight_layout()

# plt.savefig("outputs/feature_importance.png")
# plt.show()

# ==========================================
# Decision Tree Visualization
# ==========================================

classifier = model.named_steps["classifier"]

feature_names = (
    model.named_steps["preprocessor"]
    .get_feature_names_out()
)

plt.figure(figsize=(28, 14))

plot_tree(
    classifier,
    feature_names=feature_names,
    class_names=[
        "Low Risk",
        "Moderate Risk",
        "High Risk"
    ],
    filled=True,
    rounded=True,
    max_depth=3,
    fontsize=8
)

plt.title("Decision Tree - First 3 Levels")

plt.tight_layout()

plt.savefig(
    "outputs/decision_tree.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# نمایش اطلاعات درخت
print("\n================================")
print("DECISION TREE INFORMATION")
print("================================")

print("Tree Depth:", classifier.get_depth())
print("Number of Leaves:", classifier.get_n_leaves())
print("Number of Nodes:", classifier.tree_.node_count)

# ==========================================
# Save Test Predictions
# ==========================================

results = X_test.copy()

results["Actual"] = y_test
results["Predicted"] = y_pred

results["Actual_Label"] = results["Actual"].map(target_names)
results["Predicted_Label"] = results["Predicted"].map(target_names)

results.to_csv(
    "outputs/test_predictions.csv",
    index=False
)

# ==========================================
# Save Model
# ==========================================

joblib.dump(
    model,
    "outputs/decision_tree_model.pkl"
)

# ==========================================
# Save Metrics
# ==========================================

metrics = pd.DataFrame({
    "Metric": [
        "Accuracy",
        "Precision",
        "Recall",
        "F1 Score"
    ],
    "Value": [
        accuracy,
        precision,
        recall,
        f1
    ]
})

metrics.to_csv(
    "outputs/metrics.csv",
    index=False
)

print("\n================================")
print("ALL TASKS COMPLETED!")
print("================================")

