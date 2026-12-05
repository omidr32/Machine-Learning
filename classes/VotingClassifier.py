import os
import joblib

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


class VotingClassifierModel:

    def __init__(
        self,
        preprocessor,
        target_names,
        output_dir="outputs/VotingClassifier",
        voting="hard"
    ):

        self.target_names = target_names
        self.output_dir = output_dir

        os.makedirs(self.output_dir, exist_ok=True)

        estimators = [
            ("decision_tree", Pipeline([
                ("preprocessor", clone(preprocessor)),
                ("classifier", DecisionTreeClassifier(
                    criterion="entropy",
                    max_depth=12,
                    min_samples_split=5,
                    min_samples_leaf=2,
                    random_state=42
                ))
            ])),

            ("random_forest", Pipeline([
                ("preprocessor", clone(preprocessor)),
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
                ("preprocessor", clone(preprocessor)),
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

        self.model = VotingClassifier(
            estimators=estimators,
            voting=voting,
            weights=[2, 2, 1] if voting == "soft" else None,
            n_jobs=1
        )
        
    def train(self, X_train, y_train):

        self.model.fit(X_train, y_train)

        print("\nVoting Classifier Training Completed!")

    def evaluate(self, X_test, y_test):

        y_pred = self.model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)

        macro_f1 = f1_score(
            y_test,
            y_pred,
            average="macro"
        )

        print("\n================================")
        print("VOTING CLASSIFIER RESULTS")
        print("================================")

        print(f"Accuracy: {accuracy * 100:.2f}%")
        print(f"Macro F1: {macro_f1:.4f}")

        print("\nClassification Report:")

        print(classification_report(
            y_test,
            y_pred,
            target_names=[
                self.target_names[i]
                for i in sorted(self.target_names)
            ],
            zero_division=0
        ))

        print("\nConfusion Matrix:")

        print(confusion_matrix(y_test, y_pred))

        return accuracy, macro_f1

    def save_model(self):

        path = os.path.join(
            self.output_dir,
            "voting_classifier.pkl"
        )

        joblib.dump(self.model, path)

        print("\nModel saved successfully!")

    def run(self, X_train, y_train, X_test, y_test):

        self.train(X_train, y_train)

        self.evaluate(X_test, y_test)

        self.save_model()
 