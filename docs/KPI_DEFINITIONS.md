# KPI Definitions

## Production output
- Purpose: summarize recorded produced units in the selected period.
- Formula: sum(`units_produced`).
- Unit: units.
- Data: `production_records`.
- Aggregation: selected timestamp range, optionally line, shift, product.
- Missing policy: missing records are not fabricated; absent data sums to zero and should be interpreted alongside record coverage.
- Limitation/test: target coverage must be checked before interpreting attainment. Tested in `tests/test_app.py`.

## Target attainment
- Formula: `sum(actual units) / sum(target units) * 100`.
- Numerator: recorded produced units.
- Denominator: matching configured targets.
- Unit: percent.
- Undefined when target <= 0.
- Limitation: below-target output does not identify cause.

## Production variance
- Formula: actual output − configured target output.
- Unit: units. Negative means shortfall.
- Same filters and period should be applied to numerator and denominator.

## Downtime
- Formula: duration of event interval intersecting selected period; start/end clipped to period bounds and intervals merged per asset within planned/unplanned class.
- Unit: minutes/hours.
- Missing policy: events with no end time are excluded from duration and flagged by validation.
- Limitation: no availability KPI is reported because full scheduled-time and event coverage are not established. MTBF/MTTR are omitted because event/repair lifecycle definitions are insufficient.

## Energy consumption
- Formula: sum(`energy_kwh`) for selected line/asset/date scope.
- Unit: kWh.
- Limitation: meter coverage is synthetic and may not represent all plant loads.

## Energy intensity
- Formula: selected energy kWh / selected production units.
- Unit: kWh/unit.
- Undefined when output <= 0. Product/shift filters affect output; energy readings are filtered by line/asset/date only. When product or shift filters are used, denominator scope differs from energy scope; interpret with care.

## Estimated energy cost
- Formula: total kWh × `ENERGY_TARIFF_PER_KWH`.
- Unit: configured currency units, unspecified currency by design.
- Classification: estimated, never realized savings.
- Limitation: excludes demand charges, taxes, time-of-use rates, and non-energy costs.

## Quality deviation rate
- Formula: out-of-spec valid inspections / valid inspections × 100.
- Valid denominator: `valid=True` and non-null measurement.
- Out-of-spec: measured value below lower specification or above upper specification.
- Unit: percent.
- Undefined when no valid inspections.
- Limitation: does not account for rework or first-pass yield; no causal inference.

## Maintenance backlog
- Open: status not in completed, closed, cancelled.
- Overdue: open and due timestamp before the end of selected period.
- Unit: work orders.
- Priority categories are descriptive scheduling labels, not probabilities of failure.
