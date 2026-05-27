# LNG Shipping Market Data Automation Workbench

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

The top route is **Nigeria Bonny to Fos Cavaou** with a priority score of **126.2**. Portfolio readiness is **76.3**, with **366** open or in-review source events and **34** Tableau subscriptions at risk.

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
