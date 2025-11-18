HealthAppointmentAI
====================

Local run instructions

1. (optional) Create & activate a virtual environment (Windows CMD):

```
python -m venv .venv
.venv\\Scripts\\activate
```

2. Install dependencies (optional for full AI support):

```
pip install -r requirements.txt
```

Notes:
- The project provides optional AI features that require `google-generativeai` and a `GEMINI_API_KEY` environment variable. If those are not installed/set, the app will run with deterministic fallbacks.
- Use `run-local.bat` to start the dev server bound to `127.0.0.1:8000` in a persistent window.

Exporting seeded data

- Admin CSV export: in the Django admin select records for `Users`, `ProviderProfile`, `Specialty`, `Availability`, `Appointment`, or `AIChatHistory` and choose the action "Export selected as CSV".
- HTTP endpoint (staff-only):
	- JSON: `GET /export/data/?format=json` returns a JSON object with keys for each model (User, Specialty, ProviderProfile, Availability, PatientProfile, Appointment, AIChatHistory).
	- Model JSON: `GET /export/data/?format=json&model=ProviderProfile` returns JSON array for that model.
	- CSV: `GET /export/data/?format=csv&model=AIChatHistory` returns CSV for that model (must supply `model` for CSV).

Enable real AI

To enable real AI integrations (Google Gemini or OpenAI):

1. Install the packages:

```
pip install google-generativeai openai
```

2. Set environment variables and enable the feature in settings:

For Google Gemini:

```
set GENERATIVE_AI_ENABLED=true
set GENERATIVE_AI_PROVIDER=google
set GEMINI_API_KEY=your_gemini_api_key_here
```

For OpenAI:

```
set GENERATIVE_AI_ENABLED=true
set GENERATIVE_AI_PROVIDER=openai
set OPENAI_API_KEY=your_openai_api_key_here
```

The AI service will use the configured provider. If the provider is not available or the required package is not installed, the application falls back to deterministic canned responses so the UI remains functional.

Run the site

```
cd /d c:\\Users\\LENOVO\\Downloads\\HealthAppointmentAI\\HealthAppointmentAI
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open in your browser at `http://127.0.0.1:8000` (do not use `0.0.0.0:8000` in the browser).
