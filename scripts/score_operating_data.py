import csv
import json
import math
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
ANALYSIS_DIR = ROOT / "analysis"

random.seed(42)

ROUTES = [
    ("LNG001", "Sabine Pass to Zeebrugge", "Atlantic", "US Gulf", "Europe", "Portfolio Data"),
    ("LNG002", "Corpus Christi to Isle of Grain", "Atlantic", "US Gulf", "Europe", "Portfolio Data"),
    ("LNG003", "Freeport to Montoir", "Atlantic", "US Gulf", "Europe", "Market Analytics"),
    ("LNG004", "Cameron to Bilbao", "Atlantic", "US Gulf", "Europe", "Market Analytics"),
    ("LNG005", "Plaquemines to Gate", "Atlantic", "US Gulf", "Europe", "Editorial"),
    ("LNG006", "Qatar Ras Laffan to Dahej", "Middle East", "Qatar", "India", "Portfolio Data"),
    ("LNG007", "Qatar Ras Laffan to South Hook", "Middle East", "Qatar", "Europe", "Market Analytics"),
    ("LNG008", "Qatar Ras Laffan to Futtsu", "Middle East", "Qatar", "Japan", "Editorial"),
    ("LNG009", "Oman Qalhat to Hazira", "Middle East", "Oman", "India", "Portfolio Data"),
    ("LNG010", "Nigeria Bonny to Fos Cavaou", "Atlantic", "West Africa", "Europe", "Editorial"),
    ("LNG011", "Angola LNG to Tianjin", "Atlantic", "West Africa", "China", "Market Analytics"),
    ("LNG012", "Yamal LNG to Zeebrugge", "Arctic", "Russia", "Europe", "Portfolio Data"),
    ("LNG013", "Snohvit to Klaipeda", "Atlantic", "Norway", "Baltic", "Editorial"),
    ("LNG014", "Peru LNG to Manzanillo", "Pacific", "Peru", "Mexico", "Portfolio Data"),
    ("LNG015", "Trinidad Point Fortin to Everett", "Atlantic", "Caribbean", "US Northeast", "Market Analytics"),
    ("LNG016", "Bintulu to Incheon", "Pacific", "Malaysia", "Korea", "Editorial"),
    ("LNG017", "Bintulu to Guangdong Dapeng", "Pacific", "Malaysia", "China", "Portfolio Data"),
    ("LNG018", "Tangguh to Sodegaura", "Pacific", "Indonesia", "Japan", "Market Analytics"),
    ("LNG019", "Ichthys to Futtsu", "Pacific", "Australia", "Japan", "Editorial"),
    ("LNG020", "Gorgon to Pyeongtaek", "Pacific", "Australia", "Korea", "Portfolio Data"),
    ("LNG021", "Wheatstone to Shanghai", "Pacific", "Australia", "China", "Market Analytics"),
    ("LNG022", "Prelude FLNG to Taiwan CPC", "Pacific", "Australia", "Taiwan", "Editorial"),
    ("LNG023", "PNG LNG to Osaka", "Pacific", "Papua New Guinea", "Japan", "Portfolio Data"),
    ("LNG024", "Sakhalin to Himeji", "Pacific", "Russia Far East", "Japan", "Market Analytics"),
    ("LNG025", "Mozambique Area 1 to Jebel Ali", "Indian Ocean", "East Africa", "Middle East", "Portfolio Data"),
    ("LNG026", "Egypt Idku to Rovigo", "Mediterranean", "Egypt", "Italy", "Editorial"),
    ("LNG027", "Algeria Arzew to Cartagena", "Mediterranean", "Algeria", "Spain", "Market Analytics"),
    ("LNG028", "US Gulf reload to Bahia Blanca", "Atlantic", "US Gulf", "Argentina", "Portfolio Data"),
    ("LNG029", "Qatar Ras Laffan to Kuwait Mina", "Middle East", "Qatar", "Kuwait", "Editorial"),
    ("LNG030", "Gladstone to Jiangsu Rudong", "Pacific", "Australia", "China", "Portfolio Data"),
    ("LNG031", "Sabine Pass to Tianjin", "Pacific", "US Gulf", "China", "Market Analytics"),
    ("LNG032", "Corpus Christi to Pyeongtaek", "Pacific", "US Gulf", "Korea", "Editorial"),
    ("LNG033", "Cove Point to Dunkerque", "Atlantic", "US East Coast", "Europe", "Portfolio Data"),
    ("LNG034", "Qatar Ras Laffan to Milford Haven", "Middle East", "Qatar", "UK", "Market Analytics"),
    ("LNG035", "Bintulu to Map Ta Phut", "Pacific", "Malaysia", "Thailand", "Editorial"),
    ("LNG036", "Gorgon to Singapore SLNG", "Pacific", "Australia", "Singapore", "Portfolio Data"),
]

