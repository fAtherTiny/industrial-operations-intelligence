from flask import current_app
from sqlalchemy import func

from ..extensions import db
from ..models import (
    Asset,
    DowntimeEvent,
    EnergyReading,
    MaintenanceWorkOrder,
    Product,
    ProductionRecord,
    ProductionTarget,
    QualityInspection,
)


def quality_report():
    models=[Product,Asset,ProductionRecord,ProductionTarget,DowntimeEvent,EnergyReading,QualityInspection,MaintenanceWorkOrder]
    counts={m.__tablename__:db.session.query(func.count()).select_from(m).scalar() or 0 for m in models}
    issues=[]
    for r in ProductionRecord.query.all():
        if r.units_produced<0 or r.units_scrapped<0:issues.append({"table":"production_records","id":r.id,"issue":"negative production measurement"})
    for r in EnergyReading.query.all():
        if r.energy_kwh<0:issues.append({"table":"energy_readings","id":r.id,"issue":"negative energy measurement"})
    for r in DowntimeEvent.query.all():
        if r.end_time and r.end_time<r.start_time:issues.append({"table":"downtime_events","id":r.id,"issue":"end before start"})
        if not r.end_time:issues.append({"table":"downtime_events","id":r.id,"issue":"missing end timestamp"})
    for r in QualityInspection.query.all():
        if r.measured_value is None:issues.append({"table":"quality_inspections","id":r.id,"issue":"missing measurement; excluded from valid denominator"})
    total=sum(counts.values())
    return {"status":"issues_found" if issues else "clean","records_examined":total,"table_counts":counts,"issue_count":len(issues),
        "issues":issues[:200],"truncated":len(issues)>200,"duplicate_check":"Database primary keys and declared unique constraints prevent duplicate IDs/targets.",
        "corrective_actions":"No raw observations are silently imputed or modified; invalid/missing values are reported and excluded where appropriate.",
        "generation":{"synthetic":True,
            "configured_seed":current_app.config.get("SYNTHETIC_SEED"),
            "configured_days":current_app.config.get("SYNTHETIC_DAYS")}}
