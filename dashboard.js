const CHART_CATEGORY = {
  gender_distribution_pie: "distribution",
  district_student_count_bar: "distribution",
  study_hours_distribution_hist: "distribution",
  attendance_distribution_hist: "distribution",
  family_income_distribution_hist: "distribution",
  school_type_comparison_bar: "comparison",
  parent_education_analysis_bar: "comparison",
  internet_access_comparison_bar: "comparison",
  private_tuition_comparison_bar: "comparison",
  study_hours_vs_hsc_scatter: "relationship",
  attendance_vs_hsc_scatter: "relationship",
  previous_gpa_vs_hsc_scatter: "relationship",
  ssc_vs_hsc_scatter: "relationship",
  correlation_heatmap: "relationship",
};

let allCharts = [];
let activeCategory = "all";

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(`Request failed (${response.status}): ${url}`);
  }
  return response.json();
}

function renderSummary(summary) {
  const { kpis, cleaning_report: cleaning, transformation_log: transform, validation_report: validation } = summary;

  document.getElementById("kpi-total-students").textContent = kpis.total_students;
  document.getElementById("kpi-avg-hsc").textContent = Number(kpis.avg_hsc_result).toFixed(2);
  document.getElementById("kpi-avg-ssc").textContent = Number(kpis.avg_ssc_result).toFixed(2);
  document.getElementById("kpi-top-district").textContent = kpis.top_district;
  document.getElementById("kpi-top-district-score").textContent = `Avg HSC GPA: ${Number(kpis.top_district_avg_hsc).toFixed(2)}`;
  document.getElementById("kpi-study-hours").textContent = `${Number(kpis.avg_study_hours).toFixed(1)} hrs`;
  document.getElementById("kpi-attendance").textContent = `${Number(kpis.avg_attendance).toFixed(1)}%`;

  const badge = document.getElementById("validation-badge");
  if (validation.passed) {
    badge.textContent = "Validation Passed";
    badge.className = "badge badge-success";
  } else {
    badge.textContent = "Validation Issues";
    badge.className = "badge badge-neutral";
  }

  const cleaningList = document.getElementById("cleaning-actions");
  cleaningList.innerHTML = cleaning.actions_taken.map((item) => `<li>${item}</li>`).join("");

  const transformItems = [
    ...transform.type_corrections,
    ...transform.categorical_standardization,
    ...transform.derived_columns,
  ];
  document.getElementById("transformation-actions").innerHTML = transformItems
    .map((item) => `<li>${item}</li>`)
    .join("");
}

function renderInsights(insightsPayload) {
  const grid = document.getElementById("insights-grid");
  grid.innerHTML = insightsPayload.insights
    .map(
      (item) => `
      <article class="insight-card">
        <h3>${item.question}</h3>
        <p>${item.answer}</p>
      </article>
    `
    )
    .join("");
}

function renderCharts() {
  const grid = document.getElementById("charts-grid");
  const filtered =
    activeCategory === "all"
      ? allCharts
      : allCharts.filter((chart) => CHART_CATEGORY[chart.id] === activeCategory);

  const cacheBust = Date.now();
  grid.innerHTML = filtered
    .map(
      (chart) => `
      <article class="chart-card" data-url="${chart.url}?t=${cacheBust}" data-title="${chart.title}">
        <h3>${chart.title}</h3>
        <img src="${chart.url}?t=${cacheBust}" alt="${chart.title}" loading="lazy" />
      </article>
    `
    )
    .join("");

  grid.querySelectorAll(".chart-card").forEach((card) => {
    card.addEventListener("click", () => {
      openModal(card.dataset.url, card.dataset.title);
    });
  });
}

function populateFilterOptions(records) {
  const fillSelect = (id, key, defaultLabel) => {
    const select = document.getElementById(id);
    const current = select.value;
    const values = [...new Set(records.map((r) => r[key]).filter(Boolean))].sort();
    select.innerHTML = `<option value="">${defaultLabel}</option>` +
      values.map((v) => `<option value="${v}">${v}</option>`).join("");
    if (values.includes(current)) {
      select.value = current;
    }
  };

  fillSelect("filter-district", "District", "All Districts");
  fillSelect("filter-school", "School_Type", "All School Types");
  fillSelect("filter-gender", "Gender", "All Genders");
}

function renderRecordsTable(records) {
  const head = document.getElementById("records-head");
  const body = document.getElementById("records-body");

  if (!records.length) {
    head.innerHTML = "";
    body.innerHTML = `<tr><td colspan="14">No matching student records found.</td></tr>`;
    return;
  }

  const columns = Object.keys(records[0]);
  head.innerHTML = `<tr>${columns.map((col) => `<th>${col.replaceAll("_", " ")}</th>`).join("")}</tr>`;
  body.innerHTML = records
    .map(
      (row) =>
        `<tr>${columns.map((col) => `<td>${row[col] ?? ""}</td>`).join("")}</tr>`
    )
    .join("");
}

async function loadFilteredRecords() {
  const params = new URLSearchParams();
  const district = document.getElementById("filter-district").value;
  const school = document.getElementById("filter-school").value;
  const gender = document.getElementById("filter-gender").value;

  if (district) params.set("district", district);
  if (school) params.set("school_type", school);
  if (gender) params.set("gender", gender);

  const query = params.toString();
  const payload = await fetchJson(`/api/data${query ? `?${query}` : ""}`);
  renderRecordsTable(payload.records);
}

function openModal(url, title) {
  const modal = document.getElementById("chart-modal");
  document.getElementById("modal-title").textContent = title;
  const img = document.getElementById("modal-image");
  img.src = url;
  img.alt = title;
  modal.classList.remove("hidden");
}

function closeModal() {
  document.getElementById("chart-modal").classList.add("hidden");
}

async function loadDashboard() {
  const [summary, insights, chartsPayload, dataPayload] = await Promise.all([
    fetchJson("/api/summary"),
    fetchJson("/api/insights"),
    fetchJson("/api/charts"),
    fetchJson("/api/data"),
  ]);

  renderSummary(summary);
  renderInsights(insights);
  allCharts = chartsPayload.charts;
  renderCharts();
  populateFilterOptions(dataPayload.records);
  renderRecordsTable(dataPayload.records);
}

function bindEvents() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeCategory = btn.dataset.category;
      renderCharts();
    });
  });

  ["filter-district", "filter-school", "filter-gender"].forEach((id) => {
    document.getElementById(id).addEventListener("change", loadFilteredRecords);
  });

  document.getElementById("clear-filters-btn").addEventListener("click", () => {
    document.getElementById("filter-district").value = "";
    document.getElementById("filter-school").value = "";
    document.getElementById("filter-gender").value = "";
    loadFilteredRecords();
  });

  document.getElementById("refresh-btn").addEventListener("click", async () => {
    const btn = document.getElementById("refresh-btn");
    btn.disabled = true;
    btn.textContent = "Running...";
    try {
      await fetchJson("/api/pipeline/run", { method: "POST" });
      await loadDashboard();
    } finally {
      btn.disabled = false;
      btn.textContent = "Refresh Pipeline";
    }
  });

  document.getElementById("modal-close").addEventListener("click", closeModal);
  document.querySelector(".modal-backdrop").addEventListener("click", closeModal);
}

document.addEventListener("DOMContentLoaded", () => {
  bindEvents();
  loadDashboard().catch((err) => {
    console.error("Dashboard failed to initialize:", err);
  });
});
