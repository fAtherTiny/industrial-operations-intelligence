# Industrial Operations Intelligence Platform (IOIP)

**INDEPENDENT CONCEPT DEMONSTRATION** · Flask · SQLite · SQLAlchemy · scikit-learn

IOIP is a multi-page industrial analytics demonstration for the fictional **Northstar Chemicals — Synthetic Demonstration Plant**. It generates linked fictional records, calculates operational KPIs, flags unusual daily line patterns with Isolation Forest, and presents evidence-backed findings for human review.

> This is an independent prototype developed to demonstrate how software engineering, data analytics, and AI-assisted decision support could support industrial decision-making. It uses fictional, synthetically generated data and does not use BASF confidential data or connect to BASF systems. It is not affiliated with or endorsed by BASF.

## Features

- Nine operational pages including executive overview, production, equipment reliability, energy, quality, maintenance, insights, data quality, and about/methodology.
- Flask application factory and blueprints; SQLAlchemy relational models; local SQLite persistence.
- Deterministic synthetic generator with configurable date horizon and seed; three lines, nine assets, three shifts, product catalog, targets, production, energy, quality, downtime, status events, and maintenance work orders.
- Production attainment/variance, shift-aware merged downtime intervals, shift- and product-aligned energy intensity and tariff-based estimated cost, valid-inspection deviation rate, and overdue work orders.
- Genuine scikit-learn Isolation Forest over daily line-level energy intensity and output features.
- Rule-based findings and ML flags are distinguishable; findings include evidence, proposed actions, assumptions, and limitations.
- Responsive HTML/CSS interface with Plotly.js charts; validated JSON endpoints; Pytest suite; CI workflow; Docker Compose with persistent volume.
- No external AI key or paid infrastructure required. Plotly.js is loaded from a CDN; the rest of the application runs locally.

## Architecture

```mermaid
flowchart TD
  A[Synthetic generator] --> B[Validation and SQLite / SQLAlchemy]
  B --> C[Analytics and feature engineering]
  C --> D[Industrial KPI services]
  C --> E[Isolation Forest]
  D --> F[Evidence-backed insight engine]
  E --> F
  F --> G[Recommendation prioritization]
  G --> H[Flask blueprints and JSON API]
  H --> I[Jinja2 pages and Plotly.js]
  I --> J[Human review]
```

## Requirements

- Python 3.10–3.12 recommended (Python 3.13 may work depending on wheel availability).
- pip and optionally Docker Compose.
- No commercial API credentials.

## Local setup

```bash
git clone <your-repository-url>
cd industrial-operations-intelligence
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
cp .env.example .env  # Windows: copy .env.example .env
python scripts/verify_installation.py
flask --app wsgi:app run
```

Open `http://127.0.0.1:5000`. On first app startup, an empty database is initialized and seeded automatically. Default SQLite location is Flask's `instance/ioip.db` relative to the application instance path. To regenerate intentionally:

```bash
python scripts/seed_database.py --days 120 --seed 42 --reset
```

The generator accepts 1–730 days. A fixed seed makes equivalent configurations reproducible. Avoid using `--reset` on data you wish to retain.

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `SECRET_KEY` | local demo value | Flask signing key; set a unique secret for deployment |
| `DATABASE_URL` | `sqlite:///ioip.db` | SQLAlchemy connection URL |
| `SYNTHETIC_DAYS` | `120` | Initial generated history (1–730) |
| `SYNTHETIC_SEED` | `42` | Random seed |
| `ENERGY_TARIFF_PER_KWH` | `0.14` | Fictional cost assumption per kWh |
| `COOKIE_SECURE` | `0` | Set `1` behind HTTPS |
| `LOG_LEVEL` | `INFO` | Application log level |

## Pages

- `/` and `/dashboard`: overview KPIs, trend charts, and current findings.
- `/production`: output, target, variance, and line comparisons.
- `/equipment`: inventory and downtime event history.
- `/energy`: consumption, intensity, estimated cost.
- `/quality`: valid inspections and out-of-specification rate.
- `/maintenance`: open/overdue work orders and priorities.
- `/insights`: rule-based findings and ML anomaly flags.
- `/data-quality`: counts and validation report.
- `/about`: project context and ethical boundary.

Most operational pages support `start`, `end`, `line`, and `shift` query parameters. API endpoints additionally accept `product` and `asset` where relevant. Dates must be ISO format `YYYY-MM-DD`; the maximum query span is 731 calendar days.

## API

All endpoints return JSON. Invalid filter parameters return HTTP 400 with an `error.code` and `error.message`.

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Service/database health |
| `GET /api/overview` | Combined KPIs and summaries |
| `GET /api/production` | Production volume, target, variance, trends |
| `GET /api/equipment` | Asset inventory |
| `GET /api/downtime` | Downtime intervals and merged durations |
| `GET /api/energy` | kWh, intensity, estimated tariff cost |
| `GET /api/quality` | Valid inspections and deviation rate |
| `GET /api/maintenance` | Work-order backlog |
| `GET /api/insights` | Current findings |
| `GET /api/recommendations` | Findings with ranked display order |
| `GET /api/data-quality` | Counts and validation issues |

Example:

