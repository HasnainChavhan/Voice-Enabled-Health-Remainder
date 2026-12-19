"""Kira reminder organizer. Stores routines and plays audio on demand."""
import asyncio
import os
from datetime import date

import edge_tts
import streamlit as st
from supabase import create_client

from reminder_core import VOICES, make_reminder

st.set_page_config(page_title="Kira Reminder Organizer", page_icon="🔔")
st.title("Kira Reminder Organizer")
st.caption("Save routine schedules and generate speech on demand. No automatic notification, medical advice, or guaranteed alarm.")
url = os.getenv("SUPABASE_URL", "")
key = os.getenv("SUPABASE_ANON_KEY", "")
if not url or not key or key.startswith("sb_secret_"):
    st.info("Configure a Supabase URL and its publishable/anon key, then apply the repository's SQL migration.")
    st.stop()

if "client" not in st.session_state:
    st.session_state.client = create_client(url, key)
client = st.session_state.client

if "user_id" not in st.session_state:
    choice = st.radio("Account", ["Sign in", "Create account"], horizontal=True)
    with st.form("auth"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button(choice)
    if submit:
        try:
            if choice == "Create account":
                client.auth.sign_up({"email": email.strip(), "password": password})
                st.info("Check your email to confirm your account, then sign in.")
            else:
                auth = client.auth.sign_in_with_password({"email": email.strip(), "password": password})
                if not auth.user or not auth.session:
                    st.error("Sign in unavailable.")
                else:
                    st.session_state.user_id = str(auth.user.id)
                    st.rerun()
        except Exception:
            st.error("Authentication failed. Check your credentials and try again.")
    st.stop()

try:
    identity = client.auth.get_user()
    if not identity.user or str(identity.user.id) != st.session_state.user_id:
        raise RuntimeError("Session mismatch")
except Exception:
    st.session_state.pop("user_id", None)
    st.session_state.pop("client", None)
    st.warning("Session expired. Sign in again.")
    st.stop()

user_id = st.session_state.user_id
if st.button("Sign out"):
    try:
        client.auth.sign_out()
    finally:
        for field in list(st.session_state.keys()):
            del st.session_state[field]
    st.rerun()

st.warning("Use non-sensitive example routines. Audio generation sends the selected text to an external speech provider.")
with st.form("reminder"):
    text = st.text_area("Routine", max_chars=500, placeholder="Take a short stretch break")
    day = st.date_input("Start date", value=date.today())
    at = st.time_input("Local time")
    zone = st.text_input("IANA time zone", value="Asia/Kolkata")
    daily = st.checkbox("Repeat daily")
    language = st.selectbox("Language", list(VOICES))
    save = st.form_submit_button("Save routine")
    audio = st.form_submit_button("Generate speech")

async def synthesize(text: str, voice: str) -> bytes:
    data = bytearray()
    async for part in edge_tts.Communicate(text, voice).stream():
        if part["type"] == "audio":
            data.extend(part["data"])
            if len(data) > 4 * 1024 * 1024:
                raise ValueError("Audio exceeds size limit")
    if not data:
        raise ValueError("No audio returned")
    return bytes(data)

if save or audio:
    try:
        record = make_reminder(text, day, at, zone, daily, language)
        if save:
            client.table("reminders_v2").insert({"owner_id": user_id, **record}).execute()
            st.success("Routine saved.")
        else:
            media = asyncio.run(asyncio.wait_for(synthesize(record["reminder"], record["voice"]), 30))
            st.audio(media, format="audio/mpeg")
    except ValueError as exc:
        st.error(str(exc))
    except Exception:
        st.error("The operation failed. Check service availability and try again.")

st.subheader("Saved routines")
try:
    rows = client.table("reminders_v2").select("id,reminder,start_date,at_time,timezone,repeat_daily,language").eq(
        "owner_id", user_id).order("start_date").order("at_time").limit(100).execute().data
    if not rows:
        st.info("No saved routines yet.")
    for row in rows:
        left, right = st.columns([4, 1])
        left.text(row["reminder"])
        left.caption(f'{row["start_date"]} · {row["at_time"]} · {row["timezone"]} · {"Daily" if row["repeat_daily"] else "Once"}')
        if right.button("Delete", key=f'delete-{row["id"]}'):
            client.table("reminders_v2").delete().eq("owner_id", user_id).eq("id", row["id"]).execute()
            st.rerun()
except Exception:
    st.error("Unable to read routines. Ensure the database migration is applied.")