SOURCE_SYSTEMS = ["Baltic LNG index", "broker fixture sheet", "AIS position feed", "port lineup", "JODI demand pull", "JKM/TTF price deck"]
EVENT_TYPES = ["late fixture", "AIS gap", "port congestion update", "broker revision", "tableau refresh miss", "price deck restatement", "manual override"]
ACTION_TYPES = ["validate source", "automate pull", "repair SQL model", "publish daily note", "refresh Tableau extract", "document metric definition"]


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def money(value):
    return f"${value:,.0f}"


def pct(value):
    return f"{value:.1f}%"


def make_entities():
    entities = []
    for index, (entity_id, route_name, basin, load_region, discharge_region, owner) in enumerate(ROUTES, start=1):
        base_rate = 61000 + (index % 7) * 4200 + random.randint(-3500, 5000)
        distance = 3600 + (index % 9) * 820 + random.randint(0, 480)
        strategic_tier = "Core" if index in [1, 2, 6, 7, 19, 20, 30, 31, 32, 34] else "Watch" if index % 4 == 0 else "Coverage"
        entities.append(
            {
                "entity_id": entity_id,
                "route_name": route_name,
                "basin": basin,
                "load_region": load_region,
                "discharge_region": discharge_region,
                "market_owner": owner,
                "strategic_tier": strategic_tier,
                "base_spot_rate_usd_day": base_rate,
                "distance_nm": distance,
                "primary_source_system": SOURCE_SYSTEMS[index % len(SOURCE_SYSTEMS)],
            }
        )
    return entities


def make_daily_metrics(entities):
    rows = []
    start = date(2026, 1, 1)
    for day in range(140):
        current_date = start + timedelta(days=day)
        seasonal = math.sin(day / 16) * 9
        for entity in entities:
            route_num = int(entity["entity_id"].replace("LNG", ""))
            rate = float(entity["base_spot_rate_usd_day"]) + seasonal * 900 + random.randint(-7600, 9800)
            congestion = max(1.0, min(10.0, 2.8 + (route_num % 6) * 0.65 + random.random() * 2.8 + max(seasonal, 0) / 8))
            source_completeness = max(79.0, min(99.6, 96.5 - congestion * 1.2 - random.random() * 4 + (route_num % 5)))
            validation_exceptions = max(0, int((100 - source_completeness) / 4 + random.random() * 3 + (1 if route_num in [7, 12, 21, 31] else 0)))
            tableau_latency = max(6, int(18 + congestion * 7 + validation_exceptions * 5 + random.randint(-5, 18)))
            market_move = max(0.1, abs(random.gauss(5.8 + (route_num % 4), 2.4)))
            report_readiness = max(55.0, min(99.0, source_completeness - validation_exceptions * 2.5 - tableau_latency / 30))
            rows.append(
                {
                    "date": current_date.isoformat(),
                    "entity_id": entity["entity_id"],
                    "spot_rate_usd_day": round(rate, 0),
                    "netback_spread_usd_mmbtu": round(random.gauss(1.45 + seasonal / 50 + route_num % 3 * 0.18, 0.55), 2),
                    "cargo_count": max(0, int(random.gauss(3 + route_num % 4, 1.4))),
                    "port_congestion_index": round(congestion, 1),
                    "source_completeness_pct": round(source_completeness, 1),
                    "validation_exceptions": validation_exceptions,
                    "tableau_extract_latency_min": tableau_latency,
                    "market_move_pct": round(market_move, 1),
                    "report_readiness_score": round(report_readiness, 1),
                }
            )
    return rows


