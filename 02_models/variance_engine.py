"""Monthly budget vs. actual variance engine.

Reads the planning workbook in 05_planning_models/, calculates variances for every
account and month, flags which ones are big enough to need commentary, and builds
the year-to-date EBITDA bridge.

Sign convention: revenue is positive, costs are negative, so a positive variance is
always favorable to EBITDA.

Writes to 03_outputs/:
  variance_detail.csv   every account and month, with flags and driver notes
  ebitda_bridge.csv     budget EBITDA -> each account's variance -> actual EBITDA
  monthly_summary.csv   EBITDA, revenue and S&M variance by month
"""
from pathlib import Path
import csv

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
WORKBOOK = ROOT / "05_planning_models" / "Monthly Variance Analysis Engine.xlsx"
OUT = ROOT / "03_outputs"

# A variance needs commentary if it is at least $5,000 OR at least 5% of budget.
MATERIAL_PCT = 0.05
MATERIAL_USD = 5000

SHORT = {"Subscription Revenue": "Revenue", "COGS": "COGS", "Sales & Marketing Expense": "Sales & Marketing",
         "R&D Expense": "R&D", "G&A Expense": "G&A"}
ORDER = list(SHORT.values())


def load(sheet):
    out, cat = {}, {}
    for r in wb[sheet].iter_rows(min_row=2, values_only=True):
        if r[0] is None or r[3] is None:
            continue
        acct = SHORT[r[1].strip()]
        out[(r[0].strftime("%Y-%m"), acct)] = float(r[3])
        cat[acct] = r[2].strip()
    return out, cat


def notes():
    n = {}
    for r in wb["Variance_Calc"].iter_rows(min_row=2, values_only=True):
        if r[0] is not None and r[6]:
            n[(r[0].strftime("%Y-%m"), r[1].strip())] = r[6].strip()
    return n


wb = openpyxl.load_workbook(WORKBOOK, data_only=True)


def main():
    budget, cat = load("Budget_Long")
    actual, _ = load("Actuals_Long")
    drivers = notes()
    months = sorted({m for m, _ in budget})

    rows = []
    for m in months:
        for a in ORDER:
            b, act = budget[(m, a)], actual[(m, a)]
            var = act - b
            pct = var / abs(b)
            material = abs(pct) >= MATERIAL_PCT or abs(var) >= MATERIAL_USD
            long_name = next(k for k, v in SHORT.items() if v == a)
            rows.append(dict(month=m + "-01", account=a, category=cat[a], budget=b, actual=act, variance=var,
                             variance_pct=round(pct, 4), result="Favorable" if var >= 0 else "Unfavorable",
                             needs_commentary="Yes" if material else "No",
                             driver=drivers.get((m, long_name), "")))
        # EBITDA line for the month
        eb = sum(budget[(m, a)] for a in ORDER)
        ea = sum(actual[(m, a)] for a in ORDER)
        rows.append(dict(month=m + "-01", account="EBITDA", category="EBITDA", budget=eb, actual=ea, variance=ea - eb,
                         variance_pct=round((ea - eb) / abs(eb), 4), result="Favorable" if ea >= eb else "Unfavorable",
                         needs_commentary="", driver=drivers.get((m, "EBITDA"), "")))

    with open(OUT / "variance_detail.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # Year-to-date EBITDA bridge
    ytd = {a: sum(r["variance"] for r in rows if r["account"] == a) for a in ORDER}
    eb = sum(r["budget"] for r in rows if r["account"] == "EBITDA")
    ea = sum(r["actual"] for r in rows if r["account"] == "EBITDA")
    with open(OUT / "ebitda_bridge.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "sort", "amount", "share_of_miss"])
        w.writerow(["Budget EBITDA", 0, eb, ""])
        for i, a in enumerate(sorted(ORDER, key=lambda a: ytd[a]), 1):
            w.writerow([a, i, ytd[a], round(ytd[a] / (ea - eb), 4)])
        w.writerow(["Actual EBITDA", 9, ea, ""])

    with open(OUT / "monthly_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "ebitda_variance", "revenue_variance", "sm_variance"])
        for m in months:
            g = {r["account"]: r["variance"] for r in rows if r["month"] == m + "-01"}
            w.writerow([m + "-01", g["EBITDA"], g["Revenue"], g["Sales & Marketing"]])

    lines = [r for r in rows if r["account"] != "EBITDA"]
    flagged = [r for r in lines if r["needs_commentary"] == "Yes"]
    print(f"YTD EBITDA: budget ${eb:,.0f}, actual ${ea:,.0f}, variance ${ea - eb:,.0f}")
    for a in sorted(ORDER, key=lambda a: ytd[a]):
        print(f"  {a:18s} ${ytd[a]:>10,.0f}  {ytd[a] / (ea - eb):.0%} of the miss")
    print(f"Line items reviewed: {len(lines)}; needing commentary: {len(flagged)}")
    for r in flagged:
        print(f"  {r['month'][:7]} {r['account']:18s} ${r['variance']:>9,.0f} ({r['variance_pct']:.1%})")


if __name__ == "__main__":
    main()
