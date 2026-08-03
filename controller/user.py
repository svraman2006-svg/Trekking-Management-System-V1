from flask import Flask, redirect, render_template, request,Blueprint,session
from models import db, User, StaffProfile,  Trek, Booking

user_bp = Blueprint('user', __name__)

@user_bp.route('/user/dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return "Unauthorized access", 403
    return render_template('user/dashboard.html',session=session)