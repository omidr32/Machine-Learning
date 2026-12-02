from classes.PreProcessing import PreProcessingModel
from classes.DecisionTree import DecisionTreeModel
from classes.RandomForestModel import RandomForestModel

data = PreProcessingModel()

print("=====================")

while True:
    
    operation = input("Select a model: 1.DecisionTree 2.RandomForest 0.exit: ")
    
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

