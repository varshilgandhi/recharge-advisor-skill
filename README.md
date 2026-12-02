# recharge-advisor

A Claude Code skill that picks the best prepaid mobile recharge for anyone in India (Airtel, Jio, Vi,
BSNL, any state). It asks a few simple questions and checks the operator's **live official** plan list.
Then it gives one pick, based on what the plan costs over a full year.

It was built after my mom's recharge ran out. The first answer I got was a ₹1,999 yearly plan that
several plan-listing websites still showed. The payment app said "not available": the operator had
already withdrawn it. Then the operator's own page opened on the wrong state. The right answer only
came from the live official page, set to her state.

## How it works

1. **Asks simple questions:** which SIM, which state, how the phone is used (calls only / WhatsApp outside
   / normal / heavy), and whether to recharge yearly or monthly.
2. **Reads the operator's own live plan page** (in Chrome, via Claude in Chrome), after switching it to the
   right state. Plan-listing websites are only used to find that page, never as proof a plan exists.
3. **Compares cost per year**, not sticker price (`compare.py`). A ₹199 plan every 28 days costs about
   ₹2,594 a year, more than a ₹2,249 yearly plan.
4. **Gives one pick** with why it fits, when it would be wrong, how to recharge, and how to check it
   went through. It says plainly anything it couldn't check live. It never pays for you.

## Install

```sh
cp -r skill/recharge-advisor ~/.claude/skills/
```

Needs Python 3. For live prices it uses the Claude in Chrome extension. Without it, it falls back to a
web fetch or web search and says the result is unverified.

Then in Claude Code: *"My mom's Airtel recharge is over, what's the best plan?"* or `/recharge-advisor`.

## Try the comparison alone

```sh
python3 skill/recharge-advisor/compare.py examples/airtel-gujarat-2026-12-02.json --need-gb-month 1
```

`examples/` holds Airtel (Gujarat) and Jio prices read on 2 Dec 2026. Jio has no yearly small-data plan, so its example compares a voice-only plan plus data packs. Prices change, so the skill always
re-reads them live.

## Known limits

- BSNL's portal didn't load in testing, so BSNL plans come from a search on bsnl.co.in and are marked unverified.
- Whether data packs work on a voice-only plan isn't always on the operator's page. The skill says so and asks you to check in the operator's app.
- India only for now.

MIT licensed.
