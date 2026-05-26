# LNG Shipping Market Data Automation Workbench

I built this because LNG shipping market data automation, Tableau products, and client reporting needs more than a dashboard: it needs a decision artifact that connects source data, analysis, and next actions.

![LNG Shipping Market Data Automation Workbench](docs/images/dashboard.png)

## What this project is

This project is a workbench for LNG shipping market data automation, Tableau products, and client reporting. It uses synthetic but workflow-shaped data to rank shipping route-level risks and convert the output into stakeholder-ready recommendations.

## Data sources

- `entities.csv` - 36 shipping route records
- `daily_metrics.csv` - 5,040 daily operating rows
- `source_events.csv` - 760 event, exception, QA, and stakeholder-request records
- `recommended_actions.csv` - 220 action candidates

## Analysis outputs

- `analysis/executive_findings.md`
- `analysis/analysis_plan.md`
- `analysis/sql_checks.sql`
- `analysis/outputs/priority_queue.csv`

## Recommendation

Use the priority queue to focus stakeholder attention on the shipping route segments where performance upside, measurement risk, and operational readiness overlap.

## Run locally

```bash
python3 -m http.server 4173
```
