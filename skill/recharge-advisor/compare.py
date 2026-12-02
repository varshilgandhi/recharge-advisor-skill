#!/usr/bin/env python3
"""Compare prepaid recharge plans on true yearly cost.

Input JSON: a list of plans read from the operator's LIVE official page.
  [
    {"price": 2249, "days": 365, "data_gb_total": 30, "note": "unlimited calls, 100 SMS/day"},
    {"price": 299,  "days": 28,  "data_gb_per_day": 1},
    {"price": 1849, "days": 365, "data_gb_total": 0, "note": "TRAI voice + SMS only"},
    {"price": 449,  "days": 28,  "unlimited_data": true}
  ]
"days" is validity in days ("1 Month" / "Calendar Month" count as 30).
Use data_gb_total, data_gb_per_day or unlimited_data (omit all three = no data).
Base plan + top-ups: add "addon_per_year" (rupees of data packs a year, e.g. 12 x ₹19 = 228) and
"addon_gb_month" (data those packs give per month). Mark it in "note" if the operator's page didn't
confirm that the packs work on that base plan.

Usage: compare.py plans.json [--need-gb-month N]
"""
import argparse
import json
import sys


def monthly_gb(p):
    if p.get("unlimited_data"):
        return float("inf")
    if p.get("data_gb_per_day"):
        return p["data_gb_per_day"] * 30
    total = p.get("data_gb_total") or 0
    return total * 30 / p["days"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plans")
    ap.add_argument("--need-gb-month", type=float, default=None,
                    help="mobile data the person needs per month; plans below it are marked")
    a = ap.parse_args()

    with open(a.plans) as f:
        plans = json.load(f)
    if not isinstance(plans, list) or not plans:
        sys.exit("plans file must be a non-empty JSON list")

    rows = []
    for p in plans:
        if not p.get("price") or not p.get("days"):
            sys.exit(f"plan missing price or days: {p}")
        addon = p.get("addon_per_year", 0)
        per_day = p["price"] / p["days"] + addon / 365
        gbm = monthly_gb(p) + p.get("addon_gb_month", 0)
        label = f"{p['price']}+packs" if addon else str(p["price"])
        rows.append({
            "price": label,
            "days": p["days"],
            "per_month": per_day * 30,
            "per_year": per_day * 365,
            "recharges_year": 365 / p["days"],
            "gb_month": gbm,
            "enough": None if a.need_gb_month is None else gbm >= a.need_gb_month,
            "note": p.get("note", ""),
        })

    rows.sort(key=lambda r: r["per_year"])

    def gb(r):
        if r["gb_month"] == float("inf"):
            return "unlimited"
        return "none" if r["gb_month"] == 0 else f"{r['gb_month']:.1f}"

    head = f"{'Plan':>13} {'Days':>5} {'/month':>8} {'/year':>8} {'Recharges/yr':>13} {'GB/month':>10}"
    if a.need_gb_month is not None:
        head += f" {'Enough data?':>13}"
    print(head + "  Note")
    for r in rows:
        line = (f"{'₹' + r['price']:>13} {r['days']:>5} {'₹%.0f' % r['per_month']:>8} {'₹%.0f' % r['per_year']:>8}"
                f" {r['recharges_year']:>13.1f} {gb(r):>10}")
        if a.need_gb_month is not None:
            line += f" {'yes' if r['enough'] else 'NO':>13}"
        print(line + "  " + r["note"])

    if a.need_gb_month is not None:
        ok = [r for r in rows if r["enough"]]
        if ok:
            print(f"\nCheapest per year that covers {a.need_gb_month} GB/month: ₹{ok[0]['price']} "
                  f"({ok[0]['days']} days, ₹{ok[0]['per_year']:.0f}/year)")
        else:
            print(f"\nNo plan covers {a.need_gb_month} GB/month; add data packs or look at bigger plans.")


if __name__ == "__main__":
    main()
