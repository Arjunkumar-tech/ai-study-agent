# AI Study Agent — Phase 1 Foundation

Mobile-first Flask SaaS foundation for students in Classes 9–12 across Indian boards, with Hindi/English profile preference and a real provider-backed AI tutor integration.

## Current scope
- Student registration, login and logout.
- Academic profile (board, class, stream, session, subjects, language).
- Board registry seed data and academic lookup APIs.
- Owner admin setup/login foundation.
- Student-owned conversations and message history.
- Provider-backed OpenAI-compatible chat endpoint; no fake fallback.
- AI usage daily request limit.
- Responsive dashboard and PWA static shell.
- Basic automated tests.

## Local run (Android-friendly)
Use Pydroid 3 terminal or another Python environment:
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and set a unique `SECRET_KEY`.
3. `python run.py`
4. Open `http://127.0.0.1:5000`.

For tests: `pytest -q`.

## AI configuration
Set `AI_API_KEY`, `AI_MODEL`, and optionally `AI_BASE_URL` on the server. The tutor returns HTTP 503 when credentials/model are missing. It never fabricates an answer.

## Admin initialization
Set a long random `ADMIN_SETUP_TOKEN` on the server. Send one POST to `/admin/setup` with JSON `{ "email": "...", "password": "at-least-14-characters" }` and header `X-Admin-Setup-Token: <token>`. Remove/rotate the setup token after initialization. Admin login is `/admin/login`; overview is `/admin/api/overview`.

## Render
The included `render.yaml` describes a web service and database. Confirm current Render plan availability and database retention/expiry before production use. Set secrets only in Render Environment, never GitHub.

## Important limitations before public launch
This is a Phase 1 foundation, not a legal compliance certification or complete production launch. Password reset email delivery, verified board-wise syllabus content, parental consent workflow, full admin UI, complete bilingual UI translation, comprehensive audit controls, security review, and production load testing still require implementation. Do not onboard minors publicly until privacy/consent workflows have been reviewed and implemented. SQLite `create_all` is used for initial bootstrapping; production migrations should be added before schema evolution.
