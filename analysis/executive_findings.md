# Executive Findings

## What I analyzed

I modeled 5,040 LNG route-day records, 840 source events, and 260 action candidates across 36 shipping routes.

## Findings

- **Highest priority route:** Nigeria Bonny to Fos Cavaou ranks first with a priority score of 126.2, 636 validation exceptions, and $1,057,047 in modeled market-data impact.
- **Publication risk:** Portfolio report readiness is 76.3, which means recurring daily market notes need validation checks before client distribution.
- **Tableau risk:** 34 subscription routes are at risk from extract latency or low readiness.
- **Operating pattern:** The largest queue drivers are validation gaps, Tableau latency, open source events, and manual checks that can be converted into SQL/Python rules.

## Recommendation

Prioritize the top validation queue before adding new dashboards. The fastest improvement is to reconcile broker fixture, AIS, port lineup, and price-deck fields, then automate the recurring checks that block the daily LNG market report.
