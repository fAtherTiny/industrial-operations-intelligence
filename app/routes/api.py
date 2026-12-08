from flask import Blueprint, current_app, jsonify, request

from ..models import Asset, Product
from ..services.analytics import downtime, energy, equipment, maintenance, overview, parse_filters, production, quality
from ..services.anomaly_detection import detect_anomalies
from ..services.data_validation import quality_report
from ..services.insights import build_insights

bp=Blueprint("api",__name__,url_prefix="/api")

def get_filters():
    try:return parse_filters(request.args),None
    except ValueError as e:return None,(jsonify({"error":{"code":"invalid_parameter","message":str(e)}}),400)

@bp.get("/health")
def health():
    from sqlalchemy import text

    from ..extensions import db
    db.session.execute(text("SELECT 1"))
    return jsonify({"status":"ok","service":"ioip","mode":"synthetic-demonstration"})
@bp.get("/overview")
def api_overview():
    f,err=get_filters()
    if err:return err
    return jsonify(overview(f,current_app.config["ENERGY_TARIFF_PER_KWH"]))
@bp.get("/production")
def api_production():
    f,err=get_filters()
    if err:return err
    return jsonify(production(f))
@bp.get("/equipment")
def api_equipment():
    f,err=get_filters()
    if err:return err
    return jsonify({"assets":equipment(f)})
@bp.get("/downtime")
def api_downtime():
    f,err=get_filters()
    if err:return err
    return jsonify(downtime(f))
@bp.get("/energy")
def api_energy():
    f,err=get_filters()
    if err:return err
    return jsonify(energy(f,current_app.config["ENERGY_TARIFF_PER_KWH"]))
@bp.get("/quality")
def api_quality():
    f,err=get_filters()
    if err:return err
    return jsonify(quality(f))
@bp.get("/maintenance")
def api_maintenance():
    f,err=get_filters()
    if err:return err
    return jsonify(maintenance(f))
@bp.get("/insights")
def api_insights():
    f,err=get_filters()
    if err:return err
    return jsonify({"insights":build_insights(f,current_app.config["ENERGY_TARIFF_PER_KWH"])})
@bp.get("/recommendations")
def api_recommendations():
    f,err=get_filters()
    if err:return err
    return jsonify({"recommendations":[{"priority":i+1,**x} for i,x in enumerate(build_insights(f,current_app.config["ENERGY_TARIFF_PER_KWH"]))]})
@bp.get("/data-quality")
def api_quality_report():
    return jsonify(quality_report())
