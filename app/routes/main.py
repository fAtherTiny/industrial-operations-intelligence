from flask import Blueprint, current_app, render_template, request

from ..models import Asset, Product
from ..services.analytics import (
    InvalidFilterError,
    downtime,
    energy,
    equipment,
    maintenance,
    overview,
    parse_filters,
    production,
    quality,
)
from ..services.data_validation import quality_report
from ..services.insights import build_insights

bp=Blueprint("main",__name__)


@bp.errorhandler(InvalidFilterError)
def invalid_filter(error):
    return render_template("400.html", error_message=str(error)),400


def context():
    f=parse_filters(request.args)
    return f,{"filters":f,"lines":["Line A","Line B","Line C"],"shifts":["Day","Evening","Night"],
              "products":Product.query.order_by(Product.name).all(),"assets":Asset.query.order_by(Asset.id).all(),
              "tariff":current_app.config["ENERGY_TARIFF_PER_KWH"]}

@bp.route("/")
@bp.route("/dashboard")
def dashboard():
    f,c=context(); data=overview(f,c["tariff"]); findings=build_insights(f,c["tariff"])
    return render_template("dashboard.html",**c,data=data,findings=findings[:5],page_title="Executive Dashboard")
@bp.route("/production")
def production_page():
    f,c=context();return render_template("production.html",**c,data=production(f),page_title="Production Analytics")
@bp.route("/equipment")
def equipment_page():
    f,c=context();return render_template("equipment.html",**c,assets_data=equipment(f),data=downtime(f),page_title="Equipment Reliability")
@bp.route("/energy")
def energy_page():
    f,c=context();return render_template("energy.html",**c,data=energy(f,c["tariff"]),page_title="Energy Intelligence")
@bp.route("/quality")
def quality_page():
    f,c=context();return render_template("quality.html",**c,data=quality(f),page_title="Quality Analytics")
@bp.route("/maintenance")
def maintenance_page():
    f,c=context();return render_template("maintenance.html",**c,data=maintenance(f),page_title="Maintenance Intelligence")
@bp.route("/insights")
def insights_page():
    f,c=context(); findings=build_insights(f,c["tariff"])
    sev=request.args.get("severity")
    if sev in ("high","medium","low"):findings=[x for x in findings if x["severity"]==sev]
    return render_template("insights.html",**c,findings=findings,page_title="AI-Assisted Insights",severity=sev or "")
@bp.route("/data-quality")
def data_quality_page():
    _,c=context();return render_template("data_quality.html",**c,report=quality_report(),page_title="Data Quality & Methodology")
@bp.route("/about")
def about_page():
    _,c=context();return render_template("about.html",**c,page_title="About IOIP")
