from datetime import date, datetime, time, timedelta

import numpy as np
from sqlalchemy import func, select

from ..extensions import db
from ..models import (
    Asset,
    DowntimeEvent,
    EnergyReading,
    EquipmentStatusEvent,
    MaintenanceWorkOrder,
    Product,
    ProductionRecord,
    ProductionTarget,
    QualityInspection,
)


def parse_filters(args):
    end_raw=args.get("end")
    start_raw=args.get("start")
    try:
        end=date.fromisoformat(end_raw) if end_raw else date.today()
        start=date.fromisoformat(start_raw) if start_raw else end-timedelta(days=29)
    except ValueError:
        raise ValueError("Dates must use YYYY-MM-DD format")
    if start>end: raise ValueError("start must be on or before end")
    if (end-start).days>730: raise ValueError("Date range cannot exceed 731 days")
    line=args.get("line") or None
    if line and line not in ("Line A","Line B","Line C"): raise ValueError("Invalid line")
    shift=args.get("shift") or None
    if shift and shift not in ("Day","Evening","Night"): raise ValueError("Invalid shift")
    return {"start":start,"end":end,"line":line,"shift":shift,"product":args.get("product") or None,"asset":args.get("asset") or None}

def _date_bounds(f):
    return datetime.combine(f["start"],time.min),datetime.combine(f["end"]+timedelta(days=1),time.min)

def production(f):
    lo,hi=_date_bounds(f)
    q=ProductionRecord.query.filter(ProductionRecord.timestamp>=lo,ProductionRecord.timestamp<hi)
    tq=ProductionTarget.query.filter(ProductionTarget.date>=f["start"],ProductionTarget.date<=f["end"])
    if f["line"]: q=q.filter_by(line=f["line"]); tq=tq.filter_by(line=f["line"])
    if f["shift"]: q=q.filter_by(shift=f["shift"]); tq=tq.filter_by(shift=f["shift"])
    if f["product"]:
        try: pid=int(f["product"])
        except ValueError: raise ValueError("product must be a numeric product ID")
        q=q.filter_by(product_id=pid); tq=tq.filter_by(product_id=pid)
    rows=q.all()
    target_rows=tq.all()
    actual=float(sum(r.units_produced for r in rows))
    target=float(sum(r.target_units for r in target_rows))
    by_day={}
    for r in rows: by_day[r.timestamp.date().isoformat()]=by_day.get(r.timestamp.date().isoformat(),0)+r.units_produced
    by_line={}
    for r in rows: by_line[r.line]=by_line.get(r.line,0)+r.units_produced
    return {"actual_units":round(actual,2),"target_units":round(target,2),"variance_units":round(actual-target,2),
        "attainment_pct":round(actual/target*100,2) if target>0 else None,"record_count":len(rows),
        "daily":[{"date":k,"units":round(v,2)} for k,v in sorted(by_day.items())],
        "by_line":[{"line":k,"units":round(v,2)} for k,v in sorted(by_line.items())]}

def downtime(f):
    lo,hi=_date_bounds(f)
    q=DowntimeEvent.query.filter(DowntimeEvent.start_time<hi, DowntimeEvent.end_time.isnot(None),DowntimeEvent.end_time>lo)
    if f["line"]: q=q.join(Asset).filter(Asset.line==f["line"])
    if f["asset"]: q=q.filter(DowntimeEvent.asset_id==f["asset"])
    events=q.all()
    # Clip intervals and merge overlaps per asset, avoiding double-counting.
    intervals={}
    for e in events:
        a=max(e.start_time,lo); b=min(e.end_time,hi)
        intervals.setdefault(e.asset_id,{"planned":[],"unplanned":[]})["planned" if e.planned else "unplanned"].append((a,b))
    totals={"planned_minutes":0.0,"unplanned_minutes":0.0}
    for parts in intervals.values():
        for kind in ("planned","unplanned"):
            merged=[]
            for a,b in sorted(parts[kind]):
                if merged and a<=merged[-1][1]: merged[-1]=(merged[-1][0],max(merged[-1][1],b))
                else: merged.append((a,b))
            totals[kind+"_minutes"]+=sum((b-a).total_seconds()/60 for a,b in merged)
    total=totals["planned_minutes"]+totals["unplanned_minutes"]
    return {k:round(v,2) for k,v in totals.items()} | {"total_minutes":round(total,2),"event_count":len(events),
        "events":[{"id":e.id,"asset_id":e.asset_id,"start":e.start_time.isoformat(),"end":e.end_time.isoformat(),"planned":e.planned,"reason":e.reason,"severity":e.severity} for e in events]}

