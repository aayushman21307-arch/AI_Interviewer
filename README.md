# AI-Powered Resume-Based Interview Platform

A Python and Streamlit application that conducts a resume-aware practice interview
and generates an explainable AI practice scorecard.

## Features

- Name and job-role capture with validation
- PDF resume validation and text extraction
- Structured resume analysis with Groq
- Configurable interview difficulty and question count
- Text interview chat flow
- Answer evaluation and category scorecard
- Beyond Presence video avatar and text-mode fallback
- Privacy consent and temporary session cleanup

## Setup

1. Create a virtual environment:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and add credentials:

```text
GROQ_API_KEY=your_key
GROQ_MODEL=llama-3.3-70b-versatile
BEYOND_PRESENCE_API_KEY=your_beyond_presence_api_key
BEYOND_PRESENCE_API_URL=https://api.bey.dev
BEYOND_PRESENCE_AGENT_ID=your_beyond_presence_agent_id
```

3. Run the app:

```powershell
streamlit run app.py
```

## Landing page

The landing page is shown first when you run `streamlit run app.py`. Its Dashboard
and interview buttons open the existing interviewer in the same tab. The landing
page is isolated in `landing\` and `landing_page.py`; the existing interview flow
continues when the URL contains `?dashboard=1`. Landing-page links adapt to the
current app URL; a standalone copy uses `http://localhost:8501`.

## Authentication and demo

Users can create an account with an email address and password, then log in to
access the existing interview app. Accounts are stored locally in the ignored
`storage\accounts.sqlite3` database; passwords are stored as salted PBKDF2 hashes.
Email ownership is not verified because no email delivery service is configured.
The **Try Demo** route intentionally bypasses login and uses the existing app.
Before exposing the demo publicly, add deployment-level rate limits because demo
sessions can use the configured AI provider credentials and quota.
Interview and scorecard data continue to follow the app's existing session behavior;
accounts do not add interview-history storage.

## Beyond Presence video interviews

Video mode embeds the Beyond Presence agent in the interview page. Set
`BEYOND_PRESENCE_AGENT_ID` to the agent ID or its `https://bey.chat/<agent-id>` URL.
The app uses `BEYOND_PRESENCE_API_KEY` and `BEYOND_PRESENCE_API_URL` to retrieve the
completed conversation transcript after the call; no webhook is needed.

```text
BEYOND_PRESENCE_API_KEY=your_beyond_presence_api_key
BEYOND_PRESENCE_API_URL=https://api.bey.dev
BEYOND_PRESENCE_AGENT_ID=your_beyond_presence_agent_id
```

Keep the API key server-side in `.env`. After ending the call in the embedded player,
click **Finish video interview and generate scorecard**. The app finds the completed
conversation for the configured agent that started during this interview, fetches its
messages, and evaluates the spoken answers. The transcript is also included in the
downloaded scorecard JSON. Beyond Presence plan limits apply; the app's interview
duration setting cannot extend the provider's plan limit.

## Scoring

The practice score uses:

- Technical knowledge: 30%
- Relevance and completeness: 25%
- Communication clarity: 15%
- Problem-solving: 20%
- Resume/project understanding: 10%

If a category has no valid evaluation, it is excluded and the remaining weights are
renormalized transparently. The final number is labelled as an AI practice estimate,
not a hiring outcome.

## Tests

```powershell
pytest -q
```
