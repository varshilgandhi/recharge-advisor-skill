---
name: recharge-advisor
description: Find the best mobile recharge plan for anyone in India (Airtel, Jio, Vi, BSNL, any state). Asks a few simple questions about how the person uses the phone, reads the operator's LIVE official plan list for their state, compares the real cost over a year, and gives one clear pick with how to recharge. TRIGGER on "best recharge", "which recharge plan", "recharge is over", "mom's/dad's recharge", "cheapest plan for my number", "Jio/Airtel/Vi/BSNL plan", "/recharge-advisor". SKIP for postpaid bill disputes, broadband/WiFi plans, and international SIMs.
---

# /recharge-advisor: the right recharge, from live prices

Anyone types one line ("my mom's Airtel recharge is over", "best Jio plan for me"). You ask a few
simple questions, check the operator's **live official** plan list for their state, and give **one pick**
with a short why. They should never have to research it themselves.

## Lessons this skill is built on (do not skip)

1. **Third-party plan sites are stale.** Aggregators and news articles listed an Airtel ₹1,999/365-day plan
   that Airtel had already withdrawn. The person's payment app showed it as "not available". **Only the
   operator's own live page counts as proof a plan exists.** Use search results only to find that page, or
   as a clearly labeled fallback.
2. **Official pages open on the WRONG state by default.** Airtel opened on Delhi and Vi opened on
   Maharashtra. Always set the state (circle) and confirm it on screen before reading prices.
3. **Payment apps (GPay, PhonePe, Paytm) sometimes hide plans.** If the person says a plan isn't showing,
   check the operator's page. If the plan is there, tell them to recharge through the operator's own app.

## Step 1: Ask simple questions (one AskUserQuestion call, max 4 questions)

Plain words, no jargon ("circle" = "which state"). Skip any question the user already answered.

1. **Which SIM?** Airtel / Jio / Vi / BSNL
2. **Which state is the number from?** Ask for the state, not the city. Prices and plans can differ by state.
3. **Who uses it, and how?** Pick the closest:
   - Calls only, no internet on this SIM (basic phone, or a second SIM kept only to stay active)
   - Calls + WhatsApp when out of the house; WiFi at home
   - Normal use: WhatsApp, UPI, some YouTube/Instagram on mobile data
   - Heavy: videos, reels, hotspot, no WiFi at home
4. **Recharge style?** Once a year (cheapest, nothing to remember) / every 2–3 months / every month (lowest
   amount to pay now)

Ask a second, short round only if it changes the answer:
- **Mobile data used last month** (Settings → Network/Connections → Data usage → Mobile data). This turns
  "Normal" vs "Heavy" from a guess into a number.
- **Is the phone 5G?** Only matters if the pick depends on unlimited 5G.
- **Want Netflix/Hotstar/Prime bundled?** Only matters if you're comparing those plans.

Defaults if they don't know: assume "calls + WhatsApp outside" and "once a year". Say that you assumed it.

## Step 2: Read the LIVE official plan list

Use Claude in Chrome (load the `anthropic-skills:chrome-browser` skill first; open a NEW tab). Fallbacks,
in order: the `web-fetch` agent on the same URL, then WebSearch (mode `extended`) labeled "not verified live".

| Operator | Official page (checked working 2026-12-02) | State selector |
|---|---|---|
| Airtel | `https://www.airtel.in/recharge-online` | "Showing plans for" box at the top right, defaults to Delhi |
| Jio | `https://www.jio.com/selfcare/plans/mobility/prepaid-plans-list/` | Jio prices are national (no state selector). Click each category tab: "TRAI Mandated Packs", "Annual and long term plans", "Value" (open "Affordable Packs"), "Data Packs". "More info" on a plan shows validity, voice and SMS |
| Vi | `https://www.myvi.in/prepaid/online-mobile-recharge` | Location pin at the top right, defaults to Maharashtra & Goa. Click it, pick the state, press Proceed, and check the pin shows it. Read the "TRAI-mandated packs" tab. The "365 Days" chip lists every yearly plan, including small-data ones (Gujarat 2026-12-02: ₹2,249 / 30 GB) |
| BSNL | Search `BSNL prepaid plans <state> site:bsnl.co.in`. `portal.bsnl.in` did not load in testing | Plans differ by state |

