import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)


class DecisionTreeModel:

    def __init__(
        self, 
        preprocessor, 
        target_names, 
        output_dir="outputs/DecisionTree", 
        criterion="entropy", 
        random_state=42,
    ):
        
        self.preprocessor = preprocessor
        self.target_names = target_names
        self.output_dir = output_dir
                
        self.model = Pipeline([
            ("preprocessor", clone(preprocessor)),
            ("classifier", DecisionTreeClassifier(
                criterion=criterion,
                random_state=random_state,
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

        # # ==========================================
        # # Confusion Matrix
        # # ==========================================
    def save_confusion_matrix(self, y_test, y_pred):

        cm = confusion_matrix(y_test, y_pred)

        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=list(self.target_names.values()),
        )

        disp.plot(cmap="Blues")

        plt.title("Decision Tree Confusion Matrix")
        plt.tight_layout()

        plt.savefig(
            os.path.join(
                self.output_dir,
                "decision_tree_confusion_matrix.png"
            ),
            dpi=300,
            bbox_inches="tight",
        )
        
        plt.show()
        plt.close()
        

        # # ==========================================
        # # Feature Importance
        # # ==========================================

    def save_feature_importance(self, top_n=15):
        
        classifier = self.model.named_steps["classifier"]

        feature_names = (
            self.model.named_steps["preprocessor"]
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

        print(f"\nTop {top_n} Important Features:")
        print(importance.head(top_n).to_string(index=False))

        importance.to_csv(
            os.path.join(
                self.output_dir,
                "decision_tree_feature_importance.csv"
            ),
            index=False,
        )

        importance.head(15).sort_values(
            by="Importance"
        ).plot(
            x="Feature",
            y="Importance",
            kind="barh",
            legend=False,
            figsize=(10, 7)
        )

        plt.title("Feature Importance - Decision Tree")
        
        plt.tight_layout()

        plt.savefig(
            os.path.join(
                self.output_dir,
                "decision_tree_feature_importance.png"
            ),
            dpi=300,
            bbox_inches="tight",
        )
        plt.show()
        
        return importance

        # # ==========================================
        # # Decision Tree Visualization
        # # ==========================================
    def visualization (self):
        classifier = self.model.named_steps["classifier"]

        feature_names = (
            self.model.named_steps["preprocessor"]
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
            os.path.join(
                self.output_dir,
                "decision_tree_visualization.png"
            ),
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

        # # ==========================================
        # # Save Test Predictions
        # # ==========================================
    def save_predictions (self, X_test, y_test, y_pred):
        results = X_test.copy()

        results["Actual"] = y_test
        results["Predicted"] = y_pred

        results["Actual_Label"] = results["Actual"].map(self.target_names)
        results["Predicted_Label"] = results["Predicted"].map(self.target_names)

        results.to_csv(
            os.path.join(
                self.output_dir,
                "decision_tree_predictions.csv"
            ),
            index=False
        )

        print("\nPredictions saved successfully!")
        
        # # ==========================================
        # # Save Model
        # # ==========================================

    def save_model(self):
        joblib.dump(
            self.model,
            os.path.join(
                self.output_dir,
                "decision_tree_model.pkl"
            )
        )
        
        print(f"\nModel saved: {self.output_dir}")

        # # ==========================================
        # # Save Metrics
        # # ==========================================

    def save_metrics(self):
        if self.metrics is None:
            raise ValueError("Evaluate the model before saving metrics.")

        metrics_df = pd.DataFrame(
            [self.metrics]
        )

        metrics_df.to_csv(
            os.path.join(
                self.output_dir,
                "decision_tree_metrics.csv"
            ),
            index=False,
        )

        print("\nMetrics saved successfully!")


    def run(self, X_train, y_train, X_test, y_test):
        
        self.train(X_train, y_train)
        
        y_pred = self.predict(X_test)
        
        self.evaluate(y_test, y_pred)
        
        self.visualization()
        
        self.save_confusion_matrix(y_test, y_pred)
            
        self.save_feature_importance()
        
        self.save_predictions(X_test, y_test, y_pred)
        
        self.save_model()
        
        self.save_metrics()
        