from pathlib import Path
import joblib
import traceback

BASE = Path(__file__).resolve().parent
MODEL_DIR = BASE / '..' / 'ai_models'
MODEL_DIR = MODEL_DIR.resolve()


def _load(path):
    try:
        return joblib.load(path)
    except Exception:
        return None


def load_crop_model():
    p = MODEL_DIR / 'crop_model.pkl'
    return _load(p)


def predict_crop(features: dict):
    """features: {'rainfall':..,'temperature':..,'soil_ph':..}
    Returns label string or None
    """
    mdl = load_crop_model()
    if not mdl:
        return None
    try:
        model = mdl.get('model') if isinstance(mdl, dict) and 'model' in mdl else mdl
        le = mdl.get('le') if isinstance(mdl, dict) and 'le' in mdl else None
        X = [[features.get('rainfall', 0), features.get('temperature', 0), features.get('soil_ph', 6.5)]]
        pred = model.predict(X)[0]
        if le is not None:
            return le.inverse_transform([pred])[0]
        return str(pred)
    except Exception:
        traceback.print_exc()
        return None


def load_fertilizer_model():
    p = MODEL_DIR / 'fertilizer_model.pkl'
    return _load(p)


def predict_fertilizer(npk: dict):
    """npk: {'nitrogen':..,'phosphorus':..,'potassium':..}
    Returns model output or None
    """
    mdl = load_fertilizer_model()
    if not mdl:
        return None
    try:
        model = mdl
        X = [[npk.get('nitrogen', 0), npk.get('phosphorus', 0), npk.get('potassium', 0)]]
        pred = model.predict(X)[0]
        return int(pred)
    except Exception:
        traceback.print_exc()
        return None