How to read it:
1. Set the state, then take a screenshot or zoom to confirm the selector shows it.
2. `get_page_text` to pull every plan. Read **all** tabs that could fit: TRAI-mandated (voice-only),
   unlimited, long-term/annual, and data add-ons.
3. Write the candidate plans to a JSON file in the scratchpad (format in `compare.py --help`). Use only
   numbers you saw on the page.
4. If a URL above has moved, find the new one on the operator's own domain. Never swap in an aggregator.

## Step 3: Compare the real cost

Run:

```bash
python3 ~/.claude/skills/recharge-advisor/compare.py <plans.json> [--need-gb-month N]
```

It works out cost per day, cost per month and **cost per year** (price × 365 ÷ validity days). It also
marks plans whose data won't cover the need. Plans are compared on cost per year, not sticker price: a
₹199/28-day plan costs about ₹2,590 a year, more than a ₹2,249 yearly plan.

Rules of thumb (check them against the live list, don't assume):
- **Calls only:** the TRAI-mandated voice + SMS plans are the cheapest. There's usually a 365-day one
  (Airtel ₹1,849 on 2026-12-02).
- **WhatsApp outside, WiFi at home:** under ~1 GB a month is typical. A yearly plan with a small *total*
  data pool (Airtel ₹2,249 = 30 GB for the year) is usually the best value. A total pool rolls across
  months, so it beats "X GB per month".
- **Normal/heavy with no WiFi at home:** compare the 1.5 / 2 GB-a-day plans on cost per year. Mention
  unlimited 5G only if the phone is 5G.
- **Data top-ups** (₹22 / 1 GB / 1 day and similar) only work while a main plan is active.
- **No yearly small-data plan?** (Jio on 2026-12-02 had only the ₹3,599 and ₹3,999 yearly plans.) Also
  compare **voice-only base + data packs when needed**, using `addon_per_year` / `addon_gb_month` in
  the JSON. Jio ₹1,748/336 days + ₹19 packs ≈ ₹2,127/yr, versus ₹189 every 28 days ≈ ₹2,464/yr. The
  official page may not say whether packs work on a voice-only plan. If it doesn't, say so, and have
  the user check their operator's app: it lists the packs allowed on their number. Give the safe plan as
  the fallback.
- Jio's "Calendar Month" validity counts as 30 days in the script.
- Long plans lock in today's price if the operator raises prices during the year.
- "1 Month" and "28 Days" are different: 28-day plans need 13 recharges a year.

## Step 4: Give the answer

Keep it short and in the user's language (Hinglish/Gujarati is fine if they wrote that way).

1. **One pick, bold, with price + validity + what's in it**, and one line on why it fits *their* use.
2. A small table of 4–6 close options: plan, validity, data, per month, **per year**. Put the pick first.
3. **When the pick would be wrong** (one line, e.g. "if she watches reels outside, the 30 GB may run out:
   add a ₹22 pack").
4. **How to recharge:** the operator app or official site, the number, check the state, and check the
   pack details on screen before paying. Payment apps may not show every plan.
5. **After:** check the recharge went through (Airtel `*121#`, Jio `*333#` or the MyJio app, Vi the Vi app),
   and turn on **Wi-Fi Calling** if they have home WiFi.
6. Source line: the official page + state + date checked. Say clearly if anything came from a fallback.

## Never

- Never recommend a plan you haven't seen on the operator's live page without saying it's unverified.
- Never pay, enter card/UPI details, or type an OTP for the user. They pay themselves.
- Never put the phone number in a URL or search query.
- Don't push switching operators. If another operator is much cheaper for their use, mention it once as
  an option (porting takes about a week and is free).

## Afterwards (optional)

If the user recharges and wants a reminder, write a one-line memory note with the plan, the date and the
renewal date (validity from today). Next time, start from that note and re-check live prices.
