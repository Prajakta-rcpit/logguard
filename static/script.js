const filePath = "sample_logs/app.log";
const levels = [
  {name:"INFO", color:"#6485ed"},
  {name:"WARNING", color:"#e2a33e"},
  {name:"ERROR", color:"#e45c68"},
  {name:"CRITICAL", color:"#a64cbd"},
  {name:"DEBUG", color:"#36a9a0"},
  {name:"OTHER", color:"#9aa3b3"}
];

async function loadDashboard(){
  const refresh = document.getElementById("refreshBtn");
  refresh.disabled = true;
  refresh.querySelector("span").textContent = "Refreshing...";
  try {
    const [healthResponse, summaryResponse] = await Promise.all([
      fetch("/health"),
      fetch(`/summary?file=${encodeURIComponent(filePath)}`)
    ]);
    if (!healthResponse.ok || !summaryResponse.ok) throw new Error("Could not load dashboard data.");
    const health = await healthResponse.json();
    const data = await summaryResponse.json();

    document.getElementById("apiStatus").textContent = health.status === "ok" ? "Connected" : "Unavailable";
    document.getElementById("serviceStatus").textContent = health.status === "ok" ? "Healthy" : "Offline";
    document.getElementById("totalLogs").textContent = data.total_lines ?? 0;
    document.getElementById("errorCount").textContent = data.error_count ?? 0;
    document.getElementById("warningCount").textContent = data.warning_count ?? 0;
    document.getElementById("lastUpdated").textContent = "Updated " + new Date().toLocaleTimeString();
    renderDistribution(data.counts || {});
    renderTopErrors(data.top_errors || []);
    renderLatestErrors(data.latest_errors || []);
  } catch (error) {
    document.getElementById("apiStatus").textContent = "Connection failed";
    document.getElementById("serviceStatus").textContent = "Offline";
    document.getElementById("errorsTable").innerHTML = `<tr><td colspan="3" class="empty">${escapeHtml(error.message)} Check that the Flask server is running.</td></tr>`;
  } finally {
    refresh.disabled = false;
    refresh.querySelector("span").textContent = "Refresh data";
  }
}

function renderDistribution(counts){
  const container = document.getElementById("distribution");
  const max = Math.max(1, ...levels.map(level => Number(counts[level.name] || 0)));
  container.innerHTML = levels.map(level => {
    const value = Number(counts[level.name] || 0);
    const width = value ? Math.max(2, value / max * 100) : 0;
    return `<div class="bar-row"><span class="bar-label">${level.name}</span><div class="bar-track"><div class="bar-fill" style="width:${width}%;background:${level.color}"></div></div><span class="bar-number">${value}</span></div>`;
  }).join("");
}

function renderTopErrors(errors){
  const container = document.getElementById("topErrors");
  if (!errors.length){ container.innerHTML = '<p class="empty">No errors found in this log file.</p>'; return; }
  container.innerHTML = errors.slice(0,5).map(item =>
    `<div class="top-error"><span>${escapeHtml(item.message)}</span><strong>${Number(item.count)}×</strong></div>`
  ).join("");
}

function renderLatestErrors(errors){
  const body = document.getElementById("errorsTable");
  document.getElementById("latestCount").textContent = `${errors.length} records`;
  if (!errors.length){ body.innerHTML = '<tr><td colspan="3" class="empty">No errors found. Great!</td></tr>'; return; }
  body.innerHTML = [...errors].reverse().map(item =>
    `<tr><td>${escapeHtml(item.timestamp || "—")}</td><td><span class="level-badge">${escapeHtml(item.level)}</span></td><td>${escapeHtml(item.message)}</td></tr>`
  ).join("");
}

function escapeHtml(value){
  return String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}

document.getElementById("refreshBtn").addEventListener("click", loadDashboard);
loadDashboard();
