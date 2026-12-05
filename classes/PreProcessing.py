
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer


class PreProcessingModel:

    def __init__(self):

        # ==========================================
        # Load Dataset
        # ==========================================

        self.df = pd.read_csv("data/mental_health_risk_dataset.csv")

        print("Dataset Shape:", self.df.shape)

        # ==========================================
        # Separate Features and Target
        # ==========================================

        self.X = self.df.drop("mental_health_risk", axis=1)
        self.y = self.df["mental_health_risk"]

        self.target_names = {
            0: "Low Risk",
            1: "Moderate Risk",
            2: "High Risk"
        }

        # ==========================================
        # Identify Categorical Columns
        # ==========================================

        self.categorical_columns = [
            "gender",
            "marital_status",
            "employment_status"
        ]

        self.ordinal_columns = ["education_level"]

        self.numeric_columns = [
            col for col in self.X.columns
            if col not in self.categorical_columns + self.ordinal_columns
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

        self.preprocessor = ColumnTransformer([
            ("numeric", numeric_pipeline, self.numeric_columns),
            ("categorical", categorical_pipeline, self.categorical_columns),
            ("education", education_pipeline, self.ordinal_columns)
        ])

        # ==========================================
        # Train Test Split
        # ==========================================

        (
            self.X_train,
            self.X_test,
            self.y_train,
            self.y_test
        ) = train_test_split(
            self.X,
            self.y,
            test_size=0.30,
            random_state=42,
            stratify=self.y
        )

        print("\nTraining Samples:", len(self.X_train))
        print("Testing Samples:", len(self.X_test))
