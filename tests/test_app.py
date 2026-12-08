from datetime import date, timedelta

from app.models import Asset, Product, ProductionRecord
from app.services.analytics import downtime, energy, maintenance, parse_filters, production, quality
from app.services.anomaly_detection import detect_anomalies
from app.services.data_validation import quality_report


def test_seeded_entities_and_coverage(app):
    with app.app_context():
        assert Product.query.count()==3
        assert Asset.query.count()==9
        assert ProductionRecord.query.count()>=90*3*3
        dates=[r.timestamp.date() for r in ProductionRecord.query.all()]
        assert (max(dates)-min(dates)).days>=89

def test_production_formula(app):
    with app.app_context():
        end=date.today(); f={"start":end-timedelta(days=2),"end":end,"line":None,"shift":None,"product":None,"asset":None}
        x=production(f)
        assert x["actual_units"]>0 and x["target_units"]>0
        assert round(x["actual_units"]-x["target_units"],2)==x["variance_units"]
        assert round(x["actual_units"]/x["target_units"]*100,2)==x["attainment_pct"]

def test_filters_reject_invalid_dates(app):
    with app.app_context():
        try:parse_filters({"start":"yesterday","end":"2026-01-01"})
        except ValueError:pass
        else:assert False

def test_downtime_nonnegative(app):
    with app.app_context():
        end=date.today();f={"start":end-timedelta(days=90),"end":end,"line":None,"shift":None,"product":None,"asset":None}
        d=downtime(f)
        assert d["planned_minutes"]>=0 and d["unplanned_minutes"]>0

def test_energy_and_quality_denominators(app):
    with app.app_context():
        end=date.today();f={"start":end-timedelta(days=10),"end":end,"line":None,"shift":None,"product":None,"asset":None}
        e=energy(f,.14);q=quality(f)
        assert e["total_kwh"]>0 and e["estimated_cost"]==round(e["total_kwh"]*.14,2)
        assert q["valid_inspections"]>0 and q["deviation_rate_pct"] is not None

def test_maintenance_and_quality_report(app):
    with app.app_context():
        end=date.today();f={"start":end-timedelta(days=10),"end":end,"line":None,"shift":None,"product":None,"asset":None}
        m=maintenance(f);report=quality_report()
        assert m["open_count"]>0 and m["overdue_count"]>=0
        assert report["records_examined"]>0

def test_ml_small_data_graceful(app):
    with app.app_context():
        d=date.today()
        assert detect_anomalies(d-timedelta(days=2),d)["status"]=="insufficient_data"

def test_routes_and_api(client):
    for path in ["/","/dashboard","/production","/equipment","/energy","/quality","/maintenance","/insights","/data-quality","/about"]:
        response=client.get(path);assert response.status_code==200,path
    for path in ["/api/health","/api/overview","/api/production","/api/equipment","/api/downtime","/api/energy","/api/quality","/api/maintenance","/api/insights","/api/recommendations","/api/data-quality"]:
        response=client.get(path);assert response.status_code==200,path
    assert client.get("/api/overview?start=nope").status_code==400
    assert client.get("/missing-page").status_code==404

def test_integration_filtered_api(client):
    response=client.get("/api/overview?start=2026-01-01&end=2026-01-10&line=Line%20B")
    assert response.status_code==200
    data=response.get_json()
    assert "kpis" in data and data["period"]["start"]=="2026-01-01"
