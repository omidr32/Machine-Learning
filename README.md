# MindScope — Mental Health Risk Classification Demo

A university machine-learning project that demonstrates how a trained **Soft Voting ensemble** can classify records into the three target categories available in the source dataset: **Low Risk**, **Moderate Risk**, and **High Risk**.

The project combines a Laravel web application with a FastAPI inference service and the original scikit-learn training code. The web interface guides a visitor through a 24-field questionnaire and displays the model output alongside the class distribution in the dataset.

> **Important:** MindScope is an educational software demonstration, not a medical product. It does not diagnose, screen for, or assess mental health conditions, and it must not be used to make healthcare decisions. The class names are labels from the supplied dataset. Model scores are not clinical probabilities or medical confidence estimates.

## Highlights

- A clean, responsive, Persian-language questionnaire and results interface.
- 24 input fields, presented in the same order as the dataset features.
- Human-readable guidance for each questionnaire section and question.
- Categorical choices and numeric constraints derived from the CSV dataset.
- A FastAPI service that validates submitted answers and runs the Soft Voting model.
- An ensemble consisting of Decision Tree, Random Forest, and Logistic Regression.
- Soft Voting weights: **[2, 2, 1]** respectively.
- Results include the predicted dataset class, model output scores for all three classes, and the overall class frequencies in the dataset.
- No account, login, or database is required. Submitted answers are not stored in an application database.
- Local CSS and JavaScript assets; no CDN is required.

## Architecture

```text
MindScope/
├── ai_service/                 # FastAPI inference API
│   ├── app/
│   │   ├── config.py            # Dataset, model, and class configuration
│   │   ├── main.py              # API endpoints and request validation
│   │   ├── modeling.py          # Model loading, training, and prediction
│   │   └── questions.py         # Dataset-driven questionnaire metadata
│   ├── models/                  # Generated model artifact
│   ├── requirements.txt
│   └── train_model.py
│
├── laravel/                    # Laravel 12 web application
│   ├── app/Http/Controllers/
│   ├── resources/views/
│   ├── public/css/
│   ├── public/js/
│   └── routes/
│
├── ml_project/                 # Original machine-learning project
│   ├── classes/
│   ├── data/mental_health_risk_dataset.csv
│   └── optimization_results/
│
└── README.md
```

### Request flow

1. The visitor opens the Laravel home page and starts the questionnaire.
2. Laravel requests the questionnaire schema from FastAPI (`GET /api/questions`).
3. The visitor completes the 24 fields. The available choices and numeric constraints are based on the CSV schema and observed values.
4. Laravel sends the answers to FastAPI (`POST /api/predict`).
5. FastAPI validates the fields and passes the input through the saved Soft Voting pipeline.
6. Laravel renders the predicted dataset class, the three model output scores, and the dataset-wide class-frequency chart.

## Technology Stack

| Component | Technology |
|---|---|
| Web application | Laravel 12, PHP 8.2+ |
| API | FastAPI, Uvicorn, Pydantic |
| Machine learning | Python, pandas, scikit-learn, joblib |
| Front end | Blade, CSS, JavaScript |
| Dataset | CSV, 25,000 rows and 24 input features plus target |

## Requirements

- Python 3.10 or later (Python 3.12 is recommended)
- PHP 8.2 or later
- Composer 2
- A modern web browser

The PHP installation must include the extensions required by Laravel and Composer. On Windows, make sure the PHP executable used by Composer is the same PHP installation whose extensions you have enabled.

## Installation and Setup

Run the API and Laravel application in **two separate terminals**.

### 1. Set up the FastAPI service

From the project root, open PowerShell:

```powershell
cd ai_service
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks the virtual-environment activation script, allow it for the current terminal session only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Train the model and start the API:

```powershell
python train_model.py
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

On the first run, the service trains the Soft Voting model using the training partition defined by the existing preprocessing code and saves the artifact to:

```text
ai_service/models/soft_voting_model.joblib
```

On subsequent starts, the saved artifact is reused. If the dataset, preprocessing logic, or model implementation changes, remove the old artifact and run `python train_model.py` again.

### 2. Set up the Laravel application

Open a second PowerShell terminal from the project root:

```powershell
cd laravel
composer install
Copy-Item .env.example .env
php artisan key:generate
php artisan serve --host 127.0.0.1 --port 8000
```

The default API address in `.env.example` is:

```env
AI_SERVICE_URL=http://127.0.0.1:8001
```

If FastAPI runs on a different host or port, update `AI_SERVICE_URL` accordingly.

