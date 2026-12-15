import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

os.environ["BOOKINGS_FILE"] = str(Path(tempfile.mkdtemp()) / "bookings.json")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
import agent_tools as t  # noqa: E402


def next_weekday():
    d = date.today() + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d.isoformat()


class QualifyTests(unittest.TestCase):
    def test_hot_lead_is_offered_booking(self):
        r = t.qualify_lead(intent="buy", budget=200000, timeline_months=2, financing_ready=True)
        self.assertEqual(r["tier"], "hot")
        self.assertEqual(r["next_step"], "offer_booking")

    def test_warm_lead_gets_callback(self):
        r = t.qualify_lead(intent="buy", budget=200000, timeline_months=9)
        self.assertEqual(r["tier"], "warm")

    def test_cold_lead_gets_info_pack(self):
        r = t.qualify_lead(intent="rent", timeline_months=12)
        self.assertEqual(r["tier"], "cold")
        self.assertEqual(r["next_step"], "send_info_pack")


class BookingTests(unittest.TestCase):
    def test_book_then_slot_is_gone(self):
        day = next_weekday()
        slot = t.check_availability(day)["slots"][0]
        ok = t.book_appointment(name="Test User", phone="+225 0700000000", slot=slot)
        self.assertTrue(ok["booked"])
        self.assertNotIn(slot, t.check_availability(day, limit=50)["slots"])
        again = t.book_appointment(name="Other", phone="+225 0700000001", slot=slot)
        self.assertFalse(again["booked"])
        self.assertIn("slot already taken", again["errors"])

    def test_rejects_bad_input(self):
        r = t.book_appointment(name="", phone="abc", slot="not-a-date", email="nope")
        self.assertFalse(r["booked"])
        self.assertEqual(set(r["errors"]), {"name missing", "phone invalid", "slot invalid", "email invalid"})

    def test_weekend_closed(self):
        d = date.today()
        while d.weekday() != 5:
            d += timedelta(days=1)
        self.assertEqual(t.check_availability(d.isoformat())["slots"], [])


if __name__ == "__main__":
    unittest.main()
