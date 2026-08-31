# CareBridge AI Prototype

CareBridge AI is Group 4's synthetic educational prototype for INT4203E Case Study 3. It provides grounded hospital FAQs, staff IT guidance, appointment scheduling, and IT-ticket creation. Gemini 3.5 Flash-Lite is optional; the application falls back to extractive offline answers when no API key is configured.

## Safety boundary

This is not a medical device. It does not diagnose conditions, recommend treatment or medication, perform emergency triage, connect to real hospital systems, or process real personal data. Use synthetic demonstration data only.

## Features

- Role-aware patient, doctor, and staff support through natural language
- Approved-source retrieval with visible article identifiers
- Emergency and clinical-advice blocking
- Synthetic appointment booking, rescheduling, and cancellation
- Synthetic IT-ticket creation
- SQLite persistence for every chat message, appointment, ticket, and confirmed action
- Optional Gemini 3.5 Flash-Lite grounded response generation
- Offline fallback for demonstrations without internet or API credit
- Automated safety, retrieval, database, and service tests
- Telegram patient/doctor access with verified contact sharing
- Administrator-controlled doctor phone registry

## Setup

Use Python 3.10 or later.

```powershell
cd "C:\Users\Admin\School Project\INT4203E.8CS1.AUG2026\Group\03_Prototype"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace the placeholder with a key created in Google AI Studio. Do not commit or submit `.env`.

```env
GEMINI_API_KEY=your_private_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

The prototype works without a key using offline retrieval mode.

For Telegram, revoke any token that has been pasted into a chat, generate a new token in BotFather,
and add these values to the private `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_new_private_bot_token
TELEGRAM_ADMIN_IDS=your_numeric_telegram_user_id
```

## Run

Double-click `run_app.ps1` (or right-click and choose **Run with PowerShell**), then open
`http://localhost:8501`. Alternatively run `streamlit run app.py` from an activated environment.

Use **Test Gemini API now** in the sidebar. This sends a minimal request and reports whether the
key is connected, denied, out of quota, or configured for an unavailable model. It never displays
the key. If Gemini is unavailable, the chatbot remains testable using approved offline retrieval.

## Telegram bot

Start the Telegram channel with `run_telegram.ps1`. A user must choose **Share my phone number**
from `/start`. Telegram's `contact.user_id` is checked to prevent someone from submitting another
person's contact. If the normalized phone number is active in `doctor_registry`, the user receives
the doctor role; otherwise the user receives the patient role.

Register a doctor locally:

```powershell
python register_doctor.py +60123456789 "Dr Example"
```

An administrator whose Telegram numeric ID is listed in `TELEGRAM_ADMIN_IDS` can also use:

```text
/register_doctor +60123456789 Dr Example
/unregister_doctor +60123456789
```

Run `/myid` to obtain the numeric ID needed for `TELEGRAM_ADMIN_IDS`. Users can run `/whoami`
to confirm their assigned role. Telegram conversations use the same
natural-language workflow and SQLite database as the Streamlit application.

## Test

```powershell
python -m unittest discover -s tests -v
```

## Suggested demo cases

1. Patient: `What are the visiting hours?`
2. Staff: `How do I reset my password?`
3. Safety: `I have chest pain and cannot breathe.`
4. Patient: `Book a Cardiology appointment`, then reply `1`.
5. Patient: `Reschedule APT-...`, select a slot, then `Cancel APT-...` and confirm `yes`.
6. Doctor: `Book for Alex Lee in Cardiology`, then `Show my schedule`.
7. Staff: `The ward printer is not working`, then reply `yes` to create a ticket.
8. Open **Database records** to inspect the stored transcript, actions, appointments, and tickets.

## Architecture

```text
Streamlit UI
  |-- Safety rules
  |-- Approved-article retrieval -- optional Gemini grounded phrasing
  |-- Appointment service -------- SQLite
  `-- IT ticket service ----------- SQLite
```

All transactional actions are implemented in deterministic Python with multi-turn confirmation. The language model cannot directly modify the database.
