import unittest
from datetime import date, time
from reminder_core import make_reminder


class TestReminder(unittest.TestCase):
    def test_valid(self):
        result = make_reminder("  Stretch  ", date(2026, 1, 1), time(7, 30), "Asia/Kolkata", True, "English")
        self.assertEqual(result["reminder"], "Stretch")
        self.assertEqual(result["at_time"], "07:30:00")
        self.assertTrue(result["repeat_daily"])

    def test_invalid_text(self):
        for text in ("", " ", "x" * 501):
            with self.assertRaises(ValueError):
                make_reminder(text, date.today(), time(), "UTC", False, "English")

    def test_invalid_language_and_zone(self):
        for timezone, language in (("Nowhere/City", "English"), ("UTC", "Spanish")):
            with self.assertRaises(ValueError):
                make_reminder("Routine", date.today(), time(), timezone, False, language)
