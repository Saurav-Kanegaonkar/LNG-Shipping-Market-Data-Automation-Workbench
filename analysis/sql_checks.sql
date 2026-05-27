-- LNG shipping market data checks for analyst review.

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
