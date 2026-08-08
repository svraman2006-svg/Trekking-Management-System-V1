from flask import redirect, render_template, request, Blueprint, session
from models import db, User, Trek, Booking

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/staff/dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'staff':
        return render_template("error.html"), 403
    
    staff = User.query.get_or_404(session['user_id'])

    if staff.approval_status != "Approved":
        return render_template('login.html',role=session['role'],error="Your account is not approved yet"),403

    if staff.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    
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
        return render_template("error.html"), 403
    staff=User.query.get_or_404(session['user_id'])
    if staff.approval_status != "Approved":
        return render_template('login.html',role=session['role'],error="Your account is not approved yet"),403
    if staff.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    treks=Trek.query.filter_by(staff_id=session['user_id']).all()
    total_participants=sum(
        booking.number_of_people
        for trek in treks
        for booking in trek.bookings
        if booking.status != "Cancelled"
    )
    trek=Trek.query.get_or_404(trek_id)

    if not trek:
        return render_template('staff/dashboard.html',session=session, treks=treks, total_participants=total_participants,error="Trek Not Found"),404
    if trek.staff_id !=session['user_id']:
        return render_template("error.html"), 403

    if trek.status in ["Cancelled","Completed"]:
        return render_template("staff/manage_trek.html", trek=trek, error=f"{trek.status} trek cannot be edited."), 403

    if request.method=='POST':
        try:
            available_slots=int(request.form['available_slots'])
        except ValueError:
            return render_template("staff/manage_trek.html", trek=trek, error="Invalid Value for slots"),400
        status=request.form['status']
        if available_slots<0:
            return render_template("staff/manage_trek.html", trek=trek, error="Available slots cannot be negative."),400
        if status == "Open" and available_slots == 0:
            return render_template("staff/manage_trek.html", trek=trek, error="Open treks cannot have zero slots."),400
        trek.available_slots=available_slots
        trek.status=status
        if trek.status == "Completed":
            Booking.query.filter_by(trek_id=trek.trek_id,status="Booked").update({"status": "Completed"})
        db.session.commit()
        return redirect("/staff/dashboard")
    return render_template("staff/manage_trek.html", trek=trek)

@staff_bp.route("/staff/users",methods=['GET'])
def view_users():
    if 'user_id' not in session:
            return redirect('/')
    if session.get('role') != 'staff':
        return render_template("error.html"), 403
    staff=User.query.get_or_404(session['user_id'])
    if staff.approval_status != "Approved":
        return render_template('login.html',role=session['role'],error="Your account is not approved yet"),403
    if staff.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403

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
        return render_template("error.html"), 403
    staff=User.query.get_or_404(session['user_id'])
    if staff.approval_status != "Approved":
        return render_template('login.html',role=session['role'],error="Your account is not approved yet"),403
    if staff.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403

    trek = Trek.query.get_or_404(trek_id)

    if trek.staff_id != session['user_id']:
        return render_template("error.html"), 403 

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

@staff_bp.route("/staff/profile",methods=['GET','POST'])
def profile():
    if 'user_id' not in session:
            return redirect('/')
    
    if session.get('role') != 'staff':
        return render_template("error.html"), 403

    staff=User.query.get_or_404(session['user_id'])
    if staff.approval_status != "Approved":
        return render_template('login.html',role=session['role'],error="Your account is not approved yet"),403
    if staff.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403

    if request.method=='POST':
        name=request.form['name'].strip()
        email=request.form['email'].strip()
        phone=request.form['phone'].strip()
        try:
            experience=int(request.form['experience'])
        except ValueError:
            return render_template("staff/profile.html",staff=staff,error="Invalid Value for experience"), 400
        education=request.form['education'].strip()
        company_last_worked=request.form['company_last_worked'].strip()

        if len(name)<3:
            return render_template("staff/profile.html",staff=staff,error="Name must contain atleast 3 characters"), 400

        if not email:
            return render_template("staff/profile.html",staff=staff,error="Email is required"), 400
        existing = User.query.filter(User.email == email,User.user_id != session["user_id"]).first()

        if existing:
            return render_template("staff/profile.html",staff=staff,error="Email already exists."), 400

        if not phone.isdigit() or len(phone) != 10:
            return render_template("staff/profile.html",staff=staff,error="Invalid phone number."), 400
        
        if experience < 0:
            return render_template("staff/profile.html",staff=staff,error="Experience cannot be negative."), 400
        if not education:
            return render_template("staff/profile.html",staff=staff,error="Education is required."), 400
        if not company_last_worked:
            return render_template("staff/profile.html",staff=staff,error="Previous company is required."), 400

        staff.name=name
        session["name"] = name
        staff.phone=phone
        staff.email=email
        staff.staff_profile.experience=experience
        staff.staff_profile.education=education
        staff.staff_profile.company_last_worked=company_last_worked

        db.session.commit()
        return redirect("/staff/dashboard")

    return render_template("staff/profile.html",staff=staff)


