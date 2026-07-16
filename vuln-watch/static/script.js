// script.js
// ---------
// Talks to our own Flask backend (app.py). Never calls NVD/CISA directly
// from the browser — the Python backend does that, which keeps things
// simple and avoids CORS/rate-limit issues in the browser.

let allVulns = [];

const tableBody = document.getElementById("vulnTableBody");
const statusMessage = document.getElementById("statusMessage");
const refreshBtn = document.getElementById("refreshBtn");

const searchInput = document.getElementById("searchInput");
const categoryFilter = document.getElementById("categoryFilter");
const severityFilter = document.getElementById("severityFilter");
const kevOnly = document.getElementById("kevOnly");

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function updateSignalStrip(vulns) {
  const total = vulns.length;
  const critical = vulns.filter(v => v.severity === "CRITICAL").length;
  const high = vulns.filter(v => v.severity === "HIGH").length;
  const exploited = vulns.filter(v => v.exploited_in_wild).length;

  document.getElementById("countTotal").textContent = total;
  document.getElementById("countCritical").textContent = critical;
  document.getElementById("countHigh").textContent = high;
  document.getElementById("countExploited").textContent = exploited;
}

function renderTable() {
  const query = searchInput.value.trim().toLowerCase();
  const category = categoryFilter.value;
  const severity = severityFilter.value;
  const onlyExploited = kevOnly.checked;

  const filtered = allVulns.filter(v => {
    if (category !== "ALL" && v.category !== category) return false;
    if (severity !== "ALL" && v.severity !== severity) return false;
    if (onlyExploited && !v.exploited_in_wild) return false;
    if (query) {
      const haystack = `${v.cve_id} ${v.vendor} ${v.description}`.toLowerCase();
      if (!haystack.includes(query)) return false;
    }
    return true;
  });

  if (filtered.length === 0) {
    tableBody.innerHTML = `<tr><td colspan="7" style="color:var(--text-muted); text-align:center; padding:32px;">
      No vulnerabilities match these filters.
    </td></tr>`;
    return;
  }

  tableBody.innerHTML = filtered.map(v => `
    <tr>
      <td>
        <a class="cve-link" href="${escapeHtml(v.url)}" target="_blank" rel="noopener">${escapeHtml(v.cve_id)}</a>
        ${v.exploited_in_wild ? '<span class="badge badge-exploited">Exploited</span>' : ""}
      </td>
      <td>${escapeHtml(v.vendor)}</td>
      <td><span class="badge badge-${v.category.toLowerCase()}">${escapeHtml(v.category)}</span></td>
      <td><span class="badge badge-${v.severity.toLowerCase()}">${escapeHtml(v.severity)}</span></td>
      <td>${v.cvss_score ?? "—"}</td>
      <td>${formatDate(v.published)}</td>
      <td class="desc-cell">${escapeHtml((v.description || "").slice(0, 220))}${(v.description || "").length > 220 ? "…" : ""}</td>
    </tr>
  `).join("");
}

async function loadStoredData() {
  statusMessage.textContent = "Loading last saved scan…";
  try {
    const res = await fetch("/api/vulnerabilities");
    const data = await res.json();
    allVulns = data.vulnerabilities || [];
    updateSignalStrip(allVulns);
    renderTable();

    document.getElementById("lastScan").textContent = data.generated_at
      ? new Date(data.generated_at).toLocaleString()
      : "never";

    statusMessage.textContent = data.message
      ? data.message
      : `Loaded ${allVulns.length} vulnerabilities.`;
  } catch (err) {
    statusMessage.textContent = "Could not reach the backend. Is app.py running?";
    console.error(err);
  }
}

async function runScan() {
  refreshBtn.disabled = true;
  refreshBtn.querySelector(".scan-btn-label").textContent = "Scanning…";
  statusMessage.textContent = "Scanning NVD + CISA KEV for all configured OEMs. This can take 1-3 minutes…";

  try {
    const res = await fetch("/api/refresh", { method: "POST" });
    const data = await res.json();

    if (data.error) {
      statusMessage.textContent = `Scan failed: ${data.error}`;
    } else {
      allVulns = data.vulnerabilities || [];
      updateSignalStrip(allVulns);
      renderTable();
      document.getElementById("lastScan").textContent = new Date(data.generated_at).toLocaleString();
      statusMessage.textContent = `Scan complete. ${allVulns.length} unique Critical/High CVEs found.`;
    }
  } catch (err) {
    statusMessage.textContent = "Scan request failed. Check the terminal running app.py for errors.";
    console.error(err);
  } finally {
    refreshBtn.disabled = false;
    refreshBtn.querySelector(".scan-btn-label").textContent = "Run Scan";
  }
}

refreshBtn.addEventListener("click", runScan);
[searchInput, categoryFilter, severityFilter, kevOnly].forEach(el => {
  el.addEventListener("input", renderTable);
  el.addEventListener("change", renderTable);
});

loadStoredData();
