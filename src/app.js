const state = {
  data: null,
  activeView: "priority",
  basin: "All",
  owner: "All",
};

const els = {
  kpiGrid: document.querySelector("#kpiGrid"),
  basinFilter: document.querySelector("#basinFilter"),
  ownerFilter: document.querySelector("#ownerFilter"),
  topRouteName: document.querySelector("#topRouteName"),
  topRouteGap: document.querySelector("#topRouteGap"),
  queueCount: document.querySelector("#queueCount"),
  priorityRows: document.querySelector("#priorityRows"),
  validationCards: document.querySelector("#validationCards"),
  tableauCards: document.querySelector("#tableauCards"),
  reportRows: document.querySelector("#reportRows"),
  basinCards: document.querySelector("#basinCards"),
};

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const number = new Intl.NumberFormat("en-US");

function fmtMoney(value) {
  return money.format(Number(value || 0));
}

function fmtNumber(value) {
  return number.format(Number(value || 0));
}

function scoreClass(score) {
  if (Number(score) >= 110) return "critical";
  if (Number(score) >= 95) return "watch";
  return "ok";
}

function filteredPriority() {
  return state.data.priorityQueue.filter((row) => {
    const basinMatch = state.basin === "All" || row.basin === state.basin;
    const ownerMatch = state.owner === "All" || row.market_owner === state.owner;
    return basinMatch && ownerMatch;
  });
}

function setOptions(select, values, selected) {
  select.innerHTML = ["All", ...values]
    .map((value) => `<option value="${value}" ${value === selected ? "selected" : ""}>${value}</option>`)
    .join("");
}

function renderFilters() {
  const basins = [...new Set(state.data.priorityQueue.map((row) => row.basin))].sort();
  const owners = [...new Set(state.data.priorityQueue.map((row) => row.market_owner))].sort();
  setOptions(els.basinFilter, basins, state.basin);
  setOptions(els.ownerFilter, owners, state.owner);
}

function renderKpis() {
  const { portfolio } = state.data.summary;
  const kpis = [
    ["Routes", portfolio.route_count, "scored markets"],
    ["Route-day rows", fmtNumber(portfolio.daily_metric_rows), "SQL-ready data"],
    ["Readiness", portfolio.avg_report_readiness_score, "portfolio score"],
    ["Open events", portfolio.open_event_count, "source checks"],
    ["Tableau risk", portfolio.tableau_at_risk_count, "subscriptions"],
  ];

  els.kpiGrid.innerHTML = kpis
    .map(
      ([label, value, note]) => `
        <article>
          <span>${label}</span>
          <strong>${value}</strong>
          <em>${note}</em>
        </article>
      `,
    )
    .join("");
}

function renderPriority() {
  const rows = filteredPriority();
  els.queueCount.textContent = `${rows.length} routes`;
  els.priorityRows.innerHTML = rows
    .map(
      (row) => `
        <tr>
          <td><span class="rank">${row.priority_rank}</span></td>
          <td>
            <strong>${row.route_name}</strong>
            <small>${row.basin} / ${row.market_owner}</small>
          </td>
          <td>${row.report_readiness_score}</td>
          <td>${fmtNumber(row.validation_exceptions)}</td>
          <td>${row.avg_tableau_latency_min} min</td>
          <td><span class="chip">${row.primary_gap}</span></td>
          <td><span class="score ${scoreClass(row.priority_score)}">${row.priority_score}</span></td>
        </tr>
      `,
    )
    .join("");
}

function renderValidation() {
  const ids = new Set(filteredPriority().map((row) => row.entity_id));
  const rows = state.data.validationQueue.filter((row) => ids.has(row.entity_id));
  els.validationCards.innerHTML = rows
    .map(
      (row) => `
        <article>
          <div>
            <span class="rank">#${row.priority_rank}</span>
            <h3>${row.route_name}</h3>
            <p>${row.recommended_next_move}</p>
          </div>
          <dl>
            <div><dt>Completeness</dt><dd>${row.source_completeness_pct}%</dd></div>
            <div><dt>Exceptions</dt><dd>${fmtNumber(row.validation_exceptions)}</dd></div>
            <div><dt>Open events</dt><dd>${row.open_event_count}</dd></div>
          </dl>
        </article>
      `,
    )
    .join("");
}

function renderTableau() {
  const ids = new Set(filteredPriority().map((row) => row.entity_id));
  const rows = state.data.tableauHealth.filter((row) => ids.has(row.entity_id));
  els.tableauCards.innerHTML = rows
    .map(
      (row) => `
        <article class="${row.subscription_status.toLowerCase().replace(" ", "-")}">
          <div class="card-topline">
            <span>${row.subscription_status}</span>
            <b>${row.avg_tableau_latency_min} min</b>
          </div>
          <h3>${row.route_name}</h3>
          <div class="bar" style="--value:${row.report_readiness_score}%"></div>
          <dl>
            <div><dt>Readiness</dt><dd>${row.report_readiness_score}</dd></div>
            <div><dt>Automation</dt><dd>${row.automation_score}</dd></div>
          </dl>
        </article>
      `,
    )
    .join("");
}

function renderReport() {
  els.reportRows.innerHTML = state.data.dailyReport
    .map(
      (row) => `
        <tr>
          <td><strong>${row.route_name}</strong><small>${row.report_date}</small></td>
          <td>${fmtMoney(row.spot_rate_usd_day)}</td>
          <td>${row.netback_spread_usd_mmbtu}</td>
          <td>${row.cargo_count}</td>
          <td>${row.market_move_pct}%</td>
          <td>${row.report_readiness_score}</td>
        </tr>
      `,
    )
    .join("");
}

function renderBasin() {
  els.basinCards.innerHTML = state.data.basinRollup
    .map(
      (row) => `
        <article>
          <div class="card-topline">
            <span>${row.basin}</span>
            <b>${row.route_count} routes</b>
          </div>
          <strong>${row.avg_priority_score}</strong>
          <p>Avg priority score</p>
          <dl>
            <div><dt>Readiness</dt><dd>${row.avg_report_readiness_score}</dd></div>
            <div><dt>Open events</dt><dd>${row.open_events}</dd></div>
            <div><dt>Exceptions</dt><dd>${fmtNumber(row.validation_exceptions)}</dd></div>
          </dl>
        </article>
      `,
    )
    .join("");
}

function renderRail() {
  const top = filteredPriority()[0] || state.data.summary.top_route;
  els.topRouteName.textContent = top.route_name;
  els.topRouteGap.textContent = top.primary_gap;
}

function renderView() {
  document.querySelectorAll(".view").forEach((view) => view.classList.remove("active"));
  document.querySelector(`#${state.activeView}View`).classList.add("active");
  document.querySelectorAll(".tabbar button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === state.activeView);
  });
}

function render() {
  renderKpis();
  renderFilters();
  renderRail();
  renderPriority();
  renderValidation();
  renderTableau();
  renderReport();
  renderBasin();
  renderView();
}

document.querySelector(".tabbar").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  state.activeView = button.dataset.view;
  renderView();
});

els.basinFilter.addEventListener("change", (event) => {
  state.basin = event.target.value;
  render();
});

els.ownerFilter.addEventListener("change", (event) => {
  state.owner = event.target.value;
  render();
});

fetch("analysis/outputs/app_payload.json")
  .then((response) => response.json())
  .then((data) => {
    state.data = data;
    render();
  })
  .catch(() => {
    document.querySelector(".workspace").innerHTML = "<p class='load-error'>Unable to load analysis/outputs/app_payload.json.</p>";
  });
