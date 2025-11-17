# Team SmartCrop — Speaker Descriptions

This file contains clear, copy-ready descriptions for each of the six speakers: role, 1–2 lines to say, demo cue, files to show, and a short delivery tip.

## Speaker 1 — Project Lead (Intro & Django primer)

- Role: Open the demo, give a short elevator pitch, and onboard the audience (including a teammate new to Django).
- What to say (1–2 lines):
  "Hello — we are Team SmartCrop. Our app helps small farmers and gardeners plan fertilizer, detect pests, check weather, and choose crops — with multilingual support and voice-assisted input."
- Django primer (one sentence):
  "Django is a Python web framework: a view handles a page, a template is the HTML shown to users, and migrations update the database. To run locally: activate the venv, run `python manage.py migrate`, then `python manage.py runserver` and open `http://127.0.0.1:8000/`."
- Demo cue: Open the homepage and point at the header and language dropdown.
- Files to show: `templates/base.html`
- Tip: Keep this friendly and high-level — provide context, not deep technical details.

## Speaker 2 — Backend Developer (Data & Business Logic)

- Role: Explain server-side form handling, parsing, and where calculation logic lives.
- What to say (1–2 lines):
  "I manage server logic in `advisory/views.py`. When a form is submitted, the view validates and parses inputs, computes results, and returns the result template; we use `_parse_float` to prevent crashes from empty inputs."
- Demo cue: Open the Fertilizer page, enter sample N/P/K values, submit, and show the result and recommendation.
- Files to show: `advisory/views.py`, `advisory/urls.py`
- Tip: Point to the single calculation function so reviewers see where to change business logic.

## Speaker 3 — Frontend Developer (Layout & Styling)

- Role: Describe the UI layout, styling choices, and consistent form structure.
- What to say (1–2 lines):
  "I implemented the templates and CSS. `base.html` contains the site shell; `static/css/style.css` uses CSS variables and `.form-card` for a consistent, modern look."
- Demo cue: Show the Fertilizer form in the browser; optionally point to a CSS variable in `static/css/style.css` to show theme control.
- Files to show: `templates/fertilizer.html`, `templates/base.html`, `static/css/style.css`
- Tip: Use the browser to highlight visual changes — visuals communicate faster than code.

## Speaker 4 — Internationalization (i18n)

- Role: Explain how translations are organized, compiled, and applied at runtime.
- What to say (1–2 lines):
  "All visible strings are wrapped with `{% trans %}` and stored in `locale/<lang>/LC_MESSAGES/django.po`. The language selector posts to `/i18n/setlang/`, and we use `tools/compile_po.py` locally if `msgfmt` is missing."
- Demo cue: Choose `हिन्दी` or `తెలుగు` from the language dropdown and show the UI text change.
- Files to show: `smartcrop/settings.py` (LANGUAGES), `locale/hi/LC_MESSAGES/django.po`, `tools/compile_po.py`
- Tip: Explain the PO→MO→runtime flow and show one translation pair if asked.

## Speaker 5 — JavaScript & UX (Voice input + Diagnostics)

- Role: Describe client-side voice input, diagnostics, and accessibility considerations.
- What to say (1–2 lines):
  "We use the Web Speech API for dictation. The script does feature detection, requests mic permission, shows a status ('Listening...' / 'Processing...'), inserts recognized text into inputs, and provides a diagnostics button to log issues."
- Demo cue: Click the voice icon next to an input or the floating 'Voice Diagnostics' button, allow mic permission, speak, and show the input filling.
- Files to show: `static/js/voice_input.js`, `static/js/site_ui.js`
- Tip: Remind the audience that voice depends on browser support and permissions; show the console logs if something fails.

## Speaker 6 — DevOps & QA

- Role: Run the app, perform QA checks, and demonstrate troubleshooting steps.
- What to say (1–2 lines):
  "To run the app: activate the venv, run `python manage.py migrate`, then `python manage.py runserver`. For QA: check the `django_language` cookie for i18n issues and use Chrome/Edge for voice testing."
- Demo cue: Show the terminal running `runserver`, submit a form, and open DevTools (Network/Console) to inspect the request/response and any logs.
- Files/places to show: Terminal with `runserver`, Browser DevTools (Network/Console)
- Tip: Keep troubleshooting steps to the top 3 checks: cookie, console, and permissions.

If you want this as a printable one‑page handout (PDF), I can generate it now using the repository helper script `tools/generate_presentation_pdf.ps1`.
