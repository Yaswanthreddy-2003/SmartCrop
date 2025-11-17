# Project Notes — SmartCrop Advisory

This file documents the structure and behavior of the SmartCrop Advisory demo application. Use this as speaker notes, developer reference, or to prepare slides and demos.

## Overview

- **Purpose:** A Django demo app that provides agricultural advisory: crop recommendations, fertilizer suggestions, pest detection from leaf images, and weather-based advice. It combines small ML models, a Keras image classifier (optionally), and a lightweight LLM wrapper for human-friendly explanations.
- **Location:** application code in `advisory/`; AI helpers in `advisory/ai_engine/`; image model in `advisory/ai_models/`; templates in `templates/`.

## High-level Flow

- User interacts with web UI (templates). Views in `advisory/views.py` handle requests.
- Views gather inputs (forms, uploaded images), call AI helpers (predictors, pest detection, LLM), and render templates with results.
- Models (pickles/.pkl and Keras .h5) are loaded lazily where needed; when missing, modules return safe fallbacks so the app remains demo-friendly.

## Django Models

- `advisory/models.py`
  - `Contact`:
    - `name` (CharField), `email` (EmailField), `message` (TextField), `created_at` (DateTimeField, auto_now_add=True)
    - Used to store demo contact messages and shown on the dashboard/admin pages.

## Views — `advisory/views.py` (function-by-function)

- `home(request)` — renders `home.html`.

- `dashboard(request)` — gathers recent `Contact` rows, curated sample images from `MEDIA_ROOT/uploads`, and checks for the existence of model files (`crop_model.pkl`, `fertilizer_model.pkl`, `pest_model.h5`). Renders `dashboard.html`.

- `admin_stats(request)` [staff only] — shows counts, model availability, and sample ML probe outputs by calling:

  - `predictors.predict_crop({'rainfall':250,'temperature':24,'soil_ph':6.5})`
  - `predictors.predict_fertilizer({'nitrogen':10,'phosphorus':5,'potassium':5})`

- `clear_demo_data(request)` [staff only] — clears uploaded demo files and deletes `Contact` rows (POST).

- `about(request)` — renders `about.html`.

- `contact(request)` — on POST creates a `Contact` entry with `name`, `email`, `message` and redirects; on GET renders the form.

- `ai_explain(request)` — calls `llm_advisor.explain_pest_issue('Leaf spot')` and renders explanation in `ai_explain.html` (demo of LLM wrapper).

- `crop_recommendation(request)` — POST flow:

  - Parse `area`, `soil_type`, `season`.
  - Build simple features (rainfall/temperature/soil_ph) and call `predictors.predict_crop(features)`.
  - If ML prediction returned: return ML recommendation.
  - Else: call `llm_advisor.generate_crop_advice(context)` to get LLM-based advice (or fallback rules).

- `fertilizer_advisor(request)` — POST flow:

  - Robustly parse NPK float inputs.
  - Try `predictors.predict_fertilizer(npk)`.
  - If ML returns value: map numeric label to a short human message.
  - Else: call `llm_advisor.generate_fertilizer_insights(npk, crop, soil)`.

- `pest_detection_view(request)` — POST with `image`:

  - Saves uploaded file to `MEDIA_ROOT/uploads`.
  - Lazily imports `advisory.utils.pest_detection` (avoids TF import at startup).
  - Calls `pest_detection.predict_from_image(fp)`:
    - If TF/Keras model available: preprocess image, run model.predict, map argmax to `['Healthy','Leaf Spot','Blight']`.
    - If model not available or error: falls back to filename heuristic (checks for 'spot'/'blight').
  - If prediction present: call `llm_advisor.explain_pest_issue(prediction)` to generate farmer-friendly explanation.
  - Render `pest.html` with `prediction` and `explanation`.

- `weather_advice(request)` — POST: call `advisory.utils.weather.get_weather_for_city(city)` then `llm_advisor.generate_weather_message(weather)`; render `weather.html`.

- `set_default_language(request)` — helper GET to set/clear `django_language` cookie and redirect.

## AI Components