def make_source_events(entities):
    rows = []
    start = date(2026, 1, 1)
    event_id = 1
    for _ in range(840):
        entity = random.choice(entities)
        event_type = random.choice(EVENT_TYPES)
        severity = random.choices(["Low", "Medium", "High", "Critical"], weights=[28, 39, 25, 8])[0]
        severity_factor = {"Low": 0.45, "Medium": 0.8, "High": 1.25, "Critical": 1.75}[severity]
        event_date = start + timedelta(days=random.randint(0, 139))
        estimated_impact = random.randint(9000, 78000) * severity_factor
        rows.append(
            {
                "event_id": f"EV{event_id:04d}",
                "event_date": event_date.isoformat(),
                "entity_id": entity["entity_id"],
                "event_type": event_type,
                "severity": severity,
                "source_system": random.choice(SOURCE_SYSTEMS),
                "estimated_impact_usd": round(estimated_impact, 0),
                "resolution_status": random.choices(["Open", "In Review", "Resolved", "Accepted"], weights=[20, 26, 42, 12])[0],
            }
        )
        event_id += 1
    return rows


def make_actions(entities):
    rows = []
    for action_id in range(1, 261):
        entity = random.choice(entities)
        action_type = random.choice(ACTION_TYPES)
        effort = random.randint(3, 36)
        expected_lift = max(1.5, min(28.0, random.gauss(11.5, 5.5) + (6 if "automate" in action_type else 0)))
        rows.append(
            {
                "action_id": f"ACT{action_id:04d}",
                "entity_id": entity["entity_id"],
                "action_type": action_type,
                "owner": random.choice(["Data Analyst", "Market Editor", "Tableau Owner", "Database Steward"]),
                "effort_hours": effort,
                "expected_lift_pct": round(expected_lift, 1),
                "status": random.choices(["Ready", "In Review", "Queued", "Complete"], weights=[34, 28, 24, 14])[0],
            }
        )
    return rows


