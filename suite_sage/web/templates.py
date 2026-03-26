from __future__ import annotations


def render_index() -> str:
    return """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>SuiteSage</title>
    <meta
      name="description"
      content="SuiteSage is an intelligent QA release-planning platform for automation teams."
    />
    <link rel="stylesheet" href="/static/styles.css" />
  </head>
  <body>
    <div class="page-shell">
      <header class="hero">
        <div class="hero-copy">
          <p class="eyebrow">SuiteSage</p>
          <h1>Make release decisions with signal, not guesswork.</h1>
          <p class="hero-body">
            A QA intelligence layer for modern automation teams. Track test health,
            spot flakiness, and generate release plans that fit the time you have.
          </p>
          <div class="hero-actions">
            <span class="hero-chip">Python</span>
            <span class="hero-chip">SQLite</span>
            <span class="hero-chip">Risk-based planning</span>
          </div>
        </div>
        <div class="hero-side panel">
          <p class="section-kicker">Live status</p>
          <div id="summary-grid" class="summary-grid"></div>
        </div>
      </header>

      <main class="layout">
        <section class="panel planner-panel">
          <div class="panel-heading">
            <div>
              <p class="section-kicker">Release Planner</p>
              <h2>Build the smartest next test run</h2>
            </div>
            <div id="banner" class="banner">Dashboard ready.</div>
          </div>

          <form id="planner-form" class="planner-form">
            <label>
              Release name
              <input type="text" name="release_name" value="March RC Confidence Sweep" required />
            </label>
            <label>
              Changed components
              <input
                type="text"
                name="changed_components"
                value="Authentication, Routing, Analytics"
                placeholder="Comma separated components"
                required
              />
            </label>
            <label>
              Available minutes
              <input type="number" name="available_minutes" value="35" min="5" required />
            </label>
            <label>
              Focus mode
              <select name="focus_mode">
                <option value="balanced">Balanced</option>
                <option value="speed">Speed</option>
                <option value="risk">Risk</option>
              </select>
            </label>
            <button type="submit">Generate release plan</button>
          </form>

          <div class="plan-layout">
            <div>
              <p class="section-kicker">Plan summary</p>
              <div id="plan-summary" class="plan-summary"></div>
            </div>
            <div>
              <p class="section-kicker">Selected tests</p>
              <div id="plan-tests" class="stack-list"></div>
            </div>
          </div>
        </section>

        <section class="dual-grid">
          <article class="panel">
            <div class="panel-heading">
              <div>
                <p class="section-kicker">Risk map</p>
                <h2>Component pressure</h2>
              </div>
            </div>
            <div id="heatmap" class="heatmap"></div>
          </article>

          <article class="panel">
            <div class="panel-heading">
              <div>
                <p class="section-kicker">Recent activity</p>
                <h2>Execution feed</h2>
              </div>
            </div>
            <div id="execution-feed" class="stack-list"></div>
          </article>
        </section>

        <section class="triple-grid">
          <article class="panel">
            <div class="panel-heading">
              <div>
                <p class="section-kicker">Catalog</p>
                <h2>Add test coverage</h2>
              </div>
            </div>
            <form id="test-form" class="compact-form">
              <input type="text" name="case_key" placeholder="CASE-999" required />
              <input type="text" name="name" placeholder="Test name" required />
              <input type="text" name="component" placeholder="Component" required />
              <input type="text" name="area" placeholder="Area" required />
              <input type="text" name="test_type" placeholder="API, UI, Data" required />
              <input type="text" name="automation_level" placeholder="Integration, E2E" required />
              <input type="text" name="owner" placeholder="Owner" required />
              <input type="number" name="criticality" min="1" max="5" value="3" required />
              <input type="number" name="estimated_minutes" min="1" value="5" required />
              <input type="text" name="tags" placeholder="Comma separated tags" />
              <button type="submit">Add test case</button>
            </form>
          </article>

          <article class="panel">
            <div class="panel-heading">
              <div>
                <p class="section-kicker">Execution logging</p>
                <h2>Record a result</h2>
              </div>
            </div>
            <form id="execution-form" class="compact-form">
              <select name="case_key" id="execution-case-key" required></select>
              <input type="text" name="environment" placeholder="staging" required />
              <input type="text" name="release_tag" placeholder="2026.03-rc1" required />
              <select name="result">
                <option value="passed">passed</option>
                <option value="failed">failed</option>
                <option value="blocked">blocked</option>
              </select>
              <input type="number" name="duration_seconds" min="30" value="300" required />
              <input type="text" name="defect_ticket" placeholder="BUG-101" />
              <textarea name="notes" placeholder="What happened?"></textarea>
              <button type="submit">Log execution</button>
            </form>
          </article>

          <article class="panel">
            <div class="panel-heading">
              <div>
                <p class="section-kicker">Plan history</p>
                <h2>Recent strategy runs</h2>
              </div>
            </div>
            <div id="plan-history" class="stack-list"></div>
          </article>
        </section>

        <section class="panel">
          <div class="panel-heading">
            <div>
              <p class="section-kicker">Inventory</p>
              <h2>Test portfolio health</h2>
            </div>
          </div>
          <div id="catalog-grid" class="catalog-grid"></div>
        </section>
      </main>
    </div>

    <script src="/static/app.js" defer></script>
  </body>
</html>
"""
