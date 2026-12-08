# Data Dictionary

Timestamps are naive Python `datetime` values used consistently as UTC-like synthetic timestamps. Calendar reporting filters use date boundaries. All measurements are fictional.

| Table | Important fields | Meaning / units | Relationships |
|---|---|---|---|
| `product_catalog` | id, name, family, target_units_per_shift, quality_tolerance | Product family metadata; units/shift and fictional tolerance | Referenced by production, targets, inspections |
| `equipment_assets` | id, line, name, asset_type, criticality, commissioned_at | Fictional asset inventory | Referenced by downtime, energy, status, work orders |
| `production_targets` | date, line, shift, product_id, target_units | Configured units per line/shift/product/date | FK product; unique date/line/shift/product |
| `production_records` | timestamp, line, shift, product_id, units_produced, units_scrapped, scheduled_minutes | Output in units, scrapped units, scheduled minutes | FK product |
| `equipment_status_events` | asset_id, timestamp, status, note | Timestamped status label | FK asset |
| `downtime_events` | asset_id, start_time, end_time, planned, reason, severity | Event interval; minutes derived from timestamps | FK asset |
| `energy_readings` | timestamp, line, asset_id, energy_kwh | Energy measurement in kWh | FK asset |
| `quality_inspections` | timestamp, line, product_id, measured_value, lower_spec, upper_spec, valid | Synthetic measured value and specification limits | FK product |
| `maintenance_work_orders` | asset_id, title, priority, status, created_at, due_at, completed_at, description | Maintenance request lifecycle | FK asset |

## Identifier and category conventions
- Lines: `Line A`, `Line B`, `Line C`.
- Shifts: `Day`, `Evening`, `Night`.
- Asset IDs: line letter + equipment suffix, e.g. `B-03`.
- Status: operational state is separate from work-order status.
- Priority: low/medium/high heuristic category.
