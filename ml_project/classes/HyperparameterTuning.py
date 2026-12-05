
import os
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.preprocessing import StandardScaler

from PreProcessing import PreProcessingModel


# ======================
# Setup
# ======================

data = PreProcessingModel()

os.makedirs("optimization_results", exist_ok=True)

summary = []


# ======================
# Decision Tree
# ======================

print("\n========== Decision Tree ==========")

cv_dt = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

pipeline = Pipeline([
    ("preprocessor", clone(data.preprocessor)),
    ("classifier", DecisionTreeClassifier(
        criterion="entropy",
        random_state=42
    ))
])

param_grid = {
    "classifier__max_depth": [8, 10, 12, 15, None],
    "classifier__min_samples_split": [2, 5, 10, 20],
    "classifier__min_samples_leaf": [1, 2, 4, 8]
}

grid_search_dt = GridSearchCV(
    estimator=pipeline,
    param_grid=param_grid,
    scoring="f1_macro",
    cv=cv_dt,
    n_jobs=-1,
    verbose=1
)

grid_search_dt.fit(data.X_train, data.y_train)

print("\nBest Parameters:")
print(grid_search_dt.best_params_)

print("\nBest CV Macro F1:")
print(round(grid_search_dt.best_score_, 4))

pd.DataFrame(grid_search_dt.cv_results_).to_csv(
    "optimization_results/decision_tree_grid_search.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.append({
    "Model": "Decision Tree",
    "Best Parameters": str(grid_search_dt.best_params_),
    "CV Folds": 5,
    "Scoring": "Macro F1",
    "Best CV Macro F1": grid_search_dt.best_score_
})


# ======================
# Random Forest
# ======================

print("\n========== Random Forest ==========")

cv_rf = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

pipeline = Pipeline([
    ("preprocessor", clone(data.preprocessor)),
    ("classifier", RandomForestClassifier(
        criterion="gini",
        random_state=42,
        n_jobs=2
    ))
])

param_grid = {
    "classifier__n_estimators": [100, 200],
    "classifier__max_depth": [12, 20, None],
    "classifier__min_samples_leaf": [1, 2]
}

grid_search_rf = GridSearchCV(
    estimator=pipeline,
    param_grid=param_grid,
    scoring="f1_macro",
    cv=cv_rf,
    n_jobs=1,
    verbose=1
)

grid_search_rf.fit(data.X_train, data.y_train)

print("\nBest Parameters:")
print(grid_search_rf.best_params_)

print("\nBest CV Macro F1:")
print(round(grid_search_rf.best_score_, 4))

pd.DataFrame(grid_search_rf.cv_results_).to_csv(
    "optimization_results/random_forest_grid_search.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.append({
    "Model": "Random Forest",
    "Best Parameters": str(grid_search_rf.best_params_),
    "CV Folds": 3,
    "Scoring": "Macro F1",
    "Best CV Macro F1": grid_search_rf.best_score_
})


# ======================
# Logistic Regression
# ======================

print("\n========== Logistic Regression ==========")

cv_lr = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

pipeline = Pipeline([
    ("preprocessor", clone(data.preprocessor)),
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        solver="lbfgs",
        max_iter=2000,
        random_state=42
    ))
])

param_grid = {
    "classifier__C": [0.01, 0.1, 1, 10, 100],
    "classifier__class_weight": [None, "balanced"]
}

grid_search_lr = GridSearchCV(
    estimator=pipeline,
    param_grid=param_grid,
    scoring="f1_macro",
    cv=cv_lr,
    n_jobs=1,
    verbose=1
)

grid_search_lr.fit(data.X_train, data.y_train)

print("\nBest Parameters:")
print(grid_search_lr.best_params_)

print("\nBest CV Macro F1:")
print(round(grid_search_lr.best_score_, 4))

pd.DataFrame(grid_search_lr.cv_results_).to_csv(
    "optimization_results/logistic_regression_grid_search.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.append({
    "Model": "Logistic Regression",
    "Best Parameters": str(grid_search_lr.best_params_),
    "CV Folds": 3,
    "Scoring": "Macro F1",
    "Best CV Macro F1": grid_search_lr.best_score_
})


# ======================
# Soft Voting Weight Optimization
# ======================

print("\n========== Soft Voting ==========")

from sklearn.ensemble import VotingClassifier
from sklearn.model_selection import cross_val_score

# These are the same three tuned estimators used in your Soft Voting model.
# Keep their configurations synchronized with VotingClassifier.py.

soft_voting_estimators = [
    ("decision_tree", Pipeline([
        ("preprocessor", clone(data.preprocessor)),
        ("classifier", DecisionTreeClassifier(
            criterion="entropy",
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        ))
    ])),

    ("random_forest", Pipeline([
        ("preprocessor", clone(data.preprocessor)),
        ("classifier", RandomForestClassifier(
            n_estimators=200,
            max_depth=None,
            min_samples_leaf=1,
            criterion="gini",
            random_state=42,
            n_jobs=2
        ))
    ])),

    ("logistic_regression", Pipeline([
        ("preprocessor", clone(data.preprocessor)),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            C=1,
            class_weight=None,
            solver="lbfgs",
            random_state=42,
            max_iter=25000
        ))
    ]))
]

soft_voting_model = VotingClassifier(
    estimators=soft_voting_estimators,
    voting="soft",
    n_jobs=1
)

cv_soft = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

weight_combinations = [
    [1, 1, 1],
    [2, 1, 1],
    [2, 2, 1],
    [2, 3, 1],
    [3, 2, 1]
]

soft_voting_results = []
best_score = -1
best_weights = None

for weights in weight_combinations:

    soft_voting_model.set_params(weights=weights)

    scores = cross_val_score(
        soft_voting_model,
        data.X_train,
        data.y_train,
        cv=cv_soft,
        scoring="f1_macro",
        n_jobs=1
    )

    mean_score = scores.mean()
    std_score = scores.std()

    print(
        f"Weights: {weights} | "
        f"Macro F1: {mean_score:.4f} "
        f"+/- {std_score:.4f}"
    )

    soft_voting_results.append({
        "Model": "Soft Voting",
        "Weights": str(weights),
        "CV Folds": 3,
        "Scoring": "Macro F1",
        "Mean CV Macro F1": mean_score,
        "Std CV Macro F1": std_score
    })

    if mean_score > best_score:
        best_score = mean_score
        best_weights = weights


# Save all Soft Voting weight results
soft_voting_df = pd.DataFrame(soft_voting_results)

soft_voting_df.to_csv(
    "optimization_results/soft_voting_weight_search.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nBest Soft Voting Weights:")
print(best_weights)

print("Best CV Macro F1:")
print(round(best_score, 4))


# Add best Soft Voting configuration to summary
summary.append({
    "Model": "Soft Voting",
    "Best Parameters": f"Weights={best_weights}",
    "CV Folds": 3,
    "Scoring": "Macro F1",
    "Best CV Macro F1": best_score
})


# ======================
# Final Summary
# ======================

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    "optimization_results/optimization_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== Optimization Summary ==========")
print(summary_df.to_string(index=False))

print("\nAll optimization results saved successfully!")
