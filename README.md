<p align="center">
  <img src="assets/banner.svg" alt="AI voice agent that qualifies and books leads" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-none-2dd4bf" alt="No dependencies">
  <img src="https://img.shields.io/badge/tests-6%20passing-22c55e" alt="6 tests passing">
  <img src="https://img.shields.io/badge/webhook-Vapi--style%20tool%20calls-818cf8" alt="Vapi-style tool-call webhook">
</p>

<p align="center"><b>An inbound AI voice agent that answers the phone, works out if the caller is a real buyer, and books them straight into the calendar.</b></p>

---

## The problem

Most small businesses miss calls after hours, during lunch, or when the team is busy. Each missed call is a lead that rings the next company on Google.
When someone does pick up, they spend time on callers who were never going to buy, while serious buyers wait.

## What this agent does

| On the call | What happens behind it |
| --- | --- |
| Greets the caller and asks what they need | Uses the system prompt in [`agent/system-prompt.md`](agent/system-prompt.md) |
| Asks about budget, timeline, financing and area | Collects only what the caller says, never guesses |
| Decides how serious the lead is | `qualify_lead` scores 0-100 → **hot / warm / cold** |
| Hot lead: offers real open times | `check_availability` returns free slots |
| Reads details back and books | `book_appointment` validates and confirms with an ID |
| Warm or cold lead: callback or info pack | No sales time wasted, nobody left without a next step |

## Architecture

```mermaid
flowchart LR
    caller([📞 Caller]) --> platform[Voice platform<br/>Vapi / Retell / ElevenLabs<br/>speech ⇄ text + LLM]
    platform -- tool call --> webhook[Tool webhook<br/>server/app.py]
    webhook --> q[qualify_lead]
    webhook --> a[check_availability]
    webhook --> b[book_appointment]
    b --> store[(Bookings<br/>JSON → Calendar / CRM)]
    q -. hot .-> a
    webhook -- result --> platform
```

The voice platform handles speech and the conversation. Every decision that matters to the business, like who is qualified and what is free, lives in **plain, tested code** you control. That keeps the agent predictable and easy to audit.

## Run it in 60 seconds (no keys, no installs)

```bash
git clone https://github.com/Emmanuel-tech-hub/ai-voice-agent-lead-booking.git
cd ai-voice-agent-lead-booking

python simulate.py          # a hot lead gets qualified and booked
python simulate.py --cold   # a caller who is not ready gets an info pack
python -m unittest discover -s tests -v
```

Example output:

```text
 Agent: Hi, thanks for calling Northgate Homes, this is Ava. Are you looking to buy, sell or rent?
Caller: Buying. A 3-bedroom in Cocody, around 180k.
Caller: Within two months. The bank already pre-approved me.
        -> tool qualify_lead: {'score': 100, 'tier': 'hot', 'next_step': 'offer_booking', ...}
        -> tool check_availability: {'slots': ['...T09:00', '...T09:30', '...T10:00']}
 Agent: You're a great fit. I can book you with an agent on ... at 09:00, 09:30, 10:00. Which works?
        -> tool book_appointment: {'booked': True, 'confirmation': 'BK-AB8977', ...}
 Agent: You're booked, Kofi. Confirmation BK-AB8977. You'll get a text reminder the day before.
```

## Connect it to a real phone number

1. Copy `.env.example` to `.env` and set `WEBHOOK_SECRET`.
2. Start the tool server: `python server/app.py` (port `8787`).
3. Expose it with a tunnel (for example `ngrok http 8787`) or deploy it to any small host.
4. In your voice platform, create an assistant:
   - **System prompt**: [`agent/system-prompt.md`](agent/system-prompt.md)
   - **Tools**: the three functions in [`agent/tools.json`](agent/tools.json)
   - **Server URL**: `https://<your-host>/webhook`, with the header `x-webhook-secret`
5. Attach a phone number and call it.

`/webhook` follows Vapi's tool-call format. For Retell, ElevenLabs Agents or your own stack, point each custom function at `/tools/<name>`, or add a few lines to map their payload in `server/app.py`.

### Endpoints

| Method | Path | Body |
| --- | --- | --- |
| `GET` | `/health` | — |
| `POST` | `/tools/<name>` | tool arguments as JSON |
| `POST` | `/webhook` | `{"message": {"toolCallList": [{"id", "function": {"name", "arguments"}}]}}` → `{"results": [{"toolCallId", "result"}]}` |

## Project structure

```text
agent/
  system-prompt.md   what the agent says and the rules it follows
  tools.json         function definitions for the voice platform
server/
  agent_tools.py     qualify, availability and booking logic (tested)
  app.py             webhook server, standard library only
simulate.py          full scripted call, runs offline
tests/               unit tests
```

## Make it yours

- **Scoring rules**: edit `qualify_lead` in `server/agent_tools.py` (or set `MIN_BUDGET`).
- **Opening hours and slot length**: `OPEN_HOUR`, `CLOSE_HOUR`, `SLOT_MINUTES` in `.env`.
- **Calendar or CRM**: replace `_load` / `_save` with Google Calendar, HubSpot, GoHighLevel or a Google Sheet.
- **Outbound**: the same tools work for an agent that calls new web leads back within a minute.

## Results from production builds

The same pattern (qualify → route → book) runs in agents I have delivered for clients:

- **Real-estate lead qualification and follow-up agent**: 100% lead capture accuracy, 50% less manual validation, 61% lift in sales.
- **Insurance 24/7 voice agent**: 99.9% lead accuracy, 8x faster response to new enquiries.

*Client code and data are private. This repo is a clean demo built from scratch, with a fictional business.*

🎙️ Built by a **certified Voice AI developer** (AI Workshop × Retell AI, 2026). [See the certificate](https://github.com/Emmanuel-tech-hub#certifications).

---

<p align="center">
Built by <a href="https://github.com/Emmanuel-tech-hub"><b>Emmanuel Nyong</b></a>, AI automation for lead capture, follow-up and voice agents · English &amp; French<br>
Want this for your business? Message me on <a href="https://www.linkedin.com/in/emmanuel-nyong-24399638b">LinkedIn</a>.
</p>