def summarize(entities, daily_rows, events, actions):
    daily = defaultdict(list)
    for row in daily_rows:
        daily[row["entity_id"]].append(row)

    events_by_entity = defaultdict(list)
    for event in events:
        events_by_entity[event["entity_id"]].append(event)

    actions_by_entity = defaultdict(list)
    for action in actions:
        actions_by_entity[action["entity_id"]].append(action)

    entity_lookup = {entity["entity_id"]: entity for entity in entities}
    priority_rows = []
    for entity_id, rows in daily.items():
        avg_rate = sum(float(row["spot_rate_usd_day"]) for row in rows) / len(rows)
        avg_congestion = sum(float(row["port_congestion_index"]) for row in rows) / len(rows)
        avg_completeness = sum(float(row["source_completeness_pct"]) for row in rows) / len(rows)
        avg_readiness = sum(float(row["report_readiness_score"]) for row in rows) / len(rows)
        avg_latency = sum(float(row["tableau_extract_latency_min"]) for row in rows) / len(rows)
        validation_count = sum(int(row["validation_exceptions"]) for row in rows)
        event_impact = sum(float(event["estimated_impact_usd"]) for event in events_by_entity[entity_id])
        open_events = sum(1 for event in events_by_entity[entity_id] if event["resolution_status"] in ["Open", "In Review"])
        ready_actions = [action for action in actions_by_entity[entity_id] if action["status"] in ["Ready", "In Review"]]
        action_lift = sum(float(action["expected_lift_pct"]) for action in ready_actions) / max(1, len(ready_actions))
        automation_score = min(100, 45 + len(ready_actions) * 5 + action_lift * 1.8 - avg_latency / 5)
        priority_score = (
            (100 - avg_readiness) * 0.28
            + avg_congestion * 4.8
            + validation_count / 24
            + open_events * 1.9
            + event_impact / 105000
            + max(0, 100 - automation_score) * 0.22
        )
        primary_gap = "Validation" if validation_count > 430 else "Tableau latency" if avg_latency > 70 else "Market coverage" if open_events > 12 else "Automation"
        next_move = {
            "Validation": "Reconcile broker, AIS, and port lineup fields before the daily note is published.",
            "Tableau latency": "Move extract refresh logic into a scheduled SQL/Python job with owner alerts.",
            "Market coverage": "Add an editorial review flag for open source events before client distribution.",
            "Automation": "Convert recurring manual checks into a reusable Python validation rule.",
        }[primary_gap]
        entity = entity_lookup[entity_id]
        priority_rows.append(
            {
                "entity_id": entity_id,
                "route_name": entity["route_name"],
                "basin": entity["basin"],
                "market_owner": entity["market_owner"],
                "avg_spot_rate_usd_day": round(avg_rate, 0),
                "avg_congestion_index": round(avg_congestion, 1),
                "source_completeness_pct": round(avg_completeness, 1),
                "validation_exceptions": validation_count,
                "open_event_count": open_events,
                "event_impact_usd": round(event_impact, 0),
                "avg_tableau_latency_min": round(avg_latency, 1),
                "report_readiness_score": round(avg_readiness, 1),
                "automation_score": round(automation_score, 1),
                "priority_score": round(priority_score, 1),
                "primary_gap": primary_gap,
                "recommended_next_move": next_move,
            }
        )

    priority_rows.sort(key=lambda row: row["priority_score"], reverse=True)
    for rank, row in enumerate(priority_rows, start=1):
        row["priority_rank"] = rank

    basin_rollup = []
    by_basin = defaultdict(list)
    for row in priority_rows:
        by_basin[row["basin"]].append(row)
    for basin, rows in sorted(by_basin.items()):
        basin_rollup.append(
            {
                "basin": basin,
                "route_count": len(rows),
                "avg_priority_score": round(sum(row["priority_score"] for row in rows) / len(rows), 1),
                "avg_report_readiness_score": round(sum(row["report_readiness_score"] for row in rows) / len(rows), 1),
                "open_events": sum(row["open_event_count"] for row in rows),
                "validation_exceptions": sum(row["validation_exceptions"] for row in rows),
            }
        )
    basin_rollup.sort(key=lambda row: row["avg_priority_score"], reverse=True)

    validation_queue = sorted(
        [
            {
                "priority_rank": row["priority_rank"],
                "entity_id": row["entity_id"],
                "route_name": row["route_name"],
                "primary_gap": row["primary_gap"],
                "source_completeness_pct": row["source_completeness_pct"],
                "validation_exceptions": row["validation_exceptions"],
                "open_event_count": row["open_event_count"],
                "recommended_next_move": row["recommended_next_move"],
            }
            for row in priority_rows
        ],
        key=lambda row: (row["source_completeness_pct"], -row["validation_exceptions"]),
    )[:18]

    tableau_health = sorted(
        [
            {
                "entity_id": row["entity_id"],
                "route_name": row["route_name"],
                "avg_tableau_latency_min": row["avg_tableau_latency_min"],
                "report_readiness_score": row["report_readiness_score"],
                "automation_score": row["automation_score"],
                "subscription_status": "At risk" if row["avg_tableau_latency_min"] > 76 or row["report_readiness_score"] < 82 else "Watch" if row["avg_tableau_latency_min"] > 64 else "Healthy",
            }
            for row in priority_rows
        ],
        key=lambda row: (row["subscription_status"] != "At risk", -row["avg_tableau_latency_min"]),
    )

    latest_date = max(row["date"] for row in daily_rows)
    latest_rows = [row for row in daily_rows if row["date"] == latest_date]
    daily_report = sorted(
        [
            {
                "report_date": latest_date,
                "entity_id": row["entity_id"],
                "route_name": entity_lookup[row["entity_id"]]["route_name"],
                "spot_rate_usd_day": row["spot_rate_usd_day"],
                "netback_spread_usd_mmbtu": row["netback_spread_usd_mmbtu"],
                "cargo_count": row["cargo_count"],
                "market_move_pct": row["market_move_pct"],
                "report_readiness_score": row["report_readiness_score"],
            }
            for row in latest_rows
        ],
        key=lambda row: float(row["market_move_pct"]),
        reverse=True,
    )[:14]

    top = priority_rows[0]
    summary = {
        "portfolio": {
            "route_count": len(entities),
            "daily_metric_rows": len(daily_rows),
            "source_event_rows": len(events),
            "action_rows": len(actions),
            "avg_report_readiness_score": round(sum(row["report_readiness_score"] for row in priority_rows) / len(priority_rows), 1),
            "open_event_count": sum(row["open_event_count"] for row in priority_rows),
            "validation_exceptions": sum(row["validation_exceptions"] for row in priority_rows),
            "tableau_at_risk_count": sum(1 for row in tableau_health if row["subscription_status"] == "At risk"),
        },
        "top_route": top,
        "gap_mix": Counter(row["primary_gap"] for row in priority_rows),
        "basin_rollup": basin_rollup,
    }

    app_payload = {
        "summary": summary,
        "priorityQueue": priority_rows[:12],
        "validationQueue": validation_queue,
        "tableauHealth": tableau_health[:12],
        "dailyReport": daily_report,
        "basinRollup": basin_rollup,
    }

    return priority_rows, validation_queue, tableau_health, daily_report, basin_rollup, summary, app_payload


