"""Validate reminder records without accessing the database or TTS provider."""
from datetime import date, time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

VOICES = {"English": "en-US-JennyNeural", "Marathi": "mr-IN-AarohiNeural"}


def make_reminder(text: str, day: date, at: time, timezone: str, daily: bool, language: str) -> dict:
    text = text.strip()
    if not 1 <= len(text) <= 500:
        raise ValueError("Reminder must contain 1–500 characters")
    if not isinstance(day, date) or not isinstance(at, time):
        raise ValueError("Invalid schedule")
    try:
        ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("Choose a valid IANA time zone") from exc
    if language not in VOICES:
        raise ValueError("Unsupported language")
    return {"reminder": text, "start_date": day.isoformat(), "at_time": at.strftime("%H:%M:%S"),
            "timezone": timezone, "repeat_daily": bool(daily), "language": language, "voice": VOICES[language]}
