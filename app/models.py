from datetime import datetime

from .extensions import db


class Product(db.Model):
    __tablename__ = "product_catalog"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    family = db.Column(db.String(80), nullable=False, index=True)
    target_units_per_shift = db.Column(db.Float, nullable=False, default=900)
    quality_tolerance = db.Column(db.Float, nullable=False, default=5.0)

class Asset(db.Model):
    __tablename__ = "equipment_assets"
    id = db.Column(db.String(20), primary_key=True)
    line = db.Column(db.String(20), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False)
    criticality = db.Column(db.String(20), nullable=False, default="medium")
    commissioned_at = db.Column(db.Date, nullable=False)

class ProductionTarget(db.Model):
    __tablename__ = "production_targets"
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)
    line = db.Column(db.String(20), nullable=False, index=True)
    shift = db.Column(db.String(20), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product_catalog.id"), nullable=False)
    target_units = db.Column(db.Float, nullable=False)
    __table_args__ = (db.UniqueConstraint("date", "line", "shift", "product_id"),)

class ProductionRecord(db.Model):
    __tablename__ = "production_records"
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    line = db.Column(db.String(20), nullable=False, index=True)
    shift = db.Column(db.String(20), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product_catalog.id"), nullable=False, index=True)
    units_produced = db.Column(db.Float, nullable=False)
    units_scrapped = db.Column(db.Float, nullable=False, default=0)
    scheduled_minutes = db.Column(db.Float, nullable=False, default=480)
    product = db.relationship(Product)

class DowntimeEvent(db.Model):
    __tablename__ = "downtime_events"
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("equipment_assets.id"), nullable=False, index=True)
    start_time = db.Column(db.DateTime, nullable=False, index=True)
    end_time = db.Column(db.DateTime, nullable=True)
    planned = db.Column(db.Boolean, nullable=False, default=False)
    reason = db.Column(db.String(160), nullable=False)
    severity = db.Column(db.String(20), nullable=False, default="medium")
    asset = db.relationship(Asset)

class EnergyReading(db.Model):
    __tablename__ = "energy_readings"
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    line = db.Column(db.String(20), nullable=False, index=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("equipment_assets.id"), nullable=False)
    energy_kwh = db.Column(db.Float, nullable=False)
    asset = db.relationship(Asset)

class QualityInspection(db.Model):
    __tablename__ = "quality_inspections"
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    line = db.Column(db.String(20), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product_catalog.id"), nullable=False)
    measured_value = db.Column(db.Float, nullable=True)
    lower_spec = db.Column(db.Float, nullable=False)
    upper_spec = db.Column(db.Float, nullable=False)
    valid = db.Column(db.Boolean, nullable=False, default=True)
    product = db.relationship(Product)

class MaintenanceWorkOrder(db.Model):
    __tablename__ = "maintenance_work_orders"
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("equipment_assets.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, index=True)
    due_at = db.Column(db.DateTime, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    description = db.Column(db.Text, nullable=False, default="")
    asset = db.relationship(Asset)

class EquipmentStatusEvent(db.Model):
    __tablename__ = "equipment_status_events"
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("equipment_assets.id"), nullable=False, index=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False)
    note = db.Column(db.String(160), nullable=False, default="")
    asset = db.relationship(Asset)