def write_docs(summary):
    top = summary["top_route"]
    readme = f"""# LNG Shipping Market Data Automation Workbench

An interactive data operations portfolio artifact for a global LNG and shipping market data team. The workbench shows how an analyst can maintain route-level market databases, validate source records, automate recurring checks, prepare daily LNG shipping reports, and keep Tableau subscription products ready for client delivery.

## What this project is

This workbench models a daily LNG shipping market data operation. Route-level market metrics are collected, validated, scored, and turned into an analyst-ready queue for publication and client deliverables. The artifact is synthetic, but the workflow mirrors the operating problem: protect database accuracy, validate market data before publication, manage Tableau readiness, automate manual checks, and produce concise market analysis.

## What This Project Demonstrates

- **SQL-ready data modeling:** Route, daily metric, source event, action, Tableau health, and daily report outputs are built at explicit grains and documented in `data_dictionary.md`.
- **Python automation:** `scripts/score_operating_data.py` regenerates source data, scored analysis outputs, app JSON, SQL examples, findings, and status notes.
- **Data cleaning and validation:** The priority queue ranks routes by source completeness, validation exceptions, open source events, market impact, and automation opportunity.
- **Tableau subscription support:** The app includes extract latency and readiness surfaces for recurring client-facing reporting products.
- **LNG market context:** Routes, export basins, import regions, netback spreads, spot charter rates, cargo counts, and port congestion are modeled explicitly.

## Screenshots

![Ranked LNG route priority queue](docs/images/priority.png)

The priority surface ranks LNG shipping routes by publication readiness, source integrity, market impact, open events, Tableau latency, and automation opportunity.

![Validation queue for source reconciliation](docs/images/validation.png)

The validation surface identifies the source records, broker revisions, AIS gaps, price restatements, and manual checks that should be reconciled before daily publication.

![Tableau subscription health monitor](docs/images/tableau.png)

The Tableau surface shows extract latency and report readiness risk for subscription products that depend on refreshed LNG route datasets.

## Data Strategy

All data is deterministic synthetic data. It does not represent real company, client, vessel, broker, subscription, trade, or proprietary market data.

The synthetic data is modeled on public LNG market structure and common market-data operations patterns:

- Route dimensions reflect major LNG export basins and import regions, including the US Gulf, Qatar, Australia, West Africa, Europe, Japan, Korea, China, India, and Southeast Asia.
- Daily market metrics model spot-rate style measures, netback spreads, cargo counts, port congestion, source completeness, validation exceptions, Tableau extract latency, and report readiness.
- Source events model issues an analyst would triage in a market-data workflow: late fixtures, AIS gaps, port lineup updates, broker revisions, Tableau refresh misses, price deck restatements, and manual overrides.
- Recommended actions model the operating backlog: source validation, Python automation, SQL model repair, Tableau extract refresh, metric documentation, and daily note publication.
- The generator uses a fixed random seed plus transparent formulas so the same dataset and analysis outputs can be reproduced.

Public LNG references such as industry annual reports, energy agency market reports, and government natural gas data shaped the route, basin, and market-signal structure. Private fixtures, broker sheets, subscription usage data, and internal validation queues are synthesized because those production datasets are not public.

## Analysis Logic

The priority score is intentionally explainable rather than a black-box model. It combines:

- Lower daily report readiness.
- Higher port congestion.
- More validation exceptions.
- More open source events.
- Higher modeled market-data impact.
- Lower automation readiness.

This mirrors the kind of scoring an analyst can defend in an editorial, research, or client-delivery review.

## Project Files

- `index.html` and `src/` contain the data-driven workbench.
- `data/` contains synthetic route, daily metric, source event, and action candidate data.
- `analysis/outputs/` contains the scored queues, Tableau health view, daily market report extract, basin rollup, summary JSON, and app payload.
- `analysis/sql_checks.sql` contains SQL-style checks for publication readiness, open source events, Tableau health, and automation backlog review.
- `analysis/executive_findings.md` summarizes the current readout.
- `data_dictionary.md` documents each dataset and output.
- `scripts/score_operating_data.py` regenerates the data, outputs, app payload, and docs.
- `scripts/capture_screenshots.mjs` captures the README screenshots.

## Current readout

The top route is **{top["route_name"]}** with a priority score of **{top["priority_score"]}**. Portfolio readiness is **{summary["portfolio"]["avg_report_readiness_score"]}**, with **{summary["portfolio"]["open_event_count"]}** open or in-review source events and **{summary["portfolio"]["tableau_at_risk_count"]}** Tableau subscriptions at risk.

## Run Locally

```bash
npm install
npm run analyze
npm start
```

Then open `http://127.0.0.1:4173`.

To refresh screenshots while the local server is running:

```bash
npm run screenshots
```

## Scope

This is a public static portfolio artifact, not a production LNG market data platform. It does not connect to live AIS feeds, broker sheets, price vendors, Tableau Server, SQL Server, Snowflake, Excel workbooks, email publishing tools, client subscriptions, or private market data. It shows how a data analyst can structure repeatable LNG market data validation, SQL-ready datasets, Tableau readiness monitoring, and daily report support in a defensible workflow.
"""
    (ROOT / "README.md").write_text(readme)

    status = f"""# Status

- Project: LNG Shipping Market Data Automation Workbench
- GitHub: https://github.com/Saurav-Kanegaonkar/LNG-Shipping-Market-Data-Automation-Workbench
- Status: upgraded through the Portfolio Artifact Upgrade Workflow
- Resume Link Ready: Yes
- Target role: Data Analyst, LNG and shipping market data
- Last update: Rebuilt as a SQL, Python, Tableau, Excel-ready, data validation, and LNG market reporting artifact with three documented surfaces.

## Verification

- `npm run analyze` regenerates source data, analysis outputs, app payload, docs, and status files.
- `npm start` serves the static dashboard on port 4173.
- `npm run screenshots` captures README screenshots for the priority, validation, and Tableau surfaces.
"""
    (ROOT / "STATUS.md").write_text(status)

    findings = f"""# Executive Findings

## What I analyzed

I modeled {summary["portfolio"]["daily_metric_rows"]:,} LNG route-day records, {summary["portfolio"]["source_event_rows"]:,} source events, and {summary["portfolio"]["action_rows"]:,} action candidates across {summary["portfolio"]["route_count"]} shipping routes.

## Findings

- **Highest priority route:** {top["route_name"]} ranks first with a priority score of {top["priority_score"]}, {top["validation_exceptions"]} validation exceptions, and {money(top["event_impact_usd"])} in modeled market-data impact.
- **Publication risk:** Portfolio report readiness is {summary["portfolio"]["avg_report_readiness_score"]}, which means recurring daily market notes need validation checks before client distribution.
- **Tableau risk:** {summary["portfolio"]["tableau_at_risk_count"]} subscription routes are at risk from extract latency or low readiness.
- **Operating pattern:** The largest queue drivers are validation gaps, Tableau latency, open source events, and manual checks that can be converted into SQL/Python rules.

## Recommendation

Prioritize the top validation queue before adding new dashboards. The fastest improvement is to reconcile broker fixture, AIS, port lineup, and price-deck fields, then automate the recurring checks that block the daily LNG market report.
"""
    (ANALYSIS_DIR / "executive_findings.md").write_text(findings)

    plan = """# Analysis Plan

1. Normalize route, source event, daily market metric, and action candidate tables at explicit grains.
2. Calculate route-level averages for spot rates, netback spreads, source completeness, validation exceptions, Tableau latency, and report readiness.
3. Join open source events and action candidates to route metrics.
4. Score priority by publication readiness, source integrity, market impact, open events, and automation opportunity.
5. Produce analyst-ready outputs for daily market reporting, Tableau subscription monitoring, validation triage, and basin-level review.
"""
    (ANALYSIS_DIR / "analysis_plan.md").write_text(plan)

    data_readme = """# Data Sources

Synthetic source-style data for an LNG and shipping market data analyst workflow.

- `entities.csv`: Route dimension with basin, load/discharge regions, owner, strategic tier, base spot rate, distance, and primary source system.
- `daily_metrics.csv`: Route-day data for spot rates, netback spreads, cargo counts, port congestion, source completeness, validation exceptions, Tableau extract latency, market movement, and report readiness.
- `source_events.csv`: Source exceptions, broker revisions, AIS gaps, price restatements, refresh misses, and manual overrides.
- `recommended_actions.csv`: Candidate actions with owner, effort, expected lift, and status.

## Synthetic Generation Notes

All files are deterministic synthetic data generated by `scripts/score_operating_data.py` with a fixed random seed. They do not represent real company, client, vessel, broker, subscription, trade, or proprietary market data.

The generator models common LNG market-data structures:

- 36 route records across export basins, load regions, discharge regions, market owners, strategic tiers, base spot rates, distance bands, and primary source systems.
- 140 daily observations per route for spot-rate style measures, netback spreads, cargo counts, port congestion, source completeness, validation exceptions, Tableau extract latency, market movement, and report readiness.
- 840 source events with severity, source system, impact, and resolution status.
- 260 action candidates with effort, expected lift, owner, and workflow status.

The values are shaped by route attributes, seasonal variation, congestion, completeness penalties, validation pressure, and extract latency. The purpose is to support a public portfolio artifact that demonstrates SQL, Python, Tableau readiness, data cleaning, validation, and daily LNG market reporting logic.
"""
    (DATA_DIR / "README.md").write_text(data_readme)

    dictionary = """# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `data/entities.csv` | LNG shipping route | Route dimension, basin, regions, owner, strategic tier, base rate, distance, and primary source system. |
| `data/daily_metrics.csv` | Route x day | Market, quality, validation, and Tableau latency metrics used for daily reporting and scoring. |
| `data/source_events.csv` | Source event | Exceptions, restatements, source gaps, and refresh misses that affect market data reliability. |
| `data/recommended_actions.csv` | Action candidate | Validation, automation, SQL, Tableau, and editorial actions with effort and expected lift. |
| `analysis/outputs/priority_queue.csv` | Route | Ranked operating queue for route-level review. |
| `analysis/outputs/validation_queue.csv` | Route | Source validation triage view for data cleaning and publication readiness. |
| `analysis/outputs/tableau_subscription_health.csv` | Route | Tableau extract latency and subscription risk surface. |
| `analysis/outputs/daily_market_report.csv` | Route x latest day | Daily LNG market report rows for editorial/client distribution. |
| `analysis/outputs/basin_rollup.csv` | Basin | Basin-level summary for market review. |
| `analysis/outputs/app_payload.json` | App payload | Static dashboard data generated by the same scoring pipeline. |
"""
    (ROOT / "data_dictionary.md").write_text(dictionary)

    sql = """-- LNG shipping market data checks for analyst review.

-- 1) Route-level publication readiness and validation pressure.
with route_quality as (
  select
    entity_id,
    avg(source_completeness_pct) as source_completeness_pct,
    sum(validation_exceptions) as validation_exceptions,
    avg(report_readiness_score) as report_readiness_score,
    avg(tableau_extract_latency_min) as tableau_extract_latency_min
  from daily_metrics
  group by 1
)
select
  e.route_name,
  e.basin,
  q.source_completeness_pct,
  q.validation_exceptions,
  q.report_readiness_score,
  q.tableau_extract_latency_min
from route_quality q
join entities e using (entity_id)
order by q.validation_exceptions desc, q.report_readiness_score asc;

-- 2) Open source events that can block the daily LNG market note.
select
  e.route_name,
  s.event_type,
  s.severity,
  s.source_system,
  count(*) as event_count,
  sum(s.estimated_impact_usd) as estimated_impact_usd
from source_events s
join entities e using (entity_id)
where s.resolution_status in ('Open', 'In Review')
group by 1, 2, 3, 4
order by estimated_impact_usd desc;

-- 3) Tableau subscription health by route.
select
  e.route_name,
  avg(d.tableau_extract_latency_min) as avg_extract_latency_min,
  avg(d.report_readiness_score) as avg_report_readiness_score,
  case
    when avg(d.tableau_extract_latency_min) > 76 or avg(d.report_readiness_score) < 82 then 'At risk'
    when avg(d.tableau_extract_latency_min) > 64 then 'Watch'
    else 'Healthy'
  end as subscription_status
from daily_metrics d
join entities e using (entity_id)
group by 1
order by avg_extract_latency_min desc;

-- 4) Automation backlog by action type.
select
  action_type,
  owner,
  count(*) as action_count,
  avg(effort_hours) as avg_effort_hours,
  avg(expected_lift_pct) as avg_expected_lift_pct
from recommended_actions
where status in ('Ready', 'In Review')
group by 1, 2
order by avg_expected_lift_pct desc;
"""
    (ANALYSIS_DIR / "sql_checks.sql").write_text(sql)


