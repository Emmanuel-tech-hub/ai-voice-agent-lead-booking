"""Run a scripted demo call end to end, with no phone line and no API keys.

The caller lines are scripted; the agent's decisions come from the real tool
code in server/agent_tools.py, so you can see exactly what the voice agent
would do on a live call.

    py simulate.py            # a hot lead that gets booked
    py simulate.py --cold     # a lead that is not ready yet
"""
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

# Keep demo bookings out of the real data file.
os.environ.setdefault("BOOKINGS_FILE", str(Path(tempfile.gettempdir()) / "voice-agent-demo-bookings.json"))
sys.path.insert(0, str(Path(__file__).resolve().parent / "server"))
from agent_tools import book_appointment, check_availability, qualify_lead  # noqa: E402

C, A, T, R = "\033[96m", "\033[95m", "\033[90m", "\033[0m"


def say(who, line):
    color = A if who == "Agent" else C
    print(f"{color}{who:>6}:{R} {line}")


def tool(name, result):
    print(f"{T}        -> tool {name}: {result}{R}")


def next_weekday():
    d = date.today() + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d.isoformat()


def main(cold: bool):
    say("Agent", "Hi, thanks for calling Northgate Homes, this is Ava. Are you looking to buy, sell or rent?")
    if cold:
        say("Caller", "Just looking for now. Maybe renting something next year.")
        q = qualify_lead(intent="rent", timeline_months=12)
        tool("qualify_lead", q)
        say("Agent", "No problem at all. I'll text you our area guide and current listings so you can browse. Can I take your name?")
        say("Caller", "Sure, it's Ama.")
        say("Agent", "Thanks Ama, it's on its way. Call us any time you're ready.")
        return

    say("Caller", "Buying. A 3-bedroom in Cocody, around 180k.")
    say("Agent", "Great choice. When would you like to move, and is your financing sorted?")
    say("Caller", "Within two months. The bank already pre-approved me.")
    q = qualify_lead(intent="buy", budget=180000, timeline_months=2, financing_ready=True, area="Cocody")
    tool("qualify_lead", q)

    day = next_weekday()
    avail = check_availability(day)
    tool("check_availability", avail)
    pretty = ", ".join(s[11:] for s in avail["slots"])
    say("Agent", f"You're a great fit. I can book you with an agent on {day} at {pretty}. Which works?")
    say("Caller", "The first one, please.")
    say("Agent", "Perfect. Can I get your full name and the best number to reach you?")
    say("Caller", "Kofi Mensah, +225 07 00 00 00 00.")
    b = book_appointment(name="Kofi Mensah", phone="+225 07 00 00 00 00", slot=avail["slots"][0], tier=q["tier"])
    tool("book_appointment", b)
    say("Agent", f"You're booked, Kofi. Confirmation {b.get('confirmation')}. You'll get a text reminder the day before.")


if __name__ == "__main__":
    main(cold="--cold" in sys.argv)
