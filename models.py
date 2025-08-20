# models.py

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(64), unique=True, nullable=False)
    password_hash= db.Column(db.String(128), nullable=False)

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

class SKU(db.Model):
    __tablename__ = 'skus'
    id        = db.Column(db.Integer, primary_key=True)
    code      = db.Column(db.String(64), unique=True, nullable=False)
    quantity  = db.Column(db.Integer, nullable=False)
    threshold = db.Column(db.Integer, nullable=False)
    stockout_freq = db.Column(db.Float, nullable=False, default=10.0)

class Card(db.Model):
    __tablename__ = 'cards'
    id         = db.Column(db.Integer, primary_key=True)
    sku_code   = db.Column(db.String(64), db.ForeignKey('skus.code'), nullable=False)
    quantity   = db.Column(db.Integer, nullable=False)
    status     = db.Column(db.String(32), default='To Replenish', nullable=False)
    timestamp  = db.Column(db.DateTime, default=datetime.utcnow)
    notes      = db.Column(db.Text, default='')

class VSMStep(db.Model):
    __tablename__ = 'vsm_steps'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    pt   = db.Column(db.Float, nullable=False)
    wt   = db.Column(db.Float, nullable=False)


class Compliance(db.Model):
    __tablename__ = 'compliance'
    id            = db.Column(db.Integer, primary_key=True)
    avg_sort      = db.Column(db.Float, nullable=False, default=95.0)
    avg_setinorder= db.Column(db.Float, nullable=False, default=95.0)
    avg_shine     = db.Column(db.Float, nullable=False, default=95.0)


class KPIMetrics(db.Model):
    __tablename__ = 'kpi_metrics'
    id                        = db.Column(db.Integer, primary_key=True)
    inv_accuracy              = db.Column(db.Float, nullable=False, default=96.0)
    picking_error_rate        = db.Column(db.Float, nullable=False, default=9.0)
    pdca_impl_rate            = db.Column(db.Float, nullable=False, default=81.0)
    auto_repl_acceptance_rate = db.Column(db.Float, nullable=False, default=48.0)