```bash
curl 'http://127.0.0.1:5000/api/overview?start=2026-01-01&end=2026-01-30&line=Line%20B'
curl 'http://127.0.0.1:5000/api/insights?start=2026-01-01&end=2026-01-30'
```

Example response shape (values vary with dates and seed):

```json
{
  "period": {"start": "2026-01-01", "end": "2026-01-30"},
  "kpis": {
    "production_units": 12345.0,
    "target_attainment_pct": 96.4,
    "unplanned_downtime_hours": 6.2,
    "energy_intensity": 0.31,
    "quality_deviation_pct": 5.8,
    "open_work_orders": 12
  }
}
```

## KPI definitions

- **Target attainment (%)** = actual output / configured target × 100. Undefined if target is zero.
- **Production variance (units)** = actual output − target output.
- **Energy intensity (kWh/unit)** = energy readings / produced units for selected scope; unavailable if output is zero.
- Energy meter readings are assigned to the synthetic shift beginning at 06:00, 14:00, or 22:00; post-midnight readings belong to the previous day's night shift. Product-scoped energy matches the product logged for that line and shift.
- **Quality deviation (%)** = valid out-of-spec inspections / valid inspections × 100. Missing measurements are excluded from valid denominator.
- **Downtime** = event intervals clipped to selected period, merged per asset and planned/unplanned class; open-ended events are excluded and reported by data-quality checks.
- **Estimated energy cost** = kWh × configured tariff. It is a scenario estimate, not realized savings or a real invoice.

See `docs/KPI_DEFINITIONS.md` for scope and limitations.

## Synthetic scenarios

The generator deliberately seeds repeated unplanned vibration-alarm events on asset `B-03`, a final-period production shortfall on Line B, elevated energy use on Line C in the final 12 days, a temporary increase in inspection deviations for Solvents-family output, and overdue maintenance work orders. Scenarios are generated as records, not permanent dashboard narratives. ML flags are separately generated by the fitted Isolation Forest and can vary with seed and selected period.

## ML and insight methodology

The Isolation Forest uses daily line-level energy intensity and units produced. It fits to observations within the selected period, requiring at least 20 usable rows; shorter/smaller periods return `insufficient_data`. Scores are uncalibrated anomaly rankings, not failure probabilities. The rule-based engine independently screens target attainment, downtime, energy intensity, quality deviations, and overdue work orders. Findings include observed evidence and explicitly state that correlation does not prove causation. No LLM is required.

## Testing and code quality

```bash
pytest
ruff check app tests scripts --ignore E501,F401,F841
python scripts/verify_installation.py
```

Tests use an isolated in-memory SQLite database. The default CI matrix uses Python 3.11 and 3.12.

## Docker

```bash
docker compose up --build
# Open http://127.0.0.1:8000
docker compose down
```

Compose persists SQLite at `/app/instance/ioip.db` in the named `ioip_data` volume. Configure `SECRET_KEY` in the shell or `.env` for deployed use. Container startup uses Gunicorn, not Flask debug mode.

## Repository structure

```text
app/
  models.py                 SQLAlchemy relational models
  routes/                   Server-rendered pages and JSON API blueprints
  services/
    data_generator.py       Seeded synthetic linked records
    data_validation.py      Data-quality checks and coverage
    analytics.py            Production, reliability, energy, quality, maintenance
    anomaly_detection.py    scikit-learn Isolation Forest
    insights.py              Evidence-backed rule and ML findings
  templates/                Shared Jinja layout and nine pages
  static/css/styles.css     Responsive visual system
  static/js/charts.js       Plotly chart rendering
tests/                      Pytest fixtures and behavior tests
scripts/                    Seed and smoke-verification commands
docs/                       Specification, methodology, dictionary, KPIs, backlog
docs/issues/                22 issue drafts, ready to copy into GitHub
.github/                    CI, issue templates, pull-request template
```

## Roadmap / milestones

Six milestones and 22 issue drafts are documented in `docs/ISSUE_BACKLOG.md` and `docs/issues/`. These are local repository artifacts; they have not been published to GitHub. See `docs/ISSUE_BACKLOG.md` for milestone exit criteria.

## Known limitations

- This is a demonstration dataset and does not represent observed industrial performance.
- The seeded target and energy patterns are intentionally simple. The data generator provides coherent associations, not a full physical process simulation.
- Availability is not displayed as a site KPI because scheduled time and downtime event coverage are not sufficiently complete to support a defensible asset-level figure.
- MTBF/MTTR are omitted because failure and repair cycles are not consistently identified.
- Current ML features are limited to daily line-level intensity and production volume; the model is exploratory and unvalidated for operational deployment.
- Some validation checks are demonstration-level, not a complete industrial data-governance framework.
- Charts load Plotly.js from a CDN and require network access for chart rendering; server-rendered values and APIs remain available without it.
- Database schema changes currently require a fresh/reset local demo database; formal migrations are not configured.
- No authentication, process-control interface, or external LLM integration is included.

## Responsible use

Use only for learning, portfolio demonstration, and engineering discussion. Do not use synthetic findings to make real process-control, maintenance-safety, product-release, or financial decisions. Validate all methods with qualified domain experts and real, authorized data before any production application.

## License

MIT. See `LICENSE`.
