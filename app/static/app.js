let regionChart;
let firmwareChart;

const state = {
  devices: [],
  summary: {},
  alerts: [],
  logs: [],
};

function byId(id) {
  return document.getElementById(id);
}

function formatNumber(value, suffix = "") {
  if (value === undefined || value === null) return "-";
  return `${Number(value).toFixed(1)}${suffix}`;
}

async function fetchJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Request failed: ${path}`);
  return response.json();
}

async function refresh() {
  byId("refreshState").textContent = "Syncing";
  const [summary, devices, alerts, logs] = await Promise.all([
    fetchJson("/api/summary"),
    fetchJson("/api/devices"),
    fetchJson("/api/alerts"),
    fetchJson("/api/logs"),
  ]);
  state.summary = summary;
  state.devices = devices;
  state.alerts = alerts;
  state.logs = logs;
  render();
  byId("refreshState").textContent = "Live";
}

function render() {
  byId("totalDevices").textContent = state.summary.total_devices || 0;
  byId("healthyDevices").textContent = state.summary.healthy || 0;
  byId("warningDevices").textContent = state.summary.warning || 0;
  byId("criticalDevices").textContent = state.summary.critical || 0;
  byId("activeAlerts").textContent = state.summary.active_alerts || 0;
  updateFilters();
  renderCharts();
  renderDevices();
  renderEvents();
}

function updateFilters() {
  const regions = [...new Set(state.devices.map((item) => item.telemetry.region))].sort();
  const firmware = [...new Set(state.devices.map((item) => item.telemetry.firmware_version))].sort();
  syncOptions(byId("regionFilter"), regions);
  syncOptions(byId("firmwareFilter"), firmware);
}

function syncOptions(select, values) {
  const current = select.value;
  select.innerHTML = '<option value="">All</option>' + values.map((value) => `<option value="${value}">${value}</option>`).join("");
  select.value = values.includes(current) ? current : "";
}

function filteredDevices() {
  const region = byId("regionFilter").value;
  const firmware = byId("firmwareFilter").value;
  const status = byId("statusFilter").value;
  return state.devices.filter((item) => {
    const telemetry = item.telemetry;
    return (!region || telemetry.region === region) && (!firmware || telemetry.firmware_version === firmware) && (!status || item.status === status);
  });
}

function renderDevices() {
  const rows = filteredDevices().map((item) => {
    const t = item.telemetry;
    return `<tr>
      <td>${t.device_id}</td>
      <td>${t.region}</td>
      <td>${t.firmware_version}</td>
      <td><span class="badge ${item.status}">${item.status}</span></td>
      <td>${formatNumber(t.cpu_usage, "%")}</td>
      <td>${formatNumber(t.memory_usage, "%")}</td>
      <td>${formatNumber(t.temperature, " C")}</td>
      <td>${formatNumber(t.signal_strength, "%")}</td>
      <td>${formatNumber(t.packet_loss, "%")}</td>
      <td>${t.buffering_events}</td>
      <td>${t.channel_switch_ms} ms</td>
    </tr>`;
  });
  byId("deviceRows").innerHTML = rows.join("") || '<tr><td colspan="11">Waiting for telemetry...</td></tr>';
}

function renderEvents() {
  byId("alerts").innerHTML = state.alerts.slice(0, 30).map((alert) => `
    <div class="event">
      <strong>${alert.rule} · ${alert.device_id}</strong>
      <span>${alert.severity.toUpperCase()} · ${alert.region} · ${alert.message}</span>
      <span>${new Date(alert.timestamp).toLocaleString()}</span>
    </div>
  `).join("") || '<div class="event"><span>No alerts yet.</span></div>';

  byId("logs").innerHTML = state.logs.slice(0, 40).map((log) => `
    <div class="event">
      <strong>${log.event_type} · ${log.device_id}</strong>
      <span>${log.level.toUpperCase()} · ${log.region} · ${log.message}</span>
      <span>${new Date(log.timestamp).toLocaleString()}</span>
    </div>
  `).join("") || '<div class="event"><span>No log events yet.</span></div>';
}

function renderCharts() {
  const regionLabels = Object.keys(state.summary.regions || {});
  const firmwareLabels = Object.keys(state.summary.firmware || {});
  regionChart = upsertStackedBar(regionChart, "regionChart", regionLabels, state.summary.regions || {});
  firmwareChart = upsertStackedBar(firmwareChart, "firmwareChart", firmwareLabels, state.summary.firmware || {});
}

function upsertStackedBar(chart, id, labels, source) {
  const data = {
    labels,
    datasets: [
      { label: "Healthy", data: labels.map((label) => source[label].healthy), backgroundColor: "#1f9d61" },
      { label: "Warning", data: labels.map((label) => source[label].warning), backgroundColor: "#c78314" },
      { label: "Critical", data: labels.map((label) => source[label].critical), backgroundColor: "#d83a3a" },
    ],
  };
  if (chart) {
    chart.data = data;
    chart.update();
    return chart;
  }
  return new Chart(byId(id), {
    type: "bar",
    data,
    options: {
      responsive: true,
      scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } },
      plugins: { legend: { position: "bottom" } },
    },
  });
}

["regionFilter", "firmwareFilter", "statusFilter"].forEach((id) => byId(id).addEventListener("change", renderDevices));
refresh().catch(console.error);
setInterval(() => refresh().catch(console.error), 3000);

