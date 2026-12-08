# Methodology and Responsible Interpretation

## Synthetic data
NumPy and Python random generators use a configurable seed. The default horizon is 120 calendar days. The generator creates 3 lines, 9 assets, 3 shifts, 3 product families, target and production records per shift, asset-level energy readings, inspection samples, downtime events, status snapshots, and work orders. A final-period production shortfall is seeded on Line B, repeated vibration downtime on B-03, elevated energy readings on Line C, a temporary Solvents inspection deviation increase, and an overdue maintenance backlog. These are designed demonstration scenarios, not empirical findings.

## Validation
Selected negative production/energy values, invalid downtime intervals, missing event ends, and missing quality values are reported. Source records are not silently rewritten or imputed. SQL primary keys and uniqueness constraints enforce identifier integrity.

## ML
Isolation Forest is fitted per selected date range to daily line-level energy intensity and output. A minimum of 20 valid feature rows is required. The model uses a fixed random seed and a bounded contamination setting. Anomaly scores rank unusualness and are not probabilities. Because the generator does not provide independent labels for every daily observation, the project makes no precision/recall claim.

## Evidence and insights
Rule-based screening conditions and ML flags are tagged separately. Evidence fields include current calculated values. Hypotheses are explicitly non-causal and recommendations ask a human to verify context. No LLM is used in the default build.

## Recommendation prioritization
Findings are sorted by transparent severity order (high, medium, low) and stable ID. This is a simple deterministic triage ordering, not a calibrated multi-factor risk score. Expected benefits are qualitative or cost context only; no realized savings are claimed.

## Limitations
This is not a process simulator, industrial historian, reliability engineering package, or validated operational decision system. Generated records simplify physical relationships. Validate data, assumptions, units, and model behavior before any real-world use.
