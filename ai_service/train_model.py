from app.modeling import get_model

if __name__ == "__main__":
    model = get_model(force_retrain=True)
    print("Soft Voting model trained and saved.")
    print("Classes:", list(model.classes_))
