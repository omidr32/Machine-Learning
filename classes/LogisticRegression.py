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
        
        
        
        
        
        
    def run(self, X_train, y_train, X_test, y_test):
            
        self.train(X_train, y_train)
        