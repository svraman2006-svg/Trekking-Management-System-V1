from flask import Flask, redirect, render_template, request, Blueprint, session
from models import db, User, StaffProfile,  Trek,Booking

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/staff/dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'staff':
        return "Unauthorized access", 403
    
    staff = User.query.get(session['user_id'])

    if staff.approval_status != "Approved":
        return "Your account is not approved yet",403

    if staff.account_status != "Active":
        return "Account is Blacklisted",403
    
    treks=Trek.query.filter_by(staff_id=session['user_id']).all()
    total_participants=sum(
        booking.number_of_people
        for trek in treks
        for booking in trek.bookings
        if booking.status != "Cancelled"
    )
    return render_template('staff/dashboard.html',session=session, treks=treks, total_participants=total_participants)

@staff_bp.route("/staff/trek/<int:trek_id>",methods= ['GET','POST'])
def manage_trek(trek_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'staff':
        return "Unauthorized access", 403
    staff=User.query.get(session['user_id'])
    if staff.approval_status != "Approved":
        return "your account is not approved",403
    if staff.account_status != "Active":
        return "Your account is not active ",403

    trek=Trek.query.get(trek_id)

    if not trek:
        return "trek Not Found",404
    if trek.staff_id !=session['user_id']:
        return "Unauthorized access",403

    if request.method=='POST':
        available_slots=int(request.form['available_slots'])
        if available_slots<0:
            return "Available cannot be negative."
        trek.available_slots=available_slots
        trek.status=request.form['status']

        db.session.commit()
        return redirect("/staff/dashboard")
    return render_template("staff/manage_trek.html", trek=trek)

@staff_bp.route("/staff/users",methods=['GET'])
def view_users():
    if 'user_id' not in session:
            return redirect('/')
    if session.get('role') != 'staff':
        return "Unauthorized access", 403

    query=(Booking.query.join(Trek).join(User).filter(Trek.staff_id==session['user_id']))
    search=request.args.get('search',"").strip()
    if search:
        if search.isdigit():
            participants=query.filter(User.user_id==int(search)).all()
        else:
            participants=query.filter(User.name.ilike(f'%{search}%')).all()
    else:
        participants=query.all()
    return render_template("/staff/view_user.html",participants=participants)

@staff_bp.route("/staff/trek/<int:trek_id>/participants")
def trek_participants(trek_id):
    if 'user_id' not in session:
        return redirect('/')

    if session.get('role') != 'staff':
        return "Unauthorized access", 403

    trek = Trek.query.get_or_404(trek_id)

    if trek.staff_id != session['user_id']:
        return "Unauthorized access", 403

    search = request.args.get('search', '').strip()

    query = Booking.query.filter_by(trek_id=trek_id).join(User)

    if search:
        if search.isdigit():
            participants = query.filter(User.user_id == int(search)).all()
        else:
            participants = query.filter(User.name.ilike(f"%{search}%")).all()
    else:
        participants = query.all()

    return render_template( "staff/trek_participants.html", trek=trek, participants=participants)

@staff_bp.route("/staff/profile",methods=['GET'])
def profile():
    if 'user_id' not in session:
            return redirect('/')
    
    if session.get('role') != 'staff':
        return "Unauthorized access", 403

    staff=User.query.get(session['user_id'])

    return render_template("staff/profile.html",staff=staff)


