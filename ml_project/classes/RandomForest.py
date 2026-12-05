
import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)


class RandomForestModel:

    def __init__(
        self,
        preprocessor,
        target_names,
        output_dir="outputs/RandomForest",
        n_estimators=300,
        criterion="entropy",
        random_state=42,
        n_jobs=-1,
    ):
        self.preprocessor = preprocessor
        self.target_names = target_names
        self.output_dir = output_dir

        self.model = Pipeline([
            ("preprocessor", clone(preprocessor)),
            ("classifier", RandomForestClassifier(
                n_estimators=n_estimators,
                criterion=criterion,
                random_state=random_state,
                n_jobs=n_jobs,
            )),
        ])

        self.metrics = None
        self.y_pred = None

        os.makedirs(self.output_dir, exist_ok=True)
        print("Output directory:", os.path.abspath(self.output_dir))

    # -------------------------------
    # Training
    # -------------------------------

    def train(self, X_train, y_train):
        self.model.fit(X_train, y_train)

        print("Random Forest training completed!")

        return self

    # -------------------------------
    # Prediction
    # -------------------------------

    def predict(self, X_test):
        self.y_pred = self.model.predict(X_test)

        return self.y_pred

    # -------------------------------
    # Evaluation
    # -------------------------------

    def evaluate(self, y_test, y_pred=None):

        if y_pred is None:
            y_pred = self.y_pred

        if y_pred is None:
            raise ValueError("Call predict() before evaluate().")

        self.metrics = {
            "Accuracy": accuracy_score(y_test, y_pred),
            "Precision": precision_score(
                y_test, y_pred, average="macro", zero_division=0
            ),
            "Recall": recall_score(
                y_test, y_pred, average="macro", zero_division=0
            ),
            "F1 Score": f1_score(
                y_test, y_pred, average="macro", zero_division=0
            ),
        }

        print("\n========== RANDOM FOREST EVALUATION ==========")

        for metric_name, value in self.metrics.items():
            print(f"{metric_name:10}: {value * 100:.2f}%")

        print("\nClassification Report:")

        print(classification_report(
            y_test,
            y_pred,
            labels=list(self.target_names.keys()),
            target_names=list(self.target_names.values()),
            zero_division=0,
        ))

        return self.metrics

    # -------------------------------
    # Confusion Matrix
    # -------------------------------

    def save_confusion_matrix(self, y_test, y_pred=None):

        if y_pred is None:
            y_pred = self.y_pred

        if y_pred is None:
            raise ValueError("Call predict() first.")

        cm = confusion_matrix(
            y_test,
            y_pred,
            labels=list(self.target_names.keys()),
        )

        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=list(self.target_names.values()),
        )

        disp.plot(cmap="Greens")

        plt.title("Random Forest Confusion Matrix")
        plt.tight_layout()

        plt.savefig(
            os.path.join(
                self.output_dir,
                "random_forest_confusion_matrix.png"
            ),
            dpi=300,
            bbox_inches="tight",
        )

        plt.show()
        plt.close()

    # -------------------------------
    # Feature Importance
    # -------------------------------

    def save_feature_importance(self, top_n=15):

        classifier = self.model.named_steps["classifier"]

        feature_names = (
            self.model.named_steps["preprocessor"]
            .get_feature_names_out()
        )

        importance = pd.DataFrame({
            "Feature": feature_names,
            "Importance": classifier.feature_importances_,
        }).sort_values(
            "Importance",
            ascending=False
        )

        print(f"\nTop {top_n} Random Forest Important Features:")

        print(importance.head(top_n).to_string(index=False))

        importance.to_csv(
            os.path.join(
                self.output_dir,
                "random_forest_feature_importance.csv"
            ),
            index=False,
        )

        top_features = importance.head(top_n).sort_values(
            "Importance",
            ascending=True
        )

        plt.figure(figsize=(12, 8))

        plt.barh(
            top_features["Feature"],
            top_features["Importance"]
        )

        plt.xlabel("Importance")
        plt.ylabel("Feature")
        plt.title("Random Forest Feature Importance")

        plt.tight_layout()

        plt.savefig(
            os.path.join(
                self.output_dir,
                "random_forest_feature_importance.png"
            ),
            dpi=300,
            bbox_inches="tight",
        )

        plt.show()
        plt.close()

        return importance

    # -------------------------------
    # Save Predictions
    # -------------------------------

    def save_predictions(self, X_test, y_test, y_pred):

        predictions = pd.DataFrame({
            "Actual": y_test,
            "Predicted": y_pred,
            "Actual_Label": y_test.map(self.target_names),
            "Predicted_Label": pd.Series(
                y_pred,
                index=y_test.index
            ).map(self.target_names),
        }, index=y_test.index)

        predictions.to_csv(
            os.path.join(
                self.output_dir,
                "random_forest_predictions.csv"
            ),
            index=True,
        )

        print("\nPredictions saved successfully!")

    # -------------------------------
    # Save Model
    # -------------------------------

    def save_model(self):

        model_path = os.path.join(
            self.output_dir,
            "random_forest_model.pkl"
        )

        joblib.dump(self.model, model_path)

        print(f"\nModel saved: {model_path}")

    # -------------------------------
    # Save Metrics
    # -------------------------------

    def save_metrics(self):

        if self.metrics is None:
            raise ValueError("Evaluate the model before saving metrics.")

        metrics_df = pd.DataFrame(
            [self.metrics]
        )

        metrics_df.to_csv(
            os.path.join(
                self.output_dir,
                "random_forest_metrics.csv"
            ),
            index=False,
        )

        print("\nMetrics saved successfully!")

    # -------------------------------
    # Run All Tasks
    # -------------------------------

    def run(self, X_train, y_train, X_test, y_test):

        self.train(X_train, y_train)

        y_pred = self.predict(X_test)

        self.evaluate(y_test, y_pred)

        self.save_confusion_matrix(y_test, y_pred)

        self.save_feature_importance()

        self.save_predictions(X_test, y_test, y_pred)

        self.save_model()

        self.save_metrics()

        print("\nAll Random Forest tasks completed!")

        return self.metrics
