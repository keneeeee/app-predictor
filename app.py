from flask import Flask, request, render_template, redirect, url_for, flash, jsonify, send_file
import pickle, pandas as pd, json, os
from werkzeug.utils import secure_filename
from flask_cors import CORS

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)
app.secret_key = os.environ.get('FLASK_SECRET','prod-secret')
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'model.pkl')
model = pickle.load(open(MODEL_PATH, 'rb'))
COLUMNS = json.load(open(os.path.join(os.path.dirname(__file__),'model','metrics.json'))) 
# store columns separately at runtime
try:
    # infer columns from model (if pipeline steps preserve feature names)
    import numpy as np
    cols = ["male", "female", "age", "urban_origin", "rural_origin", "homemaker", "student", "professional", "merchant", "agriculture_livestock", "various_jobs", "unemployed", "hospitalization_days", "body_temperature", "fever", "headache", "dizziness", "loss_of_appetite", "weakness", "myalgias", "arthralgias", "eye_pain", "hemorrhages", "vomiting", "abdominal_pain", "chills", "hemoptysis", "edema", "jaundice", "bruises", "petechiae", "rash", "diarrhea", "respiratory_difficulty", "itching", "hematocrit", "hemoglobin", "red_blood_cells", "white_blood_cells", "neutrophils", "eosinophils", "basophils", "monocytes", "lymphocytes", "platelets", "AST (SGOT)", "ALT (SGPT)", "ALP (alkaline_phosphatase)", "total_bilirubin", "direct_bilirubin", "indirect_bilirubin", "total_proteins", "albumin", "creatinine", "urea"]
except Exception:
    cols = []

@app.route('/')
def index():
    return render_template('index.html', columns=cols)

@app.route('/predict', methods=['POST'])
def predict():
    data = {}
    for c in cols:
        val = request.form.get(c, '')
        if val == '':
            val = 0
        data[c] = float(val)
    df = pd.DataFrame([data])
    pred = int(model.predict(df)[0])
    probs = model.predict_proba(df)[0].tolist()
    return render_template('result.html', prediction=pred, probs=probs)

@app.route('/batch', methods=['GET','POST'])
def batch():
    if request.method == 'GET':
        return render_template('batch.html')
    f = request.files.get('file')
    if not f:
        flash('No file uploaded'); return redirect(url_for('batch'))
    df = pd.read_csv(f)
    missing = set(cols) - set(df.columns)
    if missing:
        flash(f'Missing columns: {sorted(list(missing))}'); return redirect(url_for('batch'))
    X = df[cols]
    preds = model.predict(X)
    probs = model.predict_proba(X)
    df['prediction'] = preds
    out_csv = df.to_csv(index=False)
    metrics = None
    if 'diagnosis' in df.columns:
        from sklearn.metrics import classification_report, confusion_matrix
        metrics = {
            'report': classification_report(df['diagnosis'], preds, digits=4, output_dict=True),
            'confusion_matrix': classification_matrix := classification_matrix if False else confusion_matrix(df['diagnosis'], preds).tolist()
        }
    return render_template('batch_result.html', csv=out_csv, metrics=metrics)

# Simple API
@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json()
    if not data:
        return jsonify({'error':'No JSON body'}), 400
    if isinstance(data, dict):
        row = {c: float(data.get(c,0)) for c in cols}
        df = pd.DataFrame([row])
        pred = int(model.predict(df)[0])
        probs = model.predict_proba(df)[0].tolist()
        return jsonify({'prediction': pred, 'probs': probs})
    else:
        df = pd.DataFrame(data)
        missing = set(cols) - set(df.columns)
        if missing:
            return jsonify({'error':'missing columns', 'missing': list(missing)}), 400
        preds = model.predict(df[cols])
        return jsonify({'predictions': preds.tolist()})

@app.route('/api/batch', methods=['POST'])
def api_batch():
    if 'file' in request.files:
        df = pd.read_csv(request.files['file'])
    else:
        data = request.get_json()
        df = pd.DataFrame(data)
    missing = set(cols) - set(df.columns)
    if missing:
        return jsonify({'error':'missing columns', 'missing': list(missing)}), 400
    preds = model.predict(df[cols])
    res = {'predictions': preds.tolist()}
    if 'diagnosis' in df.columns:
        from sklearn.metrics import classification_report, confusion_matrix
        res['metrics'] = {
            'report': classification_report(df['diagnosis'], preds, digits=4, output_dict=True),
            'confusion_matrix': confusion_matrix(df['diagnosis'], preds).tolist()
        }
    return jsonify(res)

@app.route('/health')
def health():
    return jsonify({'status':'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
