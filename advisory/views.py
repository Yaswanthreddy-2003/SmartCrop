import os
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponseRedirect
from .models import Contact
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required

# AI modules
from .ai_engine import llm_advisor
from .ai_engine import predictors
from .utils import weather as weather_utils
# Note: don't import heavy ML utilities (tensorflow) at module import time.
# `pest_detection` will be imported lazily inside the view to avoid blocking
# Django management commands (migrate, runserver) during startup.


def home(request):
    return render(request, 'home.html')


def dashboard(request):
    # Show demo data: recent contacts and uploaded sample images
    recent_contacts = []
    try:
        recent_contacts = list(Contact.objects.order_by('-created_at')[:8])
    except Exception:
        recent_contacts = []

    uploads_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
    images = []
    # Only show curated sample images to avoid showing arbitrary human photos
    SAMPLE_FILENAMES = {'leaf_spot.svg', 'blight.svg', 'healthy.svg'}
    try:
        if os.path.isdir(uploads_dir):
            for fn in sorted(os.listdir(uploads_dir)):
                if fn in SAMPLE_FILENAMES:
                    images.append(os.path.join(settings.MEDIA_URL, 'uploads', fn))
            # keep at most 8
            images = images[:8]
    except Exception:
        images = []

    # Also show basic model availability
    model_dir = os.path.join(settings.BASE_DIR, 'advisory', 'ai_models')
    models = {}
    try:
        for fname in ('crop_model.pkl', 'fertilizer_model.pkl', 'pest_model.h5'):
            models[fname] = os.path.exists(os.path.join(model_dir, fname))
    except Exception:
        models = {}

    context = {
        'recent_contacts': recent_contacts,
        'images': images,
        'models': models,
    }
    return render(request, 'dashboard.html', context)


@staff_member_required
def admin_stats(request):
    # Basic admin statistics page for demo purposes
    try:
        contacts_count = Contact.objects.count()
    except Exception:
        # In test or early setup the table/migrations may not exist
        contacts_count = 0
    # Check AI model files availability
    model_dir = os.path.join(settings.BASE_DIR, 'advisory', 'ai_models')
    models = {}
    try:
        for fname in ('crop_model.pkl', 'fertilizer_model.pkl', 'pest_model.h5'):
            path = os.path.join(model_dir, fname)
            models[fname] = os.path.exists(path)
    except Exception:
        models = {'error': 'Could not check models'}

    # Try a quick ML probe (safe, with exception handling)
    sample_crop = None
    sample_fert = None
    try:
        sample_crop = predictors.predict_crop({'rainfall': 250, 'temperature': 24, 'soil_ph': 6.5})
    except Exception:
        sample_crop = 'unavailable'
    try:
        sample_fert = predictors.predict_fertilizer({'nitrogen': 10, 'phosphorus': 5, 'potassium': 5})
    except Exception:
        sample_fert = 'unavailable'

    context = {
        'contacts_count': contacts_count,
        'models': models,
        'sample_crop': sample_crop,
        'sample_fert': sample_fert,
    }
    return render(request, 'admin_stats.html', context)


@staff_member_required
def clear_demo_data(request):
    # Clear demo uploaded media and demo Contact rows
    from django.contrib import messages

    if request.method == 'POST':
        uploads_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
        removed_files = 0
        try:
            if os.path.isdir(uploads_dir):
                for fname in os.listdir(uploads_dir):
                    fp = os.path.join(uploads_dir, fname)
                    try:
                        if os.path.isfile(fp):
                            os.remove(fp)
                            removed_files += 1
                    except Exception:
                        pass
        except Exception:
            removed_files = 0

        # Optionally remove demo Contact rows (we'll remove all for demo simplicity)
        removed_contacts = 0
        try:
            removed_contacts = Contact.objects.count()
            Contact.objects.all().delete()
        except Exception:
            removed_contacts = 0

        messages.success(request, f'Removed {removed_files} uploaded files and {removed_contacts} contact rows.')
    return redirect('advisory:dashboard')


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        Contact.objects.create(name=name, email=email, message=message)
        return redirect('advisory:contact')
    return render(request, 'contact.html')


