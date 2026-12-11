from datetime import date, timedelta

from app.models import Asset, Product, ProductionRecord
from app.services.analytics import (
    downtime,
    energy,
    maintenance,
    operating_day_and_shift,
    parse_filters,
    production,
    quality,
)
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
        import pytest

        with pytest.raises(ValueError):
            parse_filters({"start":"yesterday","end":"2026-01-01"})
        with pytest.raises(ValueError):
            parse_filters({"start":"20260101","end":"2026-01-01"})
        with pytest.raises(ValueError):
            parse_filters({"end":"9999-12-31"})
        with pytest.raises(ValueError):
            parse_filters({"product":"not-a-number"})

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

def test_energy_filters_align_readings_with_production_scope(app):
    with app.app_context():
        end=date.today()-timedelta(days=2)
        base={"start":end,"end":end,"line":"Line A","shift":None,"product":None,"asset":None}
        all_shifts=energy(base,.14)
        night=energy({**base,"shift":"Night"},.14)
        product=energy({**base,"product":"1"},.14)
        all_quality=quality(base)
        night_quality=quality({**base,"shift":"Night"})
        assert all_shifts["reading_count"]==9
        assert night["reading_count"]==3
        assert night["units_produced"]<all_shifts["units_produced"]
        assert night["total_kwh"]<all_shifts["total_kwh"]
        assert product["total_kwh"]!=all_shifts["total_kwh"]
        assert product["units_produced"]!=all_shifts["units_produced"]
        assert all_quality["inspection_count"]==12
        assert night_quality["inspection_count"]==4

def test_energy_includes_midnight_reading_for_final_night_shift(app):
    with app.app_context():
        day=date.today()-timedelta(days=2)
        filters={"start":day,"end":day,"line":"Line A","shift":"Night","product":None,"asset":None}
        assert energy(filters)["reading_count"]==3

def test_operating_day_assigns_after_midnight_to_night_shift():
    from datetime import datetime

    operating_day,shift=operating_day_and_shift(datetime(2026,1,2,2))
    assert operating_day==date(2026,1,1)
    assert shift=="Night"

def test_downtime_obeys_selected_shift(app):
    with app.app_context():
        from app.models import DowntimeEvent

        event=DowntimeEvent.query.filter_by(planned=False).first()
        operating_day,shift=operating_day_and_shift(event.start_time)
        base={"start":operating_day,"end":operating_day,"line":"Line B","shift":None,"product":None,"asset":"B-03"}
        selected=downtime({**base,"shift":shift})
        other_shift="Evening" if shift=="Day" else "Day"
        unselected=downtime({**base,"shift":other_shift})
        assert selected["unplanned_minutes"]>0
        assert unselected["unplanned_minutes"]==0

def test_downtime_full_day_matches_shifts_across_midnight(app):
    from datetime import datetime

    from app.extensions import db
    from app.models import DowntimeEvent

    with app.app_context():
        day=date(2001,1,1)
        db.session.add_all([
            DowntimeEvent(asset_id="B-03",start_time=datetime(2001,1,1,0,30),
                          end_time=datetime(2001,1,1,1,30),planned=False,reason="Previous night"),
            DowntimeEvent(asset_id="B-03",start_time=datetime(2001,1,2,0,30),
                          end_time=datetime(2001,1,2,1),planned=False,reason="Selected night"),
        ])
        db.session.commit()
        filters={"start":day,"end":day,"line":"Line B","shift":None,"product":None,"asset":"B-03"}
        whole_day=downtime(filters)
        shifts=[downtime({**filters,"shift":shift}) for shift in ("Day","Evening","Night")]
        assert whole_day["unplanned_minutes"]==30
        assert sum(item["unplanned_minutes"] for item in shifts)==whole_day["unplanned_minutes"]
        assert whole_day["events"][0]["reason"]=="Selected night"

def test_quality_report_shows_configured_generator_settings(app):
    from app.services.data_validation import quality_report

    with app.app_context():
        assert quality_report()["generation"]=={
            "synthetic":True,
            "configured_seed":42,
            "configured_days":90,
        }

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
    assert client.get("/api/energy?product=bad").status_code==400
    assert client.get("/production?start=nope").status_code==400
    assert b"Check your filters" in client.get("/production?start=nope").data
    assert client.get("/missing-page").status_code==404

def test_integration_filtered_api(client):
    response=client.get("/api/overview?start=2026-01-01&end=2026-01-10&line=Line%20B")
    assert response.status_code==200
    data=response.get_json()
    assert "kpis" in data and data["period"]["start"]=="2026-01-01"
