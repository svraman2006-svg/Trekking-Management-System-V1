from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db=SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    passwd = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100), unique=True,nullable=False)
    phone = db.Column(db.String(20),nullable=False)
    role = db.Column(db.String(20), nullable=False)
    approval_status = db.Column(db.String(20)) # Pending, Approved, Rejected
    account_status = db.Column(db.String(20),default='Active')  # Active, Blacklisted
    registered_at = db.Column(db.DateTime, default=datetime.now)

    staff_profile = db.relationship('StaffProfile', back_populates='user', uselist=False,cascade="all, delete-orphan")
    bookings = db.relationship('Booking', back_populates='user',cascade="all, delete-orphan")

class StaffProfile(db.Model):
    __tablename__ = 'staff_profiles'
    staff_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), primary_key=True)
    experience = db.Column(db.Integer,nullable=False)
    education = db.Column(db.String(100))
    company_last_worked= db.Column(db.String(100))

    user = db.relationship('User', back_populates='staff_profile')
    treks = db.relationship('Trek', back_populates='staff_profile',cascade="all, delete-orphan")

class Trek(db.Model):
    __tablename__ = 'trek'
    trek_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='Pending')# Pending, Open, Closed, Started, Completed, Cancelled
    staff_id = db.Column(db.Integer, db.ForeignKey('staff_profiles.staff_id'),nullable=True)

    staff_profile = db.relationship('StaffProfile', back_populates='treks')
    bookings = db.relationship('Booking', back_populates='trek',cascade="all, delete-orphan")

class Booking(db.Model):
    __tablename__ = 'booking'
    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey('trek.trek_id'), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.now)
    number_of_people = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='Booked')  # Booked,Completed Cancelled

    user = db.relationship('User', back_populates='bookings')
    trek = db.relationship('Trek', back_populates='bookings')

