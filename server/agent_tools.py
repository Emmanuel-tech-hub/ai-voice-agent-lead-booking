"""The three tools the voice agent calls during a call.

qualify_lead       -> scores the caller and decides the next step
check_availability -> returns open meeting slots for a given day
book_appointment   -> books a slot and returns a confirmation

Pure Python, no dependencies. Bookings are saved to data/bookings.json so the
demo works offline; swap `_load`/`_save` for Google Calendar or a CRM in production.
"""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import date, datetime, time, timedelta
from pathlib import Path

DATA_FILE = Path(os.getenv("BOOKINGS_FILE", Path(__file__).resolve().parent.parent / "data" / "bookings.json"))
OPEN_HOUR = int(os.getenv("OPEN_HOUR", "9"))
CLOSE_HOUR = int(os.getenv("CLOSE_HOUR", "17"))
SLOT_MINUTES = int(os.getenv("SLOT_MINUTES", "30"))
MIN_BUDGET = int(os.getenv("MIN_BUDGET", "150000"))

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I)
PHONE_RE = re.compile(r"^\+?[0-9 ()\-]{7,20}$")


# ---------------------------------------------------------------- qualify ---
def qualify_lead(
    intent: str,
    budget: float | None = None,
    timeline_months: float | None = None,
    financing_ready: bool | None = None,
    area: str | None = None,
) -> dict:
    """Score a caller 0-100 and return a tier plus the next step for the agent."""
    score, reasons = 0, []
    intent = (intent or "").strip().lower()

    if intent in {"buy", "sell"}:
        score += 25
        reasons.append(f"clear intent to {intent}")
    elif intent == "rent":
        score += 10
        reasons.append("rental enquiry (lower value)")
    else:
        reasons.append("intent unclear")

    if budget is not None:
        if budget >= MIN_BUDGET:
            score += 30
            reasons.append("budget meets minimum")
        else:
            score += 10
            reasons.append("budget below minimum")
    else:
        reasons.append("budget not given")

    if timeline_months is not None:
        if timeline_months <= 3:
            score += 25
            reasons.append("ready within 3 months")
        elif timeline_months <= 6:
            score += 15
            reasons.append("ready within 6 months")
        else:
            score += 5
            reasons.append("long timeline")
    else:
        reasons.append("timeline not given")

    if financing_ready:
        score += 15
        reasons.append("financing ready")
    if area:
        score += 5
        reasons.append(f"target area: {area}")

    if score >= 70:
        tier, next_step = "hot", "offer_booking"
    elif score >= 40:
        tier, next_step = "warm", "offer_callback"
    else:
        tier, next_step = "cold", "send_info_pack"

    return {"score": score, "tier": tier, "next_step": next_step, "reasons": reasons}


# ----------------------------------------------------------- availability ---
def _load() -> list[dict]:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8") or "[]")
    return []


def _save(bookings: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(bookings, indent=2), encoding="utf-8")


def _parse_day(day: str | None) -> date:
    if not day or day.lower() == "today":
        return date.today()
    if day.lower() == "tomorrow":
        return date.today() + timedelta(days=1)
    return date.fromisoformat(day)


def check_availability(day: str | None = None, limit: int = 3) -> dict:
    """Return up to `limit` free slots on a weekday (skips weekends and past times)."""
    d = _parse_day(day)
    if d.weekday() >= 5:
        return {"date": d.isoformat(), "slots": [], "note": "closed on weekends"}

    taken = {b["slot"] for b in _load()}
    now = datetime.now()
    slots, t = [], datetime.combine(d, time(OPEN_HOUR))
    end = datetime.combine(d, time(CLOSE_HOUR))
    while t < end and len(slots) < limit:
        iso = t.isoformat(timespec="minutes")
        if t > now and iso not in taken:
            slots.append(iso)
        t += timedelta(minutes=SLOT_MINUTES)
    return {"date": d.isoformat(), "slots": slots}


# ---------------------------------------------------------------- booking ---
def book_appointment(name: str, phone: str, slot: str, email: str | None = None, tier: str | None = None) -> dict:
    """Book `slot` (ISO 'YYYY-MM-DDTHH:MM') if it is valid and still free."""
    errors = []
    if not name or len(name.strip()) < 2:
        errors.append("name missing")
    if not phone or not PHONE_RE.match(phone):
        errors.append("phone invalid")
    if email and not EMAIL_RE.match(email):
        errors.append("email invalid")
    try:
        when = datetime.fromisoformat(slot)
    except (TypeError, ValueError):
        errors.append("slot invalid")
        when = None
    if errors:
        return {"booked": False, "errors": errors}

    bookings = _load()
    iso = when.isoformat(timespec="minutes")
    if any(b["slot"] == iso for b in bookings):
        return {"booked": False, "errors": ["slot already taken"], "alternatives": check_availability(when.date().isoformat())["slots"]}

    booking = {
        "id": "BK-" + uuid.uuid4().hex[:6].upper(),
        "name": name.strip(),
        "phone": phone.strip(),
        "email": (email or "").strip() or None,
        "slot": iso,
        "tier": tier,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    bookings.append(booking)
    _save(bookings)
    return {"booked": True, "confirmation": booking["id"], "slot": iso}


TOOLS = {
    "qualify_lead": qualify_lead,
    "check_availability": check_availability,
    "book_appointment": book_appointment,
}
