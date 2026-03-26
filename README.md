# SuiteSage

SuiteSage is an intelligent QA release-planning platform built for teams that already have automated suites but still struggle with one of the hardest decisions in delivery:

Which tests should we trust, run, and prioritize for this release?

Instead of being another test runner, SuiteSage acts as a decision layer above automation. It catalogs your tests, tracks execution history, identifies flaky coverage, and generates a risk-based release plan based on changed components and the time you actually have.

## Why this project matters

Most QA teams already own a mix of smoke tests, regression suites, API checks, and environment validations. The real bottleneck is deciding what to run for each release window when time is limited and risk is uneven.

SuiteSage solves that problem by combining:

- a structured test inventory
- execution-history analytics
- flakiness detection
- risk scoring
- budget-aware release planning

## Features

- Intelligent release planner with `balanced`, `speed`, and `risk` modes
- SQLite-backed test inventory and execution history
- Flakiness analysis and risk heatmap
- Browser dashboard with zero external frontend dependencies
- JSON API endpoints for automation or future integration
- Seed data so the app feels real on first launch
- Unit tests for planning and repository behavior

## Stack

- Python 3.11+
- SQLite
- Standard-library HTTP server
- Vanilla HTML, CSS, and JavaScript

No C#, C, or C++ is involved.

## Run locally

```bash
cd SuiteSage
python3 -m suite_sage.main
```

Open `http://127.0.0.1:8765`.

## Useful commands

Run with a different port:

```bash
python3 -m suite_sage.main --port 9000
```

Reset the database and reseed the sample data:

```bash
python3 -m suite_sage.main --reset-db --seed-only
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

## Project structure

```text
SuiteSage/
  suite_sage/
    intelligence/   # risk scoring and plan generation
    services/       # persistence and query layer
    web/            # HTTP server and browser UI
  tests/            # unit tests
  data/             # SQLite database is created here at runtime
```

## API endpoints

- `GET /health`
- `GET /api/dashboard`
- `GET /api/tests`
- `POST /api/tests`
- `GET /api/executions`
- `POST /api/executions`
- `GET /api/plans`
- `POST /api/plans/generate`

## Product direction

SuiteSage is intentionally built as a clean starting point for a bigger platform. Easy next upgrades include:

- importing real execution logs from CI
- mapping changed files to components automatically
- connecting live test runners
- adding role-based access for QA leads and release managers
