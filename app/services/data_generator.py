"""Deterministic fictional plant data. All timestamps are naive UTC for local demo consistency."""
import random
from datetime import datetime, time, timedelta, timezone

import numpy as np
from sqlalchemy import select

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

LINES = ("Line A", "Line B", "Line C")
SHIFTS = ("Day", "Evening", "Night")
PRODUCTS = (("Polymer Alpha", "Polymers", 900, 5.0), ("Solvent Beta", "Solvents", 820, 2.0), ("Resin Gamma", "Resins", 760, 3.5))

def generate_data(days=120, seed=42, end_date=None):
    """Create coherent linked records for a configurable period; returns counts."""
    if days < 1 or days > 730:
        raise ValueError("days must be between 1 and 730")
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)
    end = end_date or datetime.now(timezone.utc).date()
    start = end - timedelta(days=days-1)
    products = []
    for name, family, target, tol in PRODUCTS:
        p = Product(name=name, family=family, target_units_per_shift=target, quality_tolerance=tol)
        db.session.add(p); products.append(p)
    db.session.flush()
    assets = []
    for line in LINES:
        for suffix, kind in (("01", "Pump"), ("02", "Reactor"), ("03", "Compressor")):
            a = Asset(id=f"{line[-1]}-{suffix}", line=line, name=f"{line} {kind} {suffix}", asset_type=kind,
                      criticality="high" if suffix in ("02", "03") else "medium", commissioned_at=start-timedelta(days=500))
            db.session.add(a); assets.append(a)
    db.session.flush()
    counts = {"production_records":0,"production_targets":0,"downtime_events":0,"energy_readings":0,"quality_inspections":0,"maintenance_work_orders":0}
    day_count = (end-start).days+1
    for day_i in range(day_count):
        day = start + timedelta(days=day_i)
        for line_i, line in enumerate(LINES):
            for shift_i, shift in enumerate(SHIFTS):
                product = products[(day_i + line_i + shift_i) % len(products)]
                target = product.target_units_per_shift
                # Seeded shortfall: Line B is materially below target for the final 18 days.
                shortfall = 0.20 if line == "Line B" and day_i >= day_count-18 else 0.0
                produced = max(0, float(rng.normal(target*(0.96-shortfall), target*0.055)))
                if day.weekday() == 6: produced *= 0.90
                stamp = datetime.combine(day, time(6 + shift_i*8, 0))
                db.session.add(ProductionTarget(date=day,line=line,shift=shift,product_id=product.id,target_units=target))
                db.session.add(ProductionRecord(timestamp=stamp,line=line,shift=shift,product_id=product.id,
                    units_produced=round(produced,2),units_scrapped=round(max(0,rng.normal(8,4)),2),scheduled_minutes=480))
                counts["production_records"] += 1; counts["production_targets"] += 1
                # 2 readings per line-shift, mapped to equipment.
                line_assets = [a for a in assets if a.line == line]
                for ai, asset in enumerate(line_assets):
                    baseline = {"Pump": 48, "Reactor": 120, "Compressor": 86}[asset.asset_type]
                    anomaly = 1.65 if line == "Line C" and day_i >= day_count-12 else 1.0
                    kwh = max(1, float(rng.normal(baseline*anomaly, baseline*0.08)))
                    db.session.add(EnergyReading(timestamp=stamp+timedelta(hours=ai),line=line,asset_id=asset.id,energy_kwh=round(kwh,2)))
                    counts["energy_readings"] += 1
                # Four quality inspections per shift, with a seeded temporary deviation period.
                for qi in range(4):
                    outlier_rate = 0.28 if product.family == "Solvents" and day_i in range(day_count-22, day_count-14) else 0.055
                    measured = float(rng.normal(50, 1.0))
                    if rng.random() < outlier_rate: measured += float(rng.choice([-1,1]))*float(rng.uniform(3,6))
                    db.session.add(QualityInspection(timestamp=stamp+timedelta(minutes=qi*45),line=line,product_id=product.id,
                        measured_value=round(measured,3),lower_spec=46.5,upper_spec=53.5,valid=True))
                    counts["quality_inspections"] += 1
    # Repeated unplanned downtime for B-03 and a few other events; duration intervals do not overlap per asset by construction.
    b_asset = next(a for a in assets if a.id == "B-03")
    for offset in (day_count-45, day_count-35, day_count-25, day_count-15, day_count-5):
        if offset >= 0:
            start_dt = datetime.combine(start+timedelta(days=offset), time(10,0))
            db.session.add(DowntimeEvent(asset_id=b_asset.id,start_time=start_dt,end_time=start_dt+timedelta(minutes=75+offset%3*20),
                planned=False,reason="Repeated vibration alarm",severity="high"))
            counts["downtime_events"] += 1
    for i, asset in enumerate(assets):
        # Regular short planned events.
        for offset in (day_count//3, 2*day_count//3):
            dt = datetime.combine(start+timedelta(days=offset),time(2,0))
            db.session.add(DowntimeEvent(asset_id=asset.id,start_time=dt,end_time=dt+timedelta(minutes=30),
                planned=True,reason="Scheduled inspection",severity="low"))
            counts["downtime_events"] += 1
        db.session.add(EquipmentStatusEvent(asset_id=asset.id,timestamp=datetime.combine(end,time(23,0)),
            status="operational",note="Synthetic latest status"))
    # Backlog gradually grows; some orders intentionally overdue.
    for i, asset in enumerate(assets):
        for j in range(2 + (1 if i % 2 == 0 else 0)):
            created = datetime.combine(start+timedelta(days=min(day_count-1, max(0, day_count-35+j*7))),time(9,0))
            due = created + timedelta(days=7+j*3)
            status = "open" if j == 0 or (i+j) % 3 else "completed"
            completed = due+timedelta(days=1) if status == "completed" else None
            db.session.add(MaintenanceWorkOrder(asset_id=asset.id,title=("Investigate vibration" if asset.id=="B-03" else f"Preventive service {j+1}"),
                priority="high" if asset.id=="B-03" else ("medium" if j else "low"),status=status,created_at=created,due_at=due,
                completed_at=completed,description="Synthetic work order for demonstration"))
            counts["maintenance_work_orders"] += 1
    db.session.commit()
    return {"start_date":start.isoformat(),"end_date":end.isoformat(),"days":day_count,"counts":counts,"seed":seed}

def seed_if_empty(config):
    if db.session.scalar(select(Product.id).limit(1)) is None:
        generate_data(config.get("SYNTHETIC_DAYS",120),config.get("SYNTHETIC_SEED",42))