def ai_explain(request):
    example = llm_advisor.explain_pest_issue('Leaf spot')
    return render(request, 'ai_explain.html', {'explanation': example})


def crop_recommendation(request):
    advice = None
    if request.method == 'POST':
        area_val = request.POST.get('area', '')
        try:
            area = float(area_val) if area_val not in (None, '') else 1.0
        except Exception:
            area = 1.0
        soil_type = request.POST.get('soil_type', 'loamy')
        season = request.POST.get('season', 'kharif')
        # Hybrid: try model-based recommendation first
        # For demo we map area/season/soil to numeric features (dummy)
        features = {'rainfall': 200 if season == 'rabi' else 300, 'temperature': 25, 'soil_ph': 6.5}
        crop_pred = predictors.predict_crop(features)
        if crop_pred:
            advice = f"ML Recommendation: {crop_pred}. Supplement with local guidelines."
        else:
            advice = llm_advisor.generate_crop_advice({'area': area, 'soil_type': soil_type, 'season': season})
    return render(request, 'crop.html', {'advice': advice})


def fertilizer_advisor(request):
    result = None
    if request.method == 'POST':
        def _parse_float(key, default=0.0):
            val = request.POST.get(key, '')
            try:
                # handle empty string or invalid input gracefully
                return float(val) if val not in (None, '') else float(default)
            except (ValueError, TypeError):
                return float(default)

        npk = {
            'nitrogen': _parse_float('nitrogen', 0.0),
            'phosphorus': _parse_float('phosphorus', 0.0),
            'potassium': _parse_float('potassium', 0.0),
        }
        crop = request.POST.get('crop', 'wheat')
        soil = request.POST.get('soil', 'loamy')
        # Try ML-assisted recommendation first
        ml = predictors.predict_fertilizer(npk)
        if ml is not None:
            # interpret ml output (dummy mapping)
            if ml == 0:
                result = 'ML: No extra fertilizer recommended; monitor soil tests.'
            else:
                result = 'ML: Apply balanced NPK as per recommended dosages; consider organic compost.'
        else:
            result = llm_advisor.generate_fertilizer_insights(npk, crop, soil)
    return render(request, 'fertilizer.html', {'result': result})


def pest_detection_view(request):
    prediction = None
    explanation = None
    if request.method == 'POST' and request.FILES.get('image'):
        img = request.FILES['image']
        # Save temporarily
        save_path = os.path.join(settings.MEDIA_ROOT, 'uploads')
        os.makedirs(save_path, exist_ok=True)
        fp = os.path.join(save_path, img.name)
        with open(fp, 'wb') as f:
            for chunk in img.chunks():
                f.write(chunk)
        # Import pest_detection lazily — the module may import TensorFlow.
        try:
            from .utils import pest_detection
        except Exception:
            pest_detection = None

        if pest_detection is not None:
            try:
                prediction = pest_detection.predict_from_image(fp)
            except Exception:
                prediction = None

        # Only call the LLM explanation if we have a prediction
        try:
            explanation = llm_advisor.explain_pest_issue(prediction) if prediction else None
        except Exception:
            explanation = None
    return render(request, 'pest.html', {'prediction': prediction, 'explanation': explanation})


def weather_advice(request):
    weather = None
    advice = None
    if request.method == 'POST':
        city = request.POST.get('city', 'Delhi')
        weather = weather_utils.get_weather_for_city(city)
        advice = llm_advisor.generate_weather_message(weather)
    return render(request, 'weather.html', {'weather': weather, 'advice': advice})


def set_default_language(request):
    """Quick GET helper to set/clear the `django_language` cookie and redirect back.

    Usage: /set-default-language/?lang=en&next=/path/
    If `lang` is provided, set the cookie to that value. If `lang=`, clears cookie.
    """
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    lang = request.GET.get('lang', 'en')
    response = HttpResponseRedirect(next_url)
    cookie_name = getattr(settings, 'LANGUAGE_COOKIE_NAME', 'django_language')
    if lang == '':
        # clear cookie
        response.delete_cookie(cookie_name)
    else:
        # set cookie to requested language
        response.set_cookie(cookie_name, lang)
    return response
