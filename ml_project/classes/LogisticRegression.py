import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)
from sklearn.preprocessing import StandardScaler

class LogisticRegressionModel:
    
    def __init__(
        self, 
        preprocessor, 
        target_names, 
        output_dir="outputs/LogisticRegression", 
        C = 1,
        solver = 'lbfgs',
        random_state=42,
    ):
        self.preprocessor = preprocessor
        self.target_names = target_names
        self.output_dir = output_dir
                
        self.model = Pipeline([
            ("preprocessor", clone(preprocessor)),
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                C = C,
                solver = solver,
                random_state=random_state,
                max_iter = 25000
            )),
        ])
        
        self.metrics = None
        self.y_pred = None

        os.makedirs(self.output_dir, exist_ok=True)
        print("Output directory:", os.path.abspath(self.output_dir))
        
    def train(self, X_train, y_train):
    
        self.model.fit(X_train, y_train)
        print("\nModel Training Completed!")
        
        
    def predict(self, X_test):
        
        self.y_pred = self.model.predict(X_test)
        return self.y_pred
    
    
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

        print("\n================================")
        print("MODEL EVALUATION")
        print("================================")

        for metric_name, value in self.metrics.items():
            print(f"{metric_name:10}: {value * 100:.2f}%")

        print("\nClassification Report:")

        print(classification_report(
            y_test,
            y_pred,
            target_names=list(self.target_names.values()),
            zero_division=0
        ))
        
        return self.metrics
    
    
    def save_confusion_matrix(self, y_test, y_pred):
    
        cm = confusion_matrix(y_test, y_pred)

        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=list(self.target_names.values()),
        )

        disp.plot(cmap="Reds")

        plt.title("Logistic Regression Confusion Matrix")
        plt.tight_layout()

        plt.savefig(
            os.path.join(
                self.output_dir,
                "logistic_regression_confusion_matrix.png"
            ),
            dpi=300,
            bbox_inches="tight",
        )
        
        plt.show()
        plt.close()
    
    
    def save_predictions (self, X_test, y_test, y_pred):
        results = X_test.copy()

        results["Actual"] = y_test
        results["Predicted"] = y_pred

        results["Actual_Label"] = results["Actual"].map(self.target_names)
        results["Predicted_Label"] = results["Predicted"].map(self.target_names)

        results.to_csv(
            os.path.join(
                self.output_dir,
                "logistic_regression_predictions.csv"
            ),
            index=False
        )

        print("\nPredictions saved successfully!")
        
        
    def save_model(self):
        joblib.dump(
            self.model,
            os.path.join(
                self.output_dir,
                "logistic_regression_model.pkl"
            )
        )
        
        print(f"\nModel saved: {self.output_dir}")


    def save_metrics(self):
        if self.metrics is None:
            raise ValueError("Evaluate the model before saving metrics.")

        metrics_df = pd.DataFrame(
            [self.metrics]
        )

        metrics_df.to_csv(
            os.path.join(
                self.output_dir,
                "logistic_regression_metrics.csv"
            ),
            index=False,
        )

        print("\nMetrics saved successfully!") 
        
        
    def run(self, X_train, y_train, X_test, y_test):
            
        self.train(X_train, y_train)
        
        y_pred = self.predict(X_test)
        
        self.evaluate(y_test, y_pred)
        
        self.save_confusion_matrix(y_test, y_pred)
        
        self.save_predictions(X_test, y_test, y_pred)
        
        self.save_model()
        
        self.save_metrics()