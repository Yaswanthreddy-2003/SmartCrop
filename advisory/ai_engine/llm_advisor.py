import os
from pathlib import Path
import random
from django.conf import settings

# Lightweight offline LLM wrapper / fallback rules.
# Attempt to use gpt4all if available; otherwise use fallback rules.

BASE_DIR = Path(__file__).resolve().parent.parent


def _has_gpt4all():
    try:
        import gpt4all  # type: ignore
        # If a model path or name is configured, prefer that
        model_name = getattr(settings, 'GPT4ALL_MODEL_NAME', None)
        model_path = getattr(settings, 'GPT4ALL_MODEL_PATH', None)
        if model_path:
            return os.path.exists(model_path)
        if model_name:
            return True
        # If library present, we'll attempt to use default names
        return True
    except Exception:
        return False


def generate_crop_advice(context: dict) -> str:
    # Try LLM first
    prompt = f"Recommend crops for area {context.get('area')} ha, soil {context.get('soil_type')}, season {context.get('season')} in India."
    if _has_gpt4all():
        try:
            from gpt4all import GPT4All  # type: ignore
            model_name = getattr(settings, 'GPT4ALL_MODEL_NAME', 'ggml-gpt4all-j')
            model_path = getattr(settings, 'GPT4ALL_MODEL_PATH', None)
            if model_path and os.path.exists(model_path):
                g = GPT4All(model_path)
            else:
                g = GPT4All(model_name)
            resp = g.generate(prompt, max_tokens=200)
            return resp
        except Exception:
            pass
    # Fallback rule-based simple mapping
    soil = context.get('soil_type', 'loamy')
    season = context.get('season', 'kharif')
    if soil == 'sandy':
        crops = ['millet', 'groundnut']
    elif soil == 'clay':
        crops = ['rice', 'sugarcane']
    else:
        crops = ['wheat', 'maize', 'pulses']
    sample = f"Suggested crops: {', '.join(crops)}. For {season} consider proper planting dates and seed varieties."
    return sample


def generate_fertilizer_insights(npk: dict, crop: str, soil: str) -> str:
    prompt = f"Given NPK {npk} for crop {crop} on soil {soil}, recommend fertilizer strategy."
    if _has_gpt4all():
        try:
            from gpt4all import GPT4All  # type: ignore
            model_name = getattr(settings, 'GPT4ALL_MODEL_NAME', 'ggml-gpt4all-j')
            model_path = getattr(settings, 'GPT4ALL_MODEL_PATH', None)
            if model_path and os.path.exists(model_path):
                g = GPT4All(model_path)
            else:
                g = GPT4All(model_name)
            resp = g.generate(prompt, max_tokens=200)
            return resp
        except Exception:
            pass
    # Fallback: simple rules
    n = npk.get('nitrogen', 0)
    p = npk.get('phosphorus', 0)
    k = npk.get('potassium', 0)
    suggestions = []
    if n < 50:
        suggestions.append('Apply urea or organic compost to increase nitrogen')
    if p < 20:
        suggestions.append('Use DAP to increase phosphorus')
    if k < 20:
        suggestions.append('Apply muriate of potash for potassium')
    if not suggestions:
        suggestions.append('NPK levels appear adequate; monitor crop growth and soil tests')
    return '. '.join(suggestions)


def explain_pest_issue(pest_label: str) -> str:
    prompt = f"Explain the pest/disease {pest_label}, its signs, and remedial steps for farmers in simple Hindi and English."
    if _has_gpt4all():
        try:
            from gpt4all import GPT4All  # type: ignore
            model_name = getattr(settings, 'GPT4ALL_MODEL_NAME', 'ggml-gpt4all-j')
            model_path = getattr(settings, 'GPT4ALL_MODEL_PATH', None)
            if model_path and os.path.exists(model_path):
                g = GPT4All(model_path)
            else:
                g = GPT4All(model_name)
            resp = g.generate(prompt, max_tokens=300)
            return resp
        except Exception:
            pass
    # Simple fallback explanations
    examples = {
        'Healthy': 'Plant appears healthy. Continue regular care and monitoring.',
        'Leaf Spot': 'Leaf spot causes circular lesions. Remove affected leaves, improve air flow, and use fungicide if severe.',
        'Blight': 'Blight causes rapid tissue death. Remove infected plants, rotate crops, and treat with appropriate bactericide/fungicide.'
    }
    return examples.get(pest_label, f"{pest_label}: No automated explanation available. Monitor and consult extension services.")


def generate_weather_message(weather_data: dict) -> str:
    # weather_data expected: {'temp':..,'humidity':..,'rain':..}
    s = f"Temperature {weather_data.get('temp')}C, Humidity {weather_data.get('humidity')}%, Rain {weather_data.get('rain')}mm."
    if _has_gpt4all():
        try:
            from gpt4all import GPT4All  # type: ignore
            model_name = getattr(settings, 'GPT4ALL_MODEL_NAME', 'ggml-gpt4all-j')
            model_path = getattr(settings, 'GPT4ALL_MODEL_PATH', None)
            if model_path and os.path.exists(model_path):
                g = GPT4All(model_path)
            else:
                g = GPT4All(model_name)
            resp = g.generate('Provide farmer-friendly advice for this weather: ' + s, max_tokens=200)
            return resp
        except Exception:
            pass
    # fallback
    advice = []
    temp = weather_data.get('temp', 0)
    humidity = weather_data.get('humidity', 0)
    rain = weather_data.get('rain', 0)
    if rain and rain > 5:
        advice.append('Expect rain — delay pesticide sprays and ensure good drainage')
    if temp and temp > 35:
        advice.append('High temperature — irrigate in early morning or late evening')
    if humidity and humidity > 80:
        advice.append('High humidity — monitor for fungal disease')
    if not advice:
        advice.append('Weather looks stable — continue normal farm operations')
    return ' '.join(advice)
