# Team SmartCrop — Presentation Script and Explanations

## Purpose

This document contains the 6-person group presentation script, a very easy Django primer for one teammate unfamiliar with Django, detailed responsibilities for each member, file references, demo steps, troubleshooting tips, and notes about voice diagnostics and internationalization.

## Presentation Flow (for the demo)

1. Intro (Speaker 1 — Project Lead / Onboarding)
2. Backend (Speaker 2)
3. Frontend (Speaker 3)
4. Internationalization (Speaker 4)
5. JavaScript & UX (Speaker 5)
6. DevOps & QA (Speaker 6)

## Speaker Scripts & Talking Points

Speaker 1 — Project Lead (60–90s)

- Welcome and elevator pitch:
  - "Hi, we are Team SmartCrop. Our app helps farmers and gardeners with fertilizer suggestions, pest warnings, weather insight, and crop selection. It has a clean UI, multilingual support (English, हिन्दी, తెలుగు), and voice-assisted inputs to make data entry easy."
- Very short Django primer (friendly for the teammate new to Django):
  - Django is a web framework — it turns Python code into webpages.
  - Key concepts (plain language):
    - Project: the whole codebase. App: a feature area (e.g., `advisory`).
    - Model: describes data we store (like a simple spreadsheet row).
    - View: Python code that decides what the user sees or what happens when they submit a form.
    - Template: HTML file that shows the page and placeholders for dynamic values (like `{{ value }}`).
  - Quick commands to run locally (PowerShell, project root):
    - Activate virtualenv: `& .\\.venv\\Scripts\\Activate.ps1`
    - Install dependencies (if needed): `pip install -r requirements.txt`
    - Run DB migrations: `python manage.py migrate`
    - Run server: `python manage.py runserver`
    - Open `http://127.0.0.1:8000/` in a browser.
- Hand-off to Speaker 2.

Speaker 2 — Backend Developer (2–3 minutes)

- Files to reference: `advisory/views.py`, `advisory/urls.py`.
- Explain core server logic:
  - Form flow: browser submits a POST → Django view receives data → view validates/parses data → view computes results and returns a template with the results.
  - Fertilizer view: uses a helper `_parse_float` to convert numeric inputs safely. This prevents server crashes when fields are empty or malformed.
  - `set_default_language` helper: sets or clears the `django_language` cookie to demonstrate resetting to English.
- Demo steps:
  - Open fertilizer page, fill N/P/K values, submit, show the computed suggestion.
  - Show where to change calculation logic (in `views.py`) — a single function change updates behavior.

Speaker 3 — Frontend Developer (2–3 minutes)

- Files to reference: `templates/base.html`, `templates/home.html`, `templates/fertilizer.html`, `static/css/style.css`.
- Explain layout & styling:
  - `base.html` contains site header, logo, language selector, and script/style includes.
  - We use CSS variables (theme colors) and `main-glass` card to create modern visuals.
  - Forms use classes `.form-card`, `.form-row`, `.form-control` so every page has a consistent appearance.
- Demo steps:
  - Open the homepage and the fertilizer page. Show how changing a CSS variable in `static/css/style.css` updates the theme (refresh to show effect).

Speaker 4 — Internationalization (2–3 minutes)

- Files to reference: `smartcrop/settings.py`, `locale/hi/LC_MESSAGES/django.po`, `locale/te/LC_MESSAGES/django.po`, `tools/compile_po.py`.
- Explain i18n flow:
  - Strings wrapped with `{% trans %}` in templates are stored in `.po` files.
  - At runtime Django loads compiled `.mo` translation files to display text in the selected language.
  - The language selector posts to Django's `/i18n/setlang/` endpoint with a `next` field so the user returns to the same page.
  - If system `msgfmt` is unavailable, we provided `tools/compile_po.py` — a Python script that compiles `.po` into `.mo` locally.
- Demo steps:
  - Choose `हिन्दी` or `తెలుగు` in the language dropdown and submit. Show page strings appearing in the target language.
  - Open a `.po` file to show a translation pair and explain how to add new translations.

Speaker 5 — JavaScript & UX (2–3 minutes)

