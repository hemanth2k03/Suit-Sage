const state = {
  dashboard: null,
  currentPlan: null,
};

const banner = document.getElementById("banner");
const plannerForm = document.getElementById("planner-form");
const testForm = document.getElementById("test-form");
const executionForm = document.getElementById("execution-form");
const executionCaseKey = document.getElementById("execution-case-key");

const escapeHtml = (value) =>
  String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");

const toPercent = (value) => `${Math.round(Number(value || 0) * 100)}%`;

const api = {
  async getDashboard() {
    const response = await fetch("/api/dashboard");
    return response.json();
  },
  async createTestCase(payload) {
    const response = await fetch("/api/tests", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse(response);
  },
  async logExecution(payload) {
    const response = await fetch("/api/executions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse(response);
  },
  async generatePlan(payload) {
    const response = await fetch("/api/plans/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse(response);
  },
};

async function handleResponse(response) {
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || "Request failed");
  }
  return body;
}

function setBanner(message, tone = "info") {
  banner.textContent = message;
  banner.className = "banner";
  if (tone === "error") {
    banner.style.background = "rgba(251, 113, 133, 0.18)";
    banner.style.color = "#ffe2e8";
  } else if (tone === "success") {
    banner.style.background = "rgba(94, 234, 212, 0.16)";
    banner.style.color = "#dbfffa";
  } else {
    banner.style.background = "rgba(255, 122, 24, 0.16)";
    banner.style.color = "#ffe3cf";
  }
}

function renderSummary(summary) {
  const entries = [
    ["Tests", summary.total_tests],
    ["Components", summary.component_count],
    ["Failure rate", `${summary.failure_rate}%`],
    ["High risk", summary.high_risk_tests],
    ["Suite minutes", summary.portfolio_minutes],
    ["Flakiest", summary.flakiest_test],
  ];

  document.getElementById("summary-grid").innerHTML = entries
    .map(
      ([label, value]) => `
        <article class="summary-card">
          <p class="muted">${escapeHtml(label)}</p>
          <strong>${escapeHtml(value)}</strong>
        </article>
      `,
    )
    .join("");
}

function renderHeatmap(components) {
  document.getElementById("heatmap").innerHTML = components
    .map(
      (item) => `
        <article class="heat-card">
          <div class="panel-heading">
            <div>
              <h3>${escapeHtml(item.component)}</h3>
              <p>${escapeHtml(item.case_count)} tests, fail pressure ${escapeHtml(item.fail_pressure)}%</p>
            </div>
            <span class="pill pill-neutral">${escapeHtml(item.average_risk)} risk</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width: ${Math.min(item.average_risk, 100)}%"></div>
          </div>
        </article>
      `,
    )
    .join("");
}

function renderExecutionFeed(executions) {
  document.getElementById("execution-feed").innerHTML = executions
    .map(
      (item) => `
        <article class="feed-card">
          <div class="panel-heading">
            <div>
              <h3>${escapeHtml(item.case_key)}</h3>
              <p>${escapeHtml(item.name)}</p>
            </div>
            <span class="pill ${statusClass(item.result)}">${escapeHtml(item.result)}</span>
          </div>
          <p>${escapeHtml(item.environment)} | ${escapeHtml(item.release_tag)}</p>
          <p>${escapeHtml(item.duration_seconds)} seconds</p>
          <p>${escapeHtml(item.notes || "No notes")}</p>
        </article>
      `,
    )
    .join("");
}

function renderCatalog(tests) {
  document.getElementById("catalog-grid").innerHTML = tests
    .map(
      (test) => `
        <article class="catalog-card">
          <div class="panel-heading">
            <div>
              <p class="section-kicker">${escapeHtml(test.case_key)}</p>
              <h3>${escapeHtml(test.name)}</h3>
            </div>
            <span class="pill ${statusClass(test.health_band)}">${escapeHtml(test.health_band)}</span>
          </div>
          <p>${escapeHtml(test.component)} | ${escapeHtml(test.area)}</p>
          <p>${escapeHtml(test.test_type)} | ${escapeHtml(test.automation_level)} | owner ${escapeHtml(test.owner)}</p>
          <div class="meta-row">
            <span class="tag">criticality ${escapeHtml(test.criticality)}</span>
            <span class="tag">${escapeHtml(test.estimated_minutes)} min</span>
            <span class="tag">fail ${escapeHtml(toPercent(test.fail_rate))}</span>
            <span class="tag">flake ${escapeHtml(test.flakiness_score)}</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width: ${Math.min(test.risk_score, 100)}%"></div>
          </div>
        </article>
      `,
    )
    .join("");

  executionCaseKey.innerHTML = tests
    .map((test) => `<option value="${escapeHtml(test.case_key)}">${escapeHtml(test.case_key)} - ${escapeHtml(test.name)}</option>`)
    .join("");
}

function renderPlan(plan) {
  state.currentPlan = plan;

  document.getElementById("plan-summary").innerHTML = `
    <article class="plan-card">
      <p class="section-kicker">${escapeHtml(plan.release_name)}</p>
      <h3>${escapeHtml(plan.summary.suite_label)}</h3>
      <p>${escapeHtml(plan.summary.guidance)}</p>
      <div class="meta-row">
        <span class="tag">${escapeHtml(plan.focus_mode)}</span>
        <span class="tag">${escapeHtml(plan.summary.selected_count)} tests</span>
        <span class="tag">${escapeHtml(plan.summary.total_minutes)} min</span>
        <span class="tag">confidence ${escapeHtml(plan.summary.confidence_score)}</span>
      </div>
      <p class="muted">Covered: ${escapeHtml(plan.summary.covered_components.join(", ") || "none")}</p>
      <p class="muted">Uncovered: ${escapeHtml(plan.summary.uncovered_components.join(", ") || "none")}</p>
    </article>
  `;

  document.getElementById("plan-tests").innerHTML = plan.selected_tests.length
    ? plan.selected_tests
        .map(
          (test) => `
            <article class="plan-card">
              <div class="panel-heading">
                <div>
                  <p class="section-kicker">${escapeHtml(test.case_key)}</p>
                  <h4>${escapeHtml(test.name)}</h4>
                </div>
                <span class="pill ${statusClass(test.health_band)}">${escapeHtml(test.health_band)}</span>
              </div>
              <p>${escapeHtml(test.component)} | ${escapeHtml(test.estimated_minutes)} min | score ${escapeHtml(test.planner_score)}</p>
              <p>${escapeHtml(test.selection_reasons.join("; "))}</p>
            </article>
          `,
        )
        .join("")
    : `<article class="plan-card"><p>No tests fit the current time budget. Increase the budget or reduce the component scope.</p></article>`;
}

function renderPlanHistory(plans) {
  document.getElementById("plan-history").innerHTML = plans.length
    ? plans
        .map(
          (plan) => `
            <article class="history-card">
              <p class="section-kicker">${escapeHtml(plan.focus_mode)}</p>
              <h3>${escapeHtml(plan.release_name)}</h3>
              <p>${escapeHtml(plan.summary.suite_label)} | ${escapeHtml(plan.summary.total_minutes)} min</p>
              <p>${escapeHtml(plan.changed_components.join(", "))}</p>
            </article>
          `,
        )
        .join("")
    : `<article class="history-card"><p>No plan history yet. Generate your first release strategy above.</p></article>`;
}

function statusClass(status) {
  if (status === "watch" || status === "failed") {
    return "pill-watch";
  }
  if (status === "caution" || status === "blocked") {
    return "pill-caution";
  }
  return "pill-healthy";
}

async function refreshDashboard() {
  state.dashboard = await api.getDashboard();
  renderSummary(state.dashboard.summary);
  renderHeatmap(state.dashboard.component_heatmap);
  renderExecutionFeed(state.dashboard.executions);
  renderCatalog(state.dashboard.tests);
  renderPlanHistory(state.dashboard.plans);

  if (!state.currentPlan && state.dashboard.plans.length > 0) {
    renderPlan(state.dashboard.plans[0]);
  }
}

plannerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(plannerForm);
  const payload = {
    release_name: formData.get("release_name"),
    changed_components: String(formData.get("changed_components"))
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
    available_minutes: Number(formData.get("available_minutes")),
    focus_mode: formData.get("focus_mode"),
  };

  try {
    const plan = await api.generatePlan(payload);
    renderPlan(plan);
    setBanner("Release plan generated.", "success");
    await refreshDashboard();
  } catch (error) {
    setBanner(error.message, "error");
  }
});

testForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(testForm);
  const payload = {
    case_key: formData.get("case_key"),
    name: formData.get("name"),
    component: formData.get("component"),
    area: formData.get("area"),
    test_type: formData.get("test_type"),
    automation_level: formData.get("automation_level"),
    owner: formData.get("owner"),
    criticality: Number(formData.get("criticality")),
    estimated_minutes: Number(formData.get("estimated_minutes")),
    tags: String(formData.get("tags"))
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
  };

  try {
    await api.createTestCase(payload);
    testForm.reset();
    setBanner("New test case added.", "success");
    await refreshDashboard();
  } catch (error) {
    setBanner(error.message, "error");
  }
});

executionForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(executionForm);
  const payload = {
    case_key: formData.get("case_key"),
    environment: formData.get("environment"),
    release_tag: formData.get("release_tag"),
    result: formData.get("result"),
    duration_seconds: Number(formData.get("duration_seconds")),
    defect_ticket: formData.get("defect_ticket"),
    notes: formData.get("notes"),
  };

  try {
    await api.logExecution(payload);
    executionForm.reset();
    setBanner("Execution logged.", "success");
    await refreshDashboard();
  } catch (error) {
    setBanner(error.message, "error");
  }
});

refreshDashboard().catch((error) => {
  setBanner(error.message, "error");
});
