# Architecture

## Runtime
`wsgi.py` creates the Flask application through `app.create_app()`. The factory loads environment configuration, initializes SQLAlchemy, registers blueprints, creates missing tables, and seeds an empty database.

## Layers
- `app/models.py`: relational entities and constraints.
- `app/services/data_generator.py`: seeded data generation and repeatable initialization.
- `app/services/data_validation.py`: table coverage and selected measurement integrity checks.
- `app/services/analytics.py`: validated filters and KPI calculations.
- `app/services/anomaly_detection.py`: scikit-learn Isolation Forest on daily line-level features.
- `app/services/insights.py`: evidence objects, screening rules, ML flags, hypotheses, next actions, assumptions, limitations.
- `app/routes/main.py`: HTML route coordination.
- `app/routes/api.py`: JSON endpoints and HTTP 400 filter errors.
- `app/templates/`: shared Jinja2 shell and page templates.
- `app/static/`: responsive CSS and Plotly chart renderer.

## Data flow
Synthetic generator → SQLAlchemy persistence → filter parsing → analytics → anomaly detection/insight engine → server-rendered page or JSON endpoint → human review.

## Decisions and trade-offs
SQLite keeps setup local and simple. Naive timestamps are treated consistently as UTC-like demo timestamps, with date boundaries built from calendar dates. The generator uses daily production by line/shift and asset-level energy readings. No API key is required. Schema migrations are not configured; reset/regeneration is intended for the demo.

## Operational cautions
Do not treat the generated data as a validated process simulation. The Isolation Forest fits to selected-period data, so its baseline changes with the selected period. Findings are screening signals, not diagnoses.
