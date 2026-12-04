from classes.PreProcessing import PreProcessingModel
from classes.DecisionTree import DecisionTreeModel
from classes.RandomForest import RandomForestModel
from classes.LogisticRegression import LogisticRegressionModel
from classes.KNN import KNNModel
from classes.VotingClassifier import VotingClassifierModel

from sklearn.model_selection import cross_validate, StratifiedKFold
import numpy as np

data = PreProcessingModel()

print("=====================")

while True:
    
    operation = input("Select a model: 1.DecisionTree 2.RandomForest 3.LogisticRegression 4.KNN 5.HardVoting 6.SoftVoting 0.exit: ")
    
    try:
        if int(operation) == 1:
            dc_model = DecisionTreeModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/DecisionTree",
                criterion="entropy",
                random_state=42,
            )

            dc_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )
            

        elif int(operation) == 2:
            rf_model = RandomForestModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/RandomForest",
                n_estimators=300,
                criterion="gini",
                random_state=42,
                n_jobs=-1
            )

            rf_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )
            
        elif int(operation) == 3:
            lr_model = LogisticRegressionModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/LogisticRegression",
                C = 0.1,
                solver = 'lbfgs',
                random_state=42,
            )

            lr_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )
            
        elif int(operation) == 4:
            knn_model = KNNModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/KNN",
                n_neighbors = 9,
            )

            knn_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )
            
        
        elif int(operation) == 5:

            voting_model = VotingClassifierModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/HardVoting",
                voting="hard"
            )

            voting_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )

        elif int(operation) == 6:

            voting_model = VotingClassifierModel(
                preprocessor=data.preprocessor,
                target_names=data.target_names,
                output_dir="outputs/SoftVoting",
                voting="soft"
            )
            
            cv = StratifiedKFold(
                n_splits=5,
                shuffle=True,
                random_state=42
            )

            cv_results = cross_validate(
                estimator=voting_model.model,
                X=data.X_train,
                y=data.y_train,
                cv=cv,
                scoring={
                    "accuracy": "accuracy",
                    "f1_macro": "f1_macro"
                },
                n_jobs=-1,
                return_train_score=True
            )

            print("\nSoft Voting Cross Validation")
            print("-" * 40)

            print(
                f"Accuracy: {cv_results['test_accuracy'].mean():.4f}"
                f" +/- {cv_results['test_accuracy'].std():.4f}"
            )

            print(
                f"Macro F1: {cv_results['test_f1_macro'].mean():.4f}"
                f" +/- {cv_results['test_f1_macro'].std():.4f}"
            )

            print(
                f"Train Accuracy: {cv_results['train_accuracy'].mean():.4f}"
            )

            voting_model.run(
                data.X_train,
                data.y_train,
                data.X_test,
                data.y_test
            )


        elif int(operation) == 0:
            print("Goodbye!")
            break
        
        else:
            print("Enter a valid option!")
            continue
        
    except Exception as e:
        print(f"{e}, Enter a valid option!")
        continue

    print("\n================================")
    print("ALL TASKS COMPLETED!")
    print("================================")
    break

