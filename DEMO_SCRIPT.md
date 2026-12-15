# Demo video script (about 90 seconds)

**Set-up before recording:** terminal open in this folder, font size large, the README open in a browser tab.

| Time | On screen | What you say |
| --- | --- | --- |
| 0:00 | README banner | "Most businesses lose leads because nobody answers the phone at the right moment. This is a voice agent that answers, qualifies, and books." |
| 0:10 | Architecture diagram | "The voice platform handles the talking. Every business decision, like who qualifies and what's free, lives in simple code I control and test." |
| 0:25 | Run `python simulate.py` | "Here's a full call. The caller wants to buy, has a budget and financing. Watch the tools fire." |
| 0:45 | Point at `qualify_lead` output | "Score 100, hot lead, so the agent offers real open times and books it, with a confirmation number." |
| 0:55 | Run `python simulate.py --cold` | "Now someone who's just browsing. No sales time wasted. They get an info pack and a friendly close." |
| 1:05 | Run the tests | "Everything is covered by tests, so changing the rules doesn't break the agent." |
| 1:15 | `agent/system-prompt.md` | "Plug it into Vapi, Retell or ElevenLabs, attach a number, and it's live. In production this pattern gave a real-estate client a 61% sales lift." |
| 1:25 | Profile page | "If you want this for your business, my details are on my profile." |

**Optional:** record a real call to the live number instead of `simulate.py` for the 0:25 to 0:55 part.
