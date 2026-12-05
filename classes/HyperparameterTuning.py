from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.preprocessing import StandardScaler

from PreProcessing import PreProcessingModel

data = PreProcessingModel()

# ======================
# Decision Tree
# ======================

# cv = StratifiedKFold(
#     n_splits=5,
#     shuffle=True,
#     random_state=42
# )

# pipeline = Pipeline([
#     ("preprocessor", clone(data.preprocessor)),
#     ("classifier", DecisionTreeClassifier(
#         criterion="entropy",
#         random_state=42
#     ))
# ])

# param_grid = {
#     "classifier__max_depth": [8, 10, 12, 15, None],
#     "classifier__min_samples_split": [2, 5, 10, 20],
#     "classifier__min_samples_leaf": [1, 2, 4, 8]
# }

# grid_search = GridSearchCV(
#     estimator=pipeline,
#     param_grid=param_grid,
#     scoring="f1_macro",
#     cv=cv,
#     n_jobs=-1,
#     verbose=1
# )

# grid_search.fit(data.X_train, data.y_train)

# print("Best Parameters:")
# print(grid_search.best_params_)

# print("Best CV Macro F1:")
# print(round(grid_search.best_score_, 4))

# ======================
# Random Forest
# ======================

# cv = StratifiedKFold(
#     n_splits=3,
#     shuffle=True,
#     random_state=42
# )

# pipeline = Pipeline([
#     ("preprocessor", clone(data.preprocessor)),
#     ("classifier", RandomForestClassifier(
#         criterion="gini",
#         random_state=42,
#         n_jobs=2
#     ))
# ])

# param_grid = {
#     "classifier__n_estimators": [100, 200],
#     "classifier__max_depth": [12, 20, None],
#     "classifier__min_samples_leaf": [1, 2]
# }

# grid_search_rf = GridSearchCV(
#     estimator=pipeline,
#     param_grid=param_grid,
#     scoring="f1_macro",
#     cv=cv,
#     n_jobs=1,
#     verbose=1
# )

# grid_search_rf.fit(data.X_train, data.y_train)

# print("Best Parameters:")
# print(grid_search_rf.best_params_)

# print("Best CV Macro F1:")
# print(round(grid_search_rf.best_score_, 4))

# ======================
# Logistic Regression
# ======================

cv = StratifiedKFold(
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
    cv=cv,
    n_jobs=1,
    verbose=1
)

grid_search_lr.fit(data.X_train, data.y_train)

print("Best Parameters:")
print(grid_search_lr.best_params_)

print("Best CV Macro F1:")
print(round(grid_search_lr.best_score_, 4))