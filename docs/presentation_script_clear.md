# Team SmartCrop — Clear Presentation Script (6 speakers)

Total talk time (excluding demos): ~8–10 minutes. Each speaker has a short script and a demo cue.

## Speaker 1 — Project Lead (Intro & Django primer) — 60s

Read:
"Hello — we are Team SmartCrop. Our app helps small farmers and gardeners choose crops, plan fertilizer, detect common pests, and check weather — all from one simple interface. Key features: multilingual UI (English, हिन्दी, తెలుగు), voice-assisted input, and clear server-side recommendations."

Very short Django primer (for the teammate new to Django):

- Django turns Python into a website. A 'view' is the code that handles a page, a 'template' is the HTML shown to users, and 'migrate' updates the database.
- Quick local commands (project root, PowerShell):
  - `& .\.venv\Scripts\Activate.ps1`
  - `pip install -r requirements.txt`
  - `python manage.py migrate`
  - `python manage.py runserver`
  - Open `http://127.0.0.1:8000/`

Demo cue: open the homepage and point out the header and language dropdown.

## Speaker 2 — Backend (Data & Business Logic) — 90s

Read:
"I handle server logic in `advisory/views.py`. When the user submits a form, the view parses inputs, validates them, runs the calculation, and returns results. We added a safe `_parse_float` helper so empty or invalid numeric fields don't crash the server."

Demo cue: open the Fertilizer page, enter example N/P/K values, submit, and show the result.

## Speaker 3 — Frontend (Layout & Styling) — 90s

Read:
"I built the templates and CSS. `templates/base.html` provides the header and language switcher. Styles in `static/css/style.css` use CSS variables and a `main-glass` card to keep the UI modern and consistent. Form classes (`.form-card`, `.form-row`, `.form-control`) standardize layout across pages."

Demo cue: show the Fertilizer form in the browser and point out the layout, card, and responsive behavior.

## Speaker 4 — Internationalization (i18n) — 75s

Read:
"All visible strings are wrapped with `{% trans %}`. Translations live in `locale/<lang>/LC_MESSAGES/django.po`. The language selector posts to Django's `setlang` endpoint with a `next` field so we return to the same page. If `msgfmt` is missing on a machine, we provided `tools/compile_po.py` to compile `.po` to `.mo`."

Demo cue: select `हिन्दी` or `తెలుగు` from the language dropdown and refresh to show translated text.

## Speaker 5 — JavaScript & UX (Voice input + Diagnostics) — 90s

Read:
"We added voice-assisted inputs using the Web Speech API. The script detects support, requests microphone permission (via `getUserMedia`), shows a small status ('Listening...' / 'Processing...'), and inserts recognized text into inputs while firing `input` and `change` events. We also added a floating 'Voice Diagnostics' button that logs support and permission state to the console to help debugging."

Demo cue: click the voice icon next to an input or the 'Voice Diagnostics' button, allow the microphone, and speak to show the input filling.

## Speaker 6 — DevOps & QA (Run, Test, Troubleshoot) — 75–90s

Read:
"I run and test the app. Quick setup recap: activate the venv, run migrations, and start the server. For QA: verify language cookie (`django_language`) after switching; prefer Chrome/Edge for voice input; if translation compilation fails, install `msgfmt` or use `tools/compile_po.py`. We also fixed parsing bugs so empty fertilizer fields no longer cause errors."

Demo cue: show the running `runserver` terminal and use DevTools (Console/Network) while submitting a form.

## Closing (30s)

Read:
"That concludes our demo. We’ve shown the main features — UI, backend logic, multilingual support, and voice input. We welcome questions and can do a deeper walkthrough of any area. Thank you."

## Delivery Tips

- Keep to the suggested times and hand off smoothly: "Now I’ll hand over to [Name] who will show X."
- During demo actions (language change or microphone prompt), pause to allow the browser prompt to appear.
- If a demo step fails, state the likely check (cookie, microphone permission, or console errors) and continue; note you'll follow up with logs.

## Files to reference in the demo

- Backend: `advisory/views.py`, `advisory/urls.py`
- Templates/UI: `templates/base.html`, `templates/home.html`, `templates/fertilizer.html`
- CSS: `static/css/style.css`
- JS: `static/js/voice_input.js`, `static/js/site_ui.js`
- i18n: `locale/hi/LC_MESSAGES/django.po`, `locale/te/LC_MESSAGES/django.po`, `tools/compile_po.py`
- Settings: `smartcrop/settings.py`

## Quick run checklist (copy/paste)

```powershell
& .\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in the browser.

## Troubleshooting (one-line fixes)

- Language not changing: check `django_language` cookie and `LocaleMiddleware` order.
- Voice blocked: check browser permission and use Chrome/Edge; open Console for errors.
- Translation compile error: install `msgfmt` or run `python tools/compile_po.py`.
- Server exceptions: copy the terminal stack trace and share with the team.

End of script
