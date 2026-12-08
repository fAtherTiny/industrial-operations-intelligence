from datetime import timedelta

from .analytics import downtime, energy, maintenance, production, quality
from .anomaly_detection import detect_anomalies


def build_insights(filters, tariff=0.14):
    p=production(filters); d=downtime(filters); e=energy(filters,tariff); q=quality(filters); m=maintenance(filters)
    findings=[]
    def add(key,title,severity,entity,description,evidence,baseline,action,benefit,limitations):
        findings.append({"id":key,"title":title,"severity":severity,"entity":entity,"description":description,
            "evidence":evidence,"baseline":baseline,"recommended_action":action,"expected_benefit":benefit,
            "classification":"analytical finding","evidence_strength":"moderate" if len(evidence)>1 else "limited",
            "hypothesis":"A contributing factor is possible; the evidence does not establish causation.",
            "assumptions":["All measurements are synthetic demonstration records."],"limitations":limitations})
    if p["target_units"]>0 and p["attainment_pct"] is not None and p["attainment_pct"]<95:
        add("production-attainment","Production below configured target","high","Selected production scope",
            f"Recorded output reached {p['attainment_pct']:.1f}% of the configured target.",
            [{"actual_units":p["actual_units"]},{"target_units":p["target_units"]},{"variance_units":p["variance_units"]}],
            "Target attainment of 100%","Compare shift-level production and downtime timelines; validate scheduling and material availability.",
            "Potential recovery of some production shortfall if an actionable constraint is confirmed.","A shortfall alone does not identify its cause.")
    if d["unplanned_minutes"]>180:
        add("unplanned-downtime","Elevated unplanned downtime","high","Selected equipment scope",
            f"{d['unplanned_minutes']/60:.1f} hours of unplanned downtime overlap the selected period.",
            [{"unplanned_minutes":d["unplanned_minutes"]},{"event_count":d["event_count"]}],
            "No site-specific baseline is assumed","Review event logs, work orders, and asset history before determining corrective action.",
            "Potential availability improvement; no savings are claimed.","Event logs may not capture all operational interruptions.")
    if e["intensity_kwh_per_unit"] is not None and e["intensity_kwh_per_unit"]>0.48:
        add("energy-intensity","Energy intensity warrants review","medium","Selected energy scope",
            f"Energy intensity is {e['intensity_kwh_per_unit']:.4f} kWh per unit.",
            [{"total_kwh":e["total_kwh"]},{"units_produced":e["units_produced"]},{"intensity_kwh_per_unit":e["intensity_kwh_per_unit"]}],
            "Compare with another equivalent operating period; this demo threshold is a screening rule.",
            "Inspect meter readings, asset operating modes, and product mix before changing settings.",
            f"Estimated period energy cost is {e['estimated_cost']:.2f} at {e['tariff_per_kwh']:.3f}/kWh.",
            "The screening threshold is not an engineering limit and product mix affects comparisons.")
    if q["deviation_rate_pct"] is not None and q["deviation_rate_pct"]>8:
        add("quality-deviation","Out-of-specification rate is elevated","high","Selected inspection scope",
            f"{q['deviation_rate_pct']:.1f}% of valid inspections are outside recorded specification limits.",
            [{"valid_inspections":q["valid_inspections"]},{"out_of_spec":q["out_of_spec"]},{"rate_pct":q["deviation_rate_pct"]}],
            "Rate is calculated over valid inspections only","Review batch, calibration, sampling, and process records with quality personnel.",
            "Earlier investigation may limit repeated deviations; impact is qualitative.",
            "Association with operating conditions does not prove causation.")
    if m["overdue_count"]:
        add("maintenance-backlog","Overdue maintenance work orders","medium","Maintenance backlog",
            f"{m['overdue_count']} open work orders are past their due dates.",
            [{"open_count":m["open_count"]},{"overdue_count":m["overdue_count"]}],
            "Due dates are treated as overdue when earlier than period end","Review overdue orders by criticality and confirm current status with maintenance planning.",
            "Improved backlog visibility; no avoided failures or savings are assumed.",
            "Priority is a heuristic work-order field, not a failure probability.")
    ml=detect_anomalies(filters["start"],filters["end"])
    for item in ml.get("anomalies",[])[:5]:
        findings.append({"id":f"ml-{item['date']}-{item['line'].replace(' ','-')}","title":"ML-detected unusual operating pattern",
            "severity":"medium","entity":item["line"],"description":item["explanation"],"evidence":[{"date":item["date"]},{"line":item["line"]},
            {"intensity_kwh_per_unit":round(item["intensity"],4)},{"anomaly_score":item["anomaly_score"]}],
            "baseline":{"median_intensity":item["baseline_intensity"]},"recommended_action":"Verify meter data and compare production mix, shift conditions, and recent maintenance records.",
            "expected_benefit":"Earlier review of unusual observations; no causal claim or savings estimate.",
            "classification":"machine-learning flag","evidence_strength":"limited","hypothesis":"The multivariate pattern is unusual relative to this generated dataset.",
            "assumptions":["Isolation Forest fitted to available selected-period features."],"limitations":"Anomaly score is not a probability; contamination and synthetic data affect results."})
    return sorted(findings,key=lambda x:({"high":0,"medium":1,"low":2}.get(x["severity"],3),x["id"]))
