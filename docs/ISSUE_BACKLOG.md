# Milestones and Issue Backlog

These milestone and issue definitions are local planning artifacts. They have not been published to GitHub.

## M1 — Foundation and Synthetic Data
Exit criteria: Flask factory initializes; relational schema is created; seeded dataset is reproducible and covers >=90 days; validation and repeatable seeding work.
- IOIP-01 configuration and Flask skeleton
- IOIP-02 SQLAlchemy database models
- IOIP-03 deterministic synthetic generator
- IOIP-04 validation and repeatable seeding

## M2 — Analytics Engine
Exit criteria: KPI formulas and missing-denominator behavior are tested; anomaly pipeline handles small data and exposes evidence.
- IOIP-05 production analytics
- IOIP-06 reliability analytics
- IOIP-07 energy and quality analytics
- IOIP-08 maintenance analytics
- IOIP-09 ML anomaly detection

## M3 — Flask Application and API
Exit criteria: application factory, page blueprints, consistent JSON errors, and validated query filters.
- IOIP-10 application factory and core routes
- IOIP-11 production and overview endpoints
- IOIP-12 operational and insight endpoints

## M4 — Interactive Website
Exit criteria: all operational pages render, filters submit to server, charts use live calculated results, responsive navigation works.
- IOIP-13 executive dashboard
- IOIP-14 production and equipment pages
- IOIP-15 energy, quality, maintenance pages
- IOIP-16 methodology and project information

## M5 — AI-Assisted Insights
Exit criteria: findings are evidence-backed and data-derived; ML and rules are distinguished; recommendation assumptions are visible.
- IOIP-17 evidence-backed insight generation
- IOIP-18 recommendation prioritization
- IOIP-19 insights interface

## M6 — Release and Verification
Exit criteria: tests and CI configuration exist; Docker configuration exists; clean-start instructions and limitations are documented.
- IOIP-20 tests and CI
- IOIP-21 Docker support
- IOIP-22 documentation and release verification

## Issue acceptance details
Each issue has a matching Markdown draft under `docs/issues/` with description, implementation tasks, dependencies, and testable acceptance criteria.
