# app/models.py
from datetime import datetime
from flask_login import UserMixin
from . import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # Stored as a secure hash
    
    # Relationships to clean up child data if a user deletes their account
    investments = db.relationship('Investment', backref='owner', lazy=True, cascade="all, delete-orphan")
    transactions = db.relationship('Transaction', backref='owner', lazy=True, cascade="all, delete-orphan")
    goals = db.relationship('Goal', backref='owner', lazy=True, cascade="all, delete-orphan")
    savings_pots = db.relationship('SavingsPot', backref='owner', lazy=True, cascade="all, delete-orphan")

class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False)  # stock / MF / FD / gold
    name = db.Column(db.String(100), nullable=False)       # e.g., "TATASTEEL" or "HDFC Nifty 50 ETF"
    amount = db.Column(db.Float, nullable=False)
    buy_price = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False)   # Food, Rent, Salary, Stock Dividend
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(10), nullable=False)       # income / expense
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Goal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)       # e.g., "Emergency Fund Portfolio"
    target = db.Column(db.Float, nullable=False)
    saved = db.Column(db.Float, default=0.0)
    deadline = db.Column(db.DateTime, nullable=True)

class SavingsPot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)       # e.g., "Crypto Allocation"
    balance = db.Column(db.Float, default=0.0)
    deposit_type = db.Column(db.String(20))                # monthly / one-time