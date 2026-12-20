# FP&A Monthly Variance Analysis

**Skills:** Python (pandas) · Excel · Power BI (DAX) · budget vs. actual · variance analysis · driver-based planning

**Keywords:** Budget vs. actual · Variance analysis · Month-end close · Management reporting · KPI dashboards

I built this to automate the monthly budget vs. actual review for a simulated SaaS company. A Python engine compares every account and month to budget, builds the EBITDA bridge, and flags only the lines that need commentary, instead of checking all 20 by hand.

![EBITDA bridge](04_dashboards/powerbi/screenshots/1_ebitda_bridge.png)

**What I found**
- EBITDA came in $53.9K below budget for January to April ($270.1K vs. $324.0K).
- Sales and marketing drove 54% of the miss ($29.2K) and ran over plan every month. Revenue was next at $11.2K (21%).
- February revenue beat plan by $8.4K, but S&M overspend still kept EBITDA below budget.
- The materiality rule ($5K or 5%) cut commentary from 20 line items to 6, all revenue or S&M.

![Monthly detail](04_dashboards/powerbi/screenshots/2_monthly_detail.png)

The dashboard pages are previews drawn from the same data and measures as the Power BI report in [`04_dashboards/powerbi/`](04_dashboards/powerbi/).

**Run it:** `pip install openpyxl`, then `python 02_models/variance_engine.py`. Outputs land in `03_outputs/`. For Power BI, open the `.pbip` in `04_dashboards/powerbi/` and refresh.

**Notes:** The company and its figures are simulated. Revenue is positive and costs negative, so a positive variance is always favorable. The materiality threshold is set at the top of the engine.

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