Open the application in your browser:

**http://127.0.0.1:8000**

## API Reference

Interactive API documentation is available at `http://127.0.0.1:8001/docs` while the FastAPI service is running.

### `GET /api/health`

Returns service status, model readiness, dataset size, and feature count.

### `GET /api/questions`

Returns the questionnaire fields, display metadata, categorical options, and numeric constraints derived from the dataset.

### `POST /api/predict`

Accepts an `answers` object containing all 24 feature values. The API rejects missing fields, unknown fields, invalid categorical values, and numeric values outside the dataset-supported range.

Example request structure (illustrative values only):

```json
{
  "answers": {
    "age": 28,
    "gender": "Female",
    "marital_status": "Single",
    "education_level": "Bachelor",
    "employment_status": "Employed"
  }
}
```

The actual request must include **all 24 features**. Use `GET /api/questions` as the source of truth for the current fields and accepted values.

The response contains:

- `prediction`: the predicted dataset class.
- `probabilities`: the model's output score for each class.
- `class_distribution`: each class's count and relative frequency in the full dataset.
- `model`: the ensemble name and voting weights.
- `disclaimer`: a usage limitation notice.

The values in `probabilities` are outputs of the model's `predict_proba` method. They should not be interpreted as calibrated clinical probabilities or as a measure of medical certainty.

## Understanding the Result Charts

The results page presents two different views. They answer different questions and should not be confused:

1. **Model output scores:** show the relative output returned by the Soft Voting classifier for the submitted answers. They refer only to the current questionnaire submission.
2. **Dataset class frequency:** shows how often Low Risk, Moderate Risk, and High Risk occur in the complete CSV dataset. It describes the dataset composition, not the visitor's personal result and not the model's prediction.

## Machine-Learning Notes

The web service reuses the project's existing preprocessing and Soft Voting implementation. The ensemble contains:

| Estimator | Voting weight |
|---|---:|
| Decision Tree | 2 |
| Random Forest | 2 |
| Logistic Regression | 1 |

The preprocessing pipeline is kept with the estimators so that the same transformations are applied during inference. The model is fitted using the training partition produced by the project's preprocessing code; the test partition is not used to fit the service model.

Previously recorded optimization results are retained under `ml_project/optimization_results/`. They document earlier experiments and should not automatically be treated as the evaluation results of every newly trained model artifact.

## Dataset

The project uses `ml_project/data/mental_health_risk_dataset.csv`, containing 25,000 records, 24 input features, and the `mental_health_risk` target column.

The target categories are encoded as:

| Target value | Dataset label |
|---:|---|
| 0 | Low Risk |
| 1 | Moderate Risk |
| 2 | High Risk |

The dataset's label-generation process and representativeness may be limited or unclear. High performance on this dataset does not establish that the model will perform similarly on independent, real-world, or clinical data.

## Privacy and Responsible Use

- The application does not require user accounts or a database.
- Questionnaire answers are sent to the local FastAPI service to obtain a prediction and are not persisted in an application database by this project.
- Do not enter identifiable or sensitive personal information belonging to another person.
- Use synthetic or otherwise appropriately authorized data for demonstrations and testing.
- Do not use the output to diagnose, screen, rank, or make decisions about people.

## Troubleshooting

| Problem | Suggested action |
|---|---|
| PowerShell cannot activate `.venv` | Run the session-scoped `Set-ExecutionPolicy` command shown above, then activate again. |
| FastAPI is unavailable from Laravel | Confirm the API terminal is running on port `8001` and check `AI_SERVICE_URL` in Laravel's `.env`. |
| Model artifact is missing | From `ai_service`, activate the virtual environment and run `python train_model.py`. |
| Model loading reports a scikit-learn version issue | Recreate the environment from `requirements.txt` and retrain the model in that environment. |
| Composer reports that ZIP support is missing | Enable PHP's `zip` extension in the `php.ini` used by Composer, or install an available ZIP extraction utility, then rerun `composer install`. |
| Port 8000 or 8001 is already in use | Start the affected service on another port and update `AI_SERVICE_URL` if the FastAPI port changes. |

## Project Scope

MindScope is intended for coursework, software engineering practice, and demonstrating an end-to-end machine-learning workflow: dataset-driven inputs, API validation, model inference, and result visualization. It is not intended for deployment as a real-world mental-health assessment system.

## License and Attribution

This repository is an academic demonstration. Check the original dataset page and its license/terms before redistributing the dataset or using it outside the scope permitted by its provider. Add any required dataset attribution and third-party notices before publishing the project.