def main():
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    entities = make_entities()
    daily_rows = make_daily_metrics(entities)
    events = make_source_events(entities)
    actions = make_actions(entities)

    write_csv(DATA_DIR / "entities.csv", entities, list(entities[0].keys()))
    write_csv(DATA_DIR / "daily_metrics.csv", daily_rows, list(daily_rows[0].keys()))
    write_csv(DATA_DIR / "source_events.csv", events, list(events[0].keys()))
    write_csv(DATA_DIR / "recommended_actions.csv", actions, list(actions[0].keys()))

    priority_rows, validation_queue, tableau_health, daily_report, basin_rollup, summary, app_payload = summarize(entities, daily_rows, events, actions)

    write_csv(OUTPUT_DIR / "priority_queue.csv", priority_rows, list(priority_rows[0].keys()))
    write_csv(OUTPUT_DIR / "validation_queue.csv", validation_queue, list(validation_queue[0].keys()))
    write_csv(OUTPUT_DIR / "tableau_subscription_health.csv", tableau_health, list(tableau_health[0].keys()))
    write_csv(OUTPUT_DIR / "daily_market_report.csv", daily_report, list(daily_report[0].keys()))
    write_csv(OUTPUT_DIR / "basin_rollup.csv", basin_rollup, list(basin_rollup[0].keys()))
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    (OUTPUT_DIR / "app_payload.json").write_text(json.dumps(app_payload, indent=2))

    write_docs(summary)

    print(f"Routes scored: {len(priority_rows)}")
    print(f"Top route: {summary['top_route']['route_name']} ({summary['top_route']['priority_score']})")
    print(f"Portfolio readiness: {summary['portfolio']['avg_report_readiness_score']}")
    print(f"Tableau subscriptions at risk: {summary['portfolio']['tableau_at_risk_count']}")


if __name__ == "__main__":
    main()