- `advisory/ai_engine/predictors.py`

  - Loads models via `joblib.load()` from pickles (`crop_model.pkl`, `fertilizer_model.pkl`).
  - `predict_crop(features)` expects `{'rainfall','temperature','soil_ph'}` and returns a string label or `None` if model missing.
  - `predict_fertilizer(npk)` expects `{'nitrogen','phosphorus','potassium'}` and returns an integer label or `None`.
  - If pickled objects include a dict with `'model'` and `'le'` (label encoder), code handles that.

- `advisory/ai_engine/llm_advisor.py`

  - Lightweight wrapper that attempts to use `gpt4all` if available (controlled via `GPT4ALL_MODEL_NAME` / `GPT4ALL_MODEL_PATH` settings).
  - Functions: `generate_crop_advice`, `generate_fertilizer_insights`, `explain_pest_issue`, `generate_weather_message`.
  - If `gpt4all` isn't available or generation fails, each function returns a safe, rule-based fallback.
  - Design goal: enable readable human-facing advice while being robust offline.

- `advisory/utils/pest_detection.py`

  - `MODEL_PATH` points to `advisory/ai_models/pest_model.h5`.
  - `_load_model_once()` lazily imports `tensorflow.keras` and loads the model, caching it in module scope to avoid reloading each request.
  - `predict_from_image(img_path)` performs Pillow-based preprocessing and uses the model if present; otherwise falls back to filename heuristic.

- `advisory/utils/weather.py`
  - Wrapper around OpenWeatherMap. If the placeholder API key is present the function returns deterministic dummy data.

## Training & Management

- `python manage.py train_models` runs `advisory/train_models.py` via the management command in `advisory/management/commands/train_models.py`.
- Training script produces demo artifacts:
  - `crop_model.pkl`, `fertilizer_model.pkl` (joblib pickles)
  - optional `pest_model.h5` (Keras) if TensorFlow is installed and training code exists in `train_models.py`.

## Design & Safety Notes

- Lazy imports: TensorFlow and heavy libs are imported only when needed so `manage.py` commands (migrate, test) don't fail in environments without TF.
- Fallbacks: If ML models or LLM are missing, the app uses simple rule-based responses or filename heuristics to remain usable.
- Configuration: Set `GPT4ALL_MODEL_NAME` or `GPT4ALL_MODEL_PATH` in Django `settings.py` to enable local LLM generation. Replace the weather API key placeholder with a real key.

## How to run (PowerShell commands)

```powershell
cd "c:\Users\Hey\Desktop\capstone-project"
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Demo script (60–90s flow)

1. Open `http://127.0.0.1:8000/` — landing page.
2. Dashboard: show sample images and model availability.
3. Crop recommendation: choose season/soil, submit — show ML or LLM advice.
4. Pest detection: upload `advisory/tests/tmp/leaf.png` or a sample image; show predicted label and LLM explanation.
5. Fertilizer: enter N-P-K values and crop — demonstrate ML or LLM insights.

## Speaker notes (short bullets)

- Problem: Farmers need fast, local advice across crop choice, pests, fertilizers and weather.
- Approach: Hybrid system — small ML models for structured predictions, an image-based classifier for pests, and a lightweight offline LLM adapter for explanations.
- Key strengths: demo works offline, safe fallbacks, minimal infra requirements for a demo.
- Next steps: add real APIs (weather), train better models and add a mobile-first UI.

## Where to look in code

- `advisory/views.py` — main request handlers and where AI helpers are invoked.
- `advisory/models.py` — `Contact` model.
- `advisory/ai_engine/predictors.py` and `advisory/ai_engine/llm_advisor.py` — ML + LLM logic.
- `advisory/utils/pest_detection.py` and `advisory/utils/weather.py` — image classifier + weather wrapper.
- `advisory/train_models.py` and `advisory/management/commands/train_models.py` — training entrypoints.

---

If you want, I can now:

- convert this into a slide deck (text for each slide), or
- create a short one-page README for reviewers, or
- generate speaker notes exported to a PDF.

Tell me which format you prefer next.
