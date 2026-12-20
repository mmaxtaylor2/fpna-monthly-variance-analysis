# FP&A Monthly Variance Analysis

A monthly budget vs. actual workflow for a simulated SaaS company: a driver-based budget, a Python variance engine, and a Power BI dashboard that tells management where the EBITDA miss came from and which line items need commentary.

**Tools:** Python (pandas) · Excel · Power BI (DAX)

![Where the EBITDA miss came from](04_dashboards/ytd_variance_by_account.svg)

## The Story (STAR)

**Situation.** Four months into 2025, EBITDA was running behind plan, and the monthly variance review meant checking 20 account-by-month line items by hand.

**Task.** Explain the year-to-date miss in a way management could act on, and cut the review down to the line items that actually matter.

**Action.**
- Built a driver-based budget for subscription revenue and each cost line
- Wrote a variance engine that compares actual to budget for every account and month, signs each result as favorable or unfavorable, and builds the EBITDA bridge
- Added a materiality rule: a line item needs commentary only if it is at least $5,000 or 5% off budget
- Built a two-page Power BI dashboard: the EBITDA bridge, then the monthly detail and commentary list

**Result.**
- **EBITDA landed $53.9K below budget** for January to April ($270.1K actual vs. $324.0K budget).
- **Sales and marketing drove 54% of the miss** ($29.2K), and it ran over plan every month. Revenue was the next largest piece at $11.2K (21%).
- **A revenue beat didn't fix it.** In February revenue came in $8.4K above plan, but S&M overspend still kept EBITDA below budget.
- **Commentary went from 20 line items to 6.** All 6 are revenue or S&M, so the review starts with the two lines that explain three quarters of the miss.

![Monthly revenue vs. S&M variance](04_dashboards/monthly_revenue_vs_sm.svg)

## Dashboard

Dashboard preview, drawn from the same data and measures as the Power BI report in [`04_dashboards/powerbi/`](04_dashboards/powerbi/).

![Ebitda bridge](04_dashboards/powerbi/screenshots/1_ebitda_bridge.png)

![Monthly detail](04_dashboards/powerbi/screenshots/2_monthly_detail.png)

## What the Engine Changes

| Step | By hand | With the engine |
|---|---|---|
| Calculate variances | Formulas rebuilt each month | One script, same rules every month |
| Favorable or unfavorable | Easy to flip the sign on cost lines | Revenue positive, costs negative, so a positive variance is always favorable |
| Decide what to explain | Every line gets a look | Only lines over $5K or 5% are flagged |
| Explain the total | Separate bridge built in a spreadsheet | EBITDA bridge written out automatically |

## How It Works

```bash
pip install openpyxl
python 02_models/variance_engine.py
```

| Folder | What's in it |
|---|---|
| `05_planning_models/` | Budget and actuals workbook, plus the driver-based revenue model |
| `02_models/variance_engine.py` | Variances, materiality flags, EBITDA bridge |
| `03_outputs/` | `variance_detail.csv`, `ebitda_bridge.csv`, `monthly_summary.csv` |
| `04_dashboards/` | Charts and the Power BI project (`powerbi/`). Open the `.pbip` in Power BI Desktop and refresh |

![Driver-based plan forecast](04_dashboards/driver_based_forecast.svg)

## Notes

- The company and its figures are simulated.
- The $5K or 5% materiality rule is a common FP&A convention. It's set at the top of the engine and easy to change.

## Pipeline

```mermaid
flowchart LR
    A["Variance Engine.xlsx<br/>budget + actuals"] --> B["variance_engine.py"]
    B --> C{"Materiality<br/>$5K or 5%"}
    C -->|flagged| D["Commentary list<br/>6 of 20 lines"]
    B --> E["EBITDA bridge"]
    B --> F["Monthly summary"]
    D --> G["Power BI<br/>bridge + monthly detail"]
    E --> G
    F --> G
```

**Skills:** FP&A · budget vs. actual · variance analysis · driver-based planning · Python · Power BI · DAX