- Files to reference: `static/js/voice_input.js`, `static/js/site_ui.js`.
- Explain voice input & diagnostics:
  - Uses the Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) to allow dictation into form fields.
  - We added feature detection, microphone permission preflight (`getUserMedia`), a small on-screen status (Listening / Processing), and a diagnostics button that helps capture console logs when something fails.
  - The recognized text is inserted into the input and `input`/`change` events are dispatched so other logic/responsive frameworks detect the change.
- Demo steps:
  - Click the voice icon next to a text input or the "Voice Diagnostics" floating button. Allow microphone permission when prompted. Speak and show the input filling.
  - If it fails, open DevTools (Console) to show diagnostic logs.

Speaker 6 — DevOps & QA (2–3 minutes)

- Responsibilities: start the app, run migrations, QA checks, and troubleshoot issues.
- Commands & steps to demo server status:
  - Activate venv: `& .\\.venv\\Scripts\\Activate.ps1`
  - Migrate: `python manage.py migrate`
  - Run server: `python manage.py runserver`
- QA checks and common troubleshooting:
  - Language issues: check `django_language` cookie and `LocaleMiddleware` order.
  - Voice issues: check browser compatibility (Chrome/Edge recommended), mic permissions, and console logs.
  - ValueError from fertilizer: we fixed this by using `_parse_float` in `advisory/views.py` to gracefully handle empty fields.
- Demo: open terminal showing `runserver` output, submit forms and show network requests/console logs.

## Very easy Django primer for the teammate new to Django (one-page cheat-sheet)

- What is Django?
  - A Python framework for building web applications.
  - Think: Python code + templates = website.
- Important pieces and what they do:
  - `models.py` — where data structures are defined (like tables).
  - `views.py` — functions that handle requests and return responses (HTML pages or redirects).
  - `templates/` — HTML files with placeholders like `{{ name }}`.
  - `urls.py` — maps paths (like `/fertilizer/`) to view functions.
- Quick commands (PowerShell, from project root):
  - Activate the virtual environment:
    - `& .\\.venv\\Scripts\\Activate.ps1`
  - Install dependencies: `pip install -r requirements.txt`
  - Apply database migrations: `python manage.py migrate`
  - Run the app: `python manage.py runserver`
  - Open: `http://127.0.0.1:8000/`
- Editing templates and testing:
  - Edit a HTML template in `templates/` and refresh the browser to see changes.
- Editing translations:
  - Edit `locale/<lang>/LC_MESSAGES/django.po` and run `python tools/compile_po.py` if `msgfmt` isn't available.

## File references (quick list to show during the demo)

- Backend: `advisory/views.py`, `advisory/urls.py`
- Templates/UI: `templates/base.html`, `templates/home.html`, `templates/fertilizer.html`
- CSS: `static/css/style.css`
- JS: `static/js/voice_input.js`, `static/js/site_ui.js`
- i18n: `locale/hi/LC_MESSAGES/django.po`, `locale/te/LC_MESSAGES/django.po`, `tools/compile_po.py`
- Settings: `smartcrop/settings.py`

## Demo checklist (copyable)

1. Terminal (project root):
   - `& .\\.venv\\Scripts\\Activate.ps1`
   - `python manage.py migrate`
   - `python manage.py runserver`
2. Browser:
   - Open `http://127.0.0.1:8000/`
   - Switch language via the dropdown: choose Hindi or Telugu, submit.
   - Go to `Fertilizer` page: submit values to show calculation.
   - Use voice input or the "Voice Diagnostics" floating button, allow microphone, speak.
3. If editing translations:
   - Edit `.po` then run `python tools/compile_po.py` (fallback if `msgfmt` missing).

## Troubleshooting quick tips

- Language not changing: check `django_language` cookie or middleware order in `smartcrop/settings.py`.
- Voice blocked: check microphone permission in the browser; use Chrome/Edge.
- Translation compile error: install `msgfmt` or use `tools/compile_po.py`.
- Server crashes: copy the stack trace from the terminal and share it with the team.

## Resources

- Django tutorial: https://docs.djangoproject.com/en/stable/intro/tutorial01/
- Web Speech API (MDN): search for "Web Speech API SpeechRecognition" on MDN
- Pandoc (for converting Markdown to PDF): https://pandoc.org/

End of document
