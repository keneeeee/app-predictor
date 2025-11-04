
DEMA Predictor - Proyecto final (FULL)

Contenido:
- app.py: Flask app with UI and API endpoints
- model/: model.pkl and metrics.json
- templates/: Bootstrap UI and API docs
- static/: CSS and assets
- requirements.txt, Procfile, Dockerfile, GitHub Actions workflow

How to run locally:
1. python3 -m venv venv
2. source venv/bin/activate
3. pip install -r requirements.txt
4. python app.py
5. Open http://127.0.0.1:5000

API:
- POST /api/predict
  - body: JSON object with feature names exactly as in the form
  - response: { "prediction": int, "probs": [..] }
- POST /api/batch
  - multipart file 'file' CSV or JSON list
  - response: predictions and optional metrics if 'diagnosis' included

Deployment:
- Docker: docker build -t dema . && docker run -p 5000:5000 dema
- Heroku/Render: push repo, use Procfile

Notes:
- GridSearchCV used to pick hyperparameters (small grid for speed).
- SMOTE applied if 'imblearn' available at runtime; requirements include imblearn.
- Model metrics available at model/metrics.json

Tested dataset: included sample_original_dataset.csv