def energy(f, tariff=0.14):
    lo,hi=_date_bounds(f)
    q=EnergyReading.query.filter(EnergyReading.timestamp>=lo,EnergyReading.timestamp<hi)
    if f["line"]: q=q.filter_by(line=f["line"])
    if f["asset"]: q=q.filter_by(asset_id=f["asset"])
    readings=q.all()
    total=sum(r.energy_kwh for r in readings)
    p=ProductionRecord.query.filter(ProductionRecord.timestamp>=lo,ProductionRecord.timestamp<hi)
    if f["line"]: p=p.filter_by(line=f["line"])
    if f["shift"]: p=p.filter_by(shift=f["shift"])
    if f["product"]:
        try:p=p.filter_by(product_id=int(f["product"]))
        except ValueError:raise ValueError("product must be a numeric product ID")
    units=sum(r.units_produced for r in p.all())
    by_line={}
    for r in readings: by_line[r.line]=by_line.get(r.line,0)+r.energy_kwh
    return {"total_kwh":round(total,2),"units_produced":round(units,2),"intensity_kwh_per_unit":round(total/units,4) if units>0 else None,
        "estimated_cost":round(total*tariff,2),"tariff_per_kwh":tariff,"reading_count":len(readings),
        "by_line":[{"line":k,"kwh":round(v,2)} for k,v in sorted(by_line.items())]}

def quality(f):
    lo,hi=_date_bounds(f)
    q=QualityInspection.query.filter(QualityInspection.timestamp>=lo,QualityInspection.timestamp<hi)
    if f["line"]: q=q.filter_by(line=f["line"])
    if f["product"]:
        try:q=q.filter_by(product_id=int(f["product"]))
        except ValueError:raise ValueError("product must be a numeric product ID")
    rows=q.all(); valid=[r for r in rows if r.valid and r.measured_value is not None]
    bad=[r for r in valid if r.measured_value<r.lower_spec or r.measured_value>r.upper_spec]
    by_product={}
    for r in valid:
        p=r.product.name
        item=by_product.setdefault(p,{"product":p,"valid":0,"out_of_spec":0})
        item["valid"]+=1
        if r in bad:item["out_of_spec"]+=1
    return {"inspection_count":len(rows),"valid_inspections":len(valid),"out_of_spec":len(bad),
        "deviation_rate_pct":round(len(bad)/len(valid)*100,2) if valid else None,"by_product":list(by_product.values())}

def maintenance(f):
    q=MaintenanceWorkOrder.query
    if f["asset"]:q=q.filter_by(asset_id=f["asset"])
    if f["line"]:q=q.join(Asset).filter(Asset.line==f["line"])
    rows=q.all(); now=datetime.combine(f["end"],time.max)
    open_rows=[r for r in rows if r.status.lower() not in ("completed","closed","cancelled")]
    overdue=[r for r in open_rows if r.due_at<now]
    return {"open_count":len(open_rows),"overdue_count":len(overdue),
        "by_priority":{p:sum(1 for r in open_rows if r.priority.lower()==p) for p in ("high","medium","low")},
        "work_orders":[{"id":r.id,"asset_id":r.asset_id,"line":r.asset.line,"title":r.title,"priority":r.priority,"status":r.status,
        "created_at":r.created_at.isoformat(),"due_at":r.due_at.isoformat(),"overdue":r in overdue} for r in sorted(rows,key=lambda x:(x.due_at,x.id))]}

def equipment(f):
    assets=Asset.query
    if f["line"]:assets=assets.filter_by(line=f["line"])
    if f["asset"]:assets=assets.filter_by(id=f["asset"])
    return [{"id":a.id,"name":a.name,"line":a.line,"type":a.asset_type,"criticality":a.criticality,
        "status":(EquipmentStatusEvent.query.filter_by(asset_id=a.id).order_by(EquipmentStatusEvent.timestamp.desc()).first().status
                  if EquipmentStatusEvent.query.filter_by(asset_id=a.id).first() else "unknown")} for a in assets.order_by(Asset.line,Asset.id).all()]

def overview(f, tariff=0.14):
    p=production(f); d=downtime(f); e=energy(f,tariff); q=quality(f); m=maintenance(f)
    scheduled_days=(f["end"]-f["start"]).days+1
    scheduled_minutes=scheduled_days*3*3*480
    return {"production":p,"downtime":d,"energy":e,"quality":q,"maintenance":m,"equipment":equipment(f),
        "kpis":{"production_units":p["actual_units"],"target_attainment_pct":p["attainment_pct"],
        "unplanned_downtime_hours":round(d["unplanned_minutes"]/60,2),"energy_intensity":e["intensity_kwh_per_unit"],
        "quality_deviation_pct":q["deviation_rate_pct"],"open_work_orders":m["open_count"]},
        "period":{"start":f["start"].isoformat(),"end":f["end"].isoformat()}}
