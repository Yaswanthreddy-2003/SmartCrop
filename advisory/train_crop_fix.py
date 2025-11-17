from pathlib import Path
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

PROJECT_ROOT = Path.cwd()
DATA = PROJECT_ROOT / 'data'
MODELS = Path(__file__).resolve().parent / 'ai_models'
MODELS.mkdir(parents=True, exist_ok=True)

csv = DATA / 'crop_recommendation.csv'
if not csv.exists():
    print('Dataset missing at expected path:', csv)
else:
    df = pd.read_csv(csv)
    X = df[['rainfall', 'temperature', 'soil_ph']]
    y = df['crop']
    le = LabelEncoder()
    y_enc = le.fit_transform(y)
    clf = RandomForestClassifier(n_estimators=10, random_state=42)
    clf.fit(X, y_enc)
    joblib.dump({'model': clf, 'le': le}, MODELS / 'crop_model.pkl')
    print('Saved crop_model.pkl to', MODELS / 'crop_model.pkl')
