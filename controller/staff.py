from flask import Flask, redirect, render_template, request, Blueprint, session
from models import db, User, StaffProfile,  Trek

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/staff/dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'staff':
        return "Unauthorized access", 403
    return render_template('staff/dashboard.html',session=session)
