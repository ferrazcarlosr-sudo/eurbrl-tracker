let chartInstance = null;

function buildDatasets(data) {
  const hist = data.historical;
  const fc   = data.forecast;

  const historicalPoints = hist.dates.map((d, i) => ({ x: d, y: hist.rates[i] }));
  const forecastPoints   = fc.dates.map((d, i) => ({ x: d, y: fc.values[i] }));
  const upperPoints      = fc.dates.map((d, i) => ({ x: d, y: fc.upper_bound[i] }));
  const lowerPoints      = fc.dates.map((d, i) => ({ x: d, y: fc.lower_bound[i] }));

  return [
    {
      label: "EUR/BRL Histórico",
      data: historicalPoints,
      borderColor: "#2563eb",
      backgroundColor: "rgba(37, 99, 235, 0.08)",
      borderWidth: 1.5,
      pointRadius: 0,
      fill: true,
      tension: 0.2,
    },
    {
      label: "Projeção",
      data: forecastPoints,
      borderColor: "#f59e0b",
      borderDash: [6, 4],
      borderWidth: 2,
      pointRadius: 0,
      fill: false,
    },
    {
      label: "Limite superior (IC 80%)",
      data: upperPoints,
      borderColor: "rgba(245, 158, 11, 0.3)",
      backgroundColor: "rgba(245, 158, 11, 0.08)",
      borderWidth: 1,
      borderDash: [2, 3],
      pointRadius: 0,
      fill: "+1",
    },
    {
      label: "Limite inferior (IC 80%)",
      data: lowerPoints,
      borderColor: "rgba(245, 158, 11, 0.3)",
      borderWidth: 1,
      borderDash: [2, 3],
      pointRadius: 0,
      fill: false,
    },
  ];
}

function renderChart(data) {
  const ctx = document.getElementById("mainChart").getContext("2d");
  if (chartInstance) {
    chartInstance.destroy();
  }

  const lastHistDate = data.historical.dates[data.historical.dates.length - 1];

  chartInstance = new Chart(ctx, {
    type: "line",
    data: { datasets: buildDatasets(data) },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => {
              if (ctx.dataset.label.startsWith("Limite")) return null;
              return ` ${ctx.dataset.label}: R$ ${ctx.parsed.y.toFixed(4)}`;
            },
          },
        },
        annotation: {
          annotations: {
            divider: {
              type: "line",
              xMin: lastHistDate,
              xMax: lastHistDate,
              borderColor: "rgba(100,100,100,0.4)",
              borderWidth: 1,
              borderDash: [4, 4],
            },
          },
        },
      },
      scales: {
        x: {
          type: "time",
          time: { unit: "month", tooltipFormat: "MMM yyyy", displayFormats: { month: "MMM yy" } },
          grid: { color: "rgba(0,0,0,0.05)" },
          ticks: { color: "#6b7280", maxTicksLimit: 18 },
        },
        y: {
          grid: { color: "rgba(0,0,0,0.05)" },
          ticks: {
            color: "#6b7280",
            callback: (v) => "R$ " + v.toFixed(2),
          },
        },
      },
    },
  });
}

function renderEvents(events) {
  const list  = document.getElementById("events-list");
  const badge = document.getElementById("events-count");
  badge.textContent = events.length;
  list.innerHTML = "";

  if (events.length === 0) {
    list.innerHTML = "<p class='no-events'>Nenhuma variação significativa encontrada no período.</p>";
    return;
  }

  events.slice().reverse().forEach((ev) => {
    const sign    = ev.pct_change > 0 ? "+" : "";
    const arrow   = ev.direction === "up" ? "▲" : "▼";
    const cls     = ev.direction === "up" ? "up" : "down";
    const card    = document.createElement("div");
    card.className = `event-card ${cls}`;
    card.innerHTML = `
      <div class="event-header">
        <span class="event-period">${ev.month_name} ${ev.year}</span>
        <span class="event-change ${cls}">${arrow} ${sign}${ev.pct_change.toFixed(2)}%</span>
        <span class="event-rates">R$ ${ev.from_rate.toFixed(4)} → R$ ${ev.to_rate.toFixed(4)}</span>
      </div>
      <div class="event-explanation">${ev.explanation || "Sem explicação disponível."}</div>
    `;
    list.appendChild(card);
  });
}

function updateUI(data) {
  document.getElementById("latest-rate").textContent = "R$ " + data.latest_rate.toFixed(4);
  const d = new Date(data.latest_date + "T00:00:00");
  document.getElementById("latest-date").textContent =
    d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });
  renderChart(data);
  renderEvents(data.events);
}

async function refreshData() {
  const btn     = document.getElementById("btn-refresh");
  const overlay = document.getElementById("loading-overlay");
  btn.disabled  = true;
  overlay.classList.remove("hidden");

  try {
    const res  = await fetch("/api/refresh", { method: "POST" });
    const json = await res.json();
    if (json.status === "ok") {
      updateUI(json.data);
    } else {
      alert("Erro ao atualizar: " + json.message);
    }
  } catch (e) {
    alert("Erro de rede: " + e.message);
  } finally {
    btn.disabled = false;
    overlay.classList.add("hidden");
  }
}

updateUI(INITIAL_DATA);
