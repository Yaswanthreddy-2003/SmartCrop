from pathlib import Path
from PIL import Image
import numpy as np
import os
import importlib

BASE = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE / 'ai_models' / 'pest_model.h5'

# Cache the loaded model in module scope to avoid reloading on every request
_MODEL_CACHE = None


def _load_model_once():
    """Lazily import TensorFlow/Keras and load the model (cached).

    Returns the loaded model or None on any error or if the model file
    is not available.
    """
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    if not MODEL_PATH.exists():
        return None

    try:
        # Import tensorflow.keras lazily to avoid heavy imports during Django
        # startup or when management commands run.
        keras = importlib.import_module('tensorflow.keras')
        load_model = getattr(keras.models, 'load_model')
        _MODEL_CACHE = load_model(str(MODEL_PATH))
        return _MODEL_CACHE
    except Exception:
        # Any failure (missing package, incompatible binary, etc.) should
        # gracefully fall back to the heuristic below.
        _MODEL_CACHE = None
        return None


def predict_from_image(img_path: str) -> str:
    """Predict a pest label from an image file path.

    If the TF/Keras model cannot be loaded, fall back to a filename-based
    heuristic so the app remains usable for demo purposes.
    """
    model = _load_model_once()
    if model is None:
        # Fallback heuristic based on filename
        low = img_path.lower()
        if 'spot' in low:
            return 'Leaf Spot'
        if 'blight' in low:
            return 'Blight'
        return 'Healthy'

    # Basic preprocessing using Pillow and numpy (avoid importing TF image
    # helpers at module import time).
    try:
        img = Image.open(img_path).convert('RGB').resize((160, 160))
        x = np.array(img, dtype=np.float32) / 255.0
        x = np.expand_dims(x, axis=0)
        preds = model.predict(x)
        idx = int(np.argmax(preds, axis=1)[0])
        classes = ['Healthy', 'Leaf Spot', 'Blight']
        return classes[idx]
    except Exception:
        # If preprocessing or prediction fails, fall back to heuristic.
        low = img_path.lower()
        if 'spot' in low:
            return 'Leaf Spot'
        if 'blight' in low:
            return 'Blight'
        return 'Healthy'
