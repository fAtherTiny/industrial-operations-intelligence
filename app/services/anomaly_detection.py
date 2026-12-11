"""Reproducible Isolation Forest over daily line-level energy intensity and target attainment."""
from datetime import datetime, time, timedelta

import numpy as np
from sklearn.ensemble import IsolationForest

from ..models import EnergyReading, ProductionRecord
from .analytics import operating_day_and_shift


def detect_anomalies(start, end, contamination=0.08, seed=42):
    days=(end-start).days+1
    if days<10: return {"model":"IsolationForest","status":"insufficient_data","anomalies":[],"observations":0,"features":["energy_kwh_per_unit","units_per_day"]}
    records=ProductionRecord.query.filter(ProductionRecord.timestamp>=datetime.combine(start,time.min),ProductionRecord.timestamp<datetime.combine(end+timedelta(days=1),time.min)).all()
    energy_end=datetime.combine(end+timedelta(days=1),time.min)+timedelta(hours=6)
    energy=EnergyReading.query.filter(EnergyReading.timestamp>=datetime.combine(start,time.min),EnergyReading.timestamp<energy_end).all()
    agg={}
    for r in records:
        k=(r.timestamp.date(),r.line); x=agg.setdefault(k,{"units":0.0,"target":0.0}); x["units"]+=r.units_produced
    for r in energy:
        operating_day,_=operating_day_and_shift(r.timestamp)
        if start<=operating_day<=end:
            k=(operating_day,r.line); x=agg.setdefault(k,{"units":0.0,"target":0.0}); x["energy"]=x.get("energy",0)+r.energy_kwh
    rows=[]
    for (day,line),x in sorted(agg.items()):
        rows.append({"date":day.isoformat(),"line":line,"units":x["units"],"energy":x.get("energy",0),
                     "intensity":x.get("energy",0)/x["units"] if x["units"]>0 else None})
    usable=[r for r in rows if r["intensity"] is not None and np.isfinite(r["intensity"])]
    if len(usable)<20:return {"model":"IsolationForest","status":"insufficient_data","anomalies":[],"observations":len(usable),"features":["energy_kwh_per_unit","units_per_day"]}
    X=np.array([[r["intensity"],r["units"]] for r in usable],dtype=float)
    model=IsolationForest(n_estimators=150,contamination=min(max(contamination,0.01),0.2),random_state=seed)
    labels=model.fit_predict(X); scores=-model.score_samples(X)
    baseline=float(np.median(X[:,0]))
    out=[]
    for r,label,score in zip(usable,labels,scores):
        if label==-1:
            out.append({**r,"anomaly_score":round(float(score),4),"baseline_intensity":round(baseline,4),
                "explanation":f"Energy intensity {r['intensity']:.4f} kWh/unit compared with dataset median {baseline:.4f}; review operating context."})
    out.sort(key=lambda x:x["anomaly_score"],reverse=True)
    return {"model":"IsolationForest","status":"ok","observations":len(usable),"features":["energy_kwh_per_unit","units_per_day"],"anomalies":out}
