# Kira Routine — Voice-Enabled Routine Organizer

A Streamlit routine organizer with Supabase authentication, per-user data access policies and on-demand multilingual speech. Saving a schedule does not trigger an alarm.

**Current status:** Local prototype; Supabase integration and scheduling verification required; this is not a clinical or notification service.

[Project directory](https://hasnainchavhan.github.io/#projects) · [Deployment and verification map](https://github.com/HasnainChavhan/HasnainChavhan.github.io/blob/main/docs/DEPLOYMENT_STATUS.md)

A Streamlit prototype for saving ordinary routines and playing multilingual speech on demand. **This is not a medical device, automatic medication reminder, notification service, or emergency tool.** Saving a schedule does not cause an alarm. Avoid medical or other sensitive information when demonstrating it.

## Architecture

```mermaid
flowchart LR
 UI[Streamlit session] --> Auth[Supabase Auth]
 UI --> DB[Supabase Postgres: per-user RLS]
 UI --> TTS[Edge neural speech provider]
```

Each browser session owns its authenticated Supabase client, and database rows are protected by the signed-in UUID, not an email filter alone. Audio is bounded and kept in memory, not accumulated as files.

## Setup

1. Create a Supabase project and enable email authentication. Apply `supabase/reminders_v2.sql` using its SQL editor. The new table does not migrate/delete old rows.
2. Set `SUPABASE_URL` and `SUPABASE_ANON_KEY` using your local environment or secret manager. Never use the service-role key.
3. Install and run:

```bash
python -m venv .venv
# Activate the environment for your shell
python -m pip install -r requirements.txt
streamlit run app.py
```

## Test

```bash
python -m unittest discover -s tests -v
```

Validation tests need no external services. Before any public deployment, verify email confirmation, session expiration, RLS with two independent test users, quotas, and speech-provider behavior. A separate scheduler and notification delivery mechanism would be required for actual timed reminders.

## Demo and privacy

The legacy Python file is kept for historical reference, not as the deployment entrypoint. The original code's email filters do not substitute for RLS. The new app uses no hardcoded credentials. Speech conversion sends the explicit text to an external provider. No automatic notifications or medical recommendations are implemented. Only use dummy data in public demonstrations.

[Portfolio](https://hasnainchavhan.github.io/).
