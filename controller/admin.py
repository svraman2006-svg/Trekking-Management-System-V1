from flask import Blueprint, redirect, render_template, request, session
from datetime import datetime,date
from models import db, User, StaffProfile,  Trek, Booking

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    total_users = User.query.filter_by(role='user').count()
    total_staff = StaffProfile.query.count()
    total_bookings = Booking.query.count()
    total_treks = Trek.query.count()
    recent_treks = Trek.query.order_by(Trek.trek_id.desc()).limit(5).all()
    return render_template('admin/dashboard.html', 
                           session=session, 
                           total_users=total_users, 
                           total_staff=total_staff, 
                           total_bookings=total_bookings, 
                           total_treks=total_treks,
                           recent_treks=recent_treks
                    )

@admin_bp.route('/admin/treks')
def manage_treks():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    search = request.args.get('search','').strip()
    if search:
        if search.isdigit():
            treks = Trek.query.filter(Trek.trek_id == int(search)).all()
        else:
            treks = Trek.query.filter(Trek.name.ilike(f"%{search}%")).all()
    else:
        treks = Trek.query.all()
    return render_template('admin/manage_trek.html', treks=treks)

@admin_bp.route('/admin/treks/add', methods=['GET', 'POST'])
def add_trek():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    staff_profiles = User.query.filter_by(role='staff', approval_status='Approved',account_status='Active').all()
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        difficulty = request.form['difficulty']
        try:
            price = float(request.form['price'])
        except ValueError:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add', error="Invalid Value for price"),400
        status = request.form['status']
        start_date = datetime.strptime(request.form['start_date'], "%Y-%m-%d").date()
        end_date = datetime.strptime(request.form['end_date'], "%Y-%m-%d").date()
        staff_id = request.form['staff_id']
        try:
            available_slots = int(request.form['available_slots'])
        except ValueError:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add', error="Invalid Value for slots"),400
        if start_date > end_date:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add', error="Start date cannot be after end date. Please try again."),400
        if start_date<=date.today():
            return render_template('admin/trek_form.html',staffs=staff_profiles, form_action='/admin/treks/add', error="The selected start date must be later than today"),400
        if available_slots< 0:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add', error="Available slots cannot be negative. Please try again."),400
        if price < 0:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add', error="Price cannot be negative."),400
        valid_statuses = ["Pending", "Open", "Closed", "Started", "Completed", "Cancelled"]

        if status not in valid_statuses:
            return render_template("admin/trek_form.html",staffs=staff_profiles,form_action="/admin/treks/add",error="Invalid trek status."), 400
        
        duration = (end_date - start_date).days + 1
        staff_id = int(staff_id) if staff_id else None
        if staff_id:
            staff = db.session.get(User, staff_id)

            if not staff or staff.role != 'staff' or staff.approval_status != 'Approved' or staff.account_status != "Active":
                return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add',error="Invalid staff selected."),400
            staff_id = staff.user_id
        else:
            staff_id = None
        if status != "Pending" and staff_id is None:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add',error="A staff member must be assigned before changing the trek status."),400
        if status == "Open" and available_slots == 0:
                return render_template('admin/trek_form.html', form_action='/admin/treks/add', staffs=staff_profiles ,error="Open treks cannot have zero slots."),400

        existing_trek = Trek.query.filter(Trek.name==name,Trek.start_date==start_date,Trek.status != "Cancelled").first()
        if existing_trek:
            return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add',error="A trek with the same name and start date already exists."),400
        
        new_trek = Trek(name=name, 
                        location=location, 
                        duration=duration, 
                        difficulty=difficulty, 
                        price=price, 
                        status=status, 
                        start_date=start_date, 
                        end_date=end_date, 
                        staff_id=staff_id, 
                        available_slots=available_slots
                    )
        db.session.add(new_trek)
        db.session.commit()
        return redirect('/admin/treks')
    
    return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add')

@admin_bp.route('/admin/treks/edit/<int:trek_id>', methods=['GET', 'POST'])
def edit_trek(trek_id):
    if 'user_id' not in session:
        return redirect('/')

    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    treks = Trek.query.all()
    trek = db.session.get(Trek, trek_id)

    if not trek:
        return render_template('admin/manage_trek.html', treks=treks,error="Trek not found."),404

    if trek.status == "Cancelled":
        return render_template('admin/manage_trek.html', treks=treks,error="Cancelled treks cannot be edited."),400
    staff_profiles = User.query.filter_by(role='staff', approval_status='Approved', account_status='Active').all()
    if request.method == 'POST':
        trek.name = request.form['name']
        trek.location = request.form['location']
        trek.difficulty = request.form['difficulty']
        try:
            trek.price = float(request.form['price'])
        except ValueError:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Invalid Value for price"),400
        status = request.form['status']
        trek.start_date = datetime.strptime(request.form['start_date'], "%Y-%m-%d").date()
        trek.end_date = datetime.strptime(request.form['end_date'], "%Y-%m-%d").date()
        try:
            trek.available_slots = int(request.form['available_slots'])
        except ValueError:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Invalid Value for slots"),400
        if trek.start_date > trek.end_date:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Start date cannot be after end date. Please try again."),400
        if trek.start_date<=date.today():
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="The selected start date must be later than today"),400
        if trek.available_slots < 0:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Available slots cannot be negative. Please try again."),400
        if trek.price < 0:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Price cannot be negative." ),400
        valid_statuses = ["Pending", "Open", "Closed", "Started", "Completed", "Cancelled"]

        if status not in valid_statuses:
            return render_template("admin/trek_form.html",staffs=staff_profiles,trek=trek, form_action=f'/admin/treks/edit/{trek_id}',error="Invalid trek status."), 400
        trek.duration = (trek.end_date - trek.start_date).days + 1
        staff_id = request.form['staff_id']
        if staff_id:
            staff_id = int(staff_id)
            staff = db.session.get(User, staff_id)
            if not staff or staff.role != 'staff' or staff.approval_status != 'Approved' or staff.account_status != "Active":
                return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Invalid staff selected."),400
            trek.staff_id = staff.user_id
        else:
            trek.staff_id = None
        if status != "Pending" and trek.staff_id is None:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="A staff member must be assigned before changing the trek status."),400

        trek.status = status
        if trek.status == "Completed":
            Booking.query.filter_by(
                trek_id=trek.trek_id,
                status="Booked"
            ).update({"status": "Completed"})
        if trek.status == "Open" and trek.available_slots == 0:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="Open treks cannot have zero slots."),400

        existing_trek = Trek.query.filter(Trek.name == trek.name,
                                          Trek.start_date == trek.start_date,
                                          Trek.trek_id != trek.trek_id,
                                          Trek.status != "Cancelled").first()
        if existing_trek:
            return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles ,error="A trek with the same name and start date already exists."),400
        db.session.commit()
        return redirect('/admin/treks')
    
    return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles)


@admin_bp.route('/admin/treks/remove/<int:trek_id>', methods=['POST'])
def remove_trek(trek_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    treks = Trek.query.all()
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return render_template('admin/manage_trek.html', treks=treks,error="Trek not found."),404
    if trek.status == 'Cancelled':
        return render_template('admin/manage_trek.html', treks=treks,error="Trek is already cancelled."),400
    if trek.status=="Completed":
        return render_template('admin/manage_trek.html', treks=treks,error="Completed Trek cannot be cancelled."),400
    for booking in trek.bookings:
        booking.status = "Cancelled"
    trek.status = 'Cancelled'
    db.session.commit()
    return redirect('/admin/treks')

@admin_bp.route('/admin/users')
def manage_users():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    search = request.args.get('search')

    if search:
        users = User.query.filter(
            (User.name.ilike(f"%{search}%")) |
            (User.user_id == search),
            User.role == 'user'
        ).all()
    else:
        users = User.query.filter_by(role='user').all()
    return render_template('admin/manage_user.html', users=users)

@admin_bp.route('/admin/users/activate/<int:user_id>', methods=['POST'])
def activate_user(user_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    users = User.query.filter_by(role='user').all()
    user = db.session.get(User, user_id)
    if not user or user.role != 'user':
        return render_template('admin/manage_user.html', users=users, error="User not found."),404
    user.account_status = 'Active'
    db.session.commit()
    return redirect('/admin/users')

@admin_bp.route('/admin/users/blacklist/<int:user_id>', methods=['POST'])
def blacklist_user(user_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    users = User.query.filter_by(role='user').all()
    user = db.session.get(User, user_id)
    if not user or user.role != 'user':
        return render_template('admin/manage_user.html', users=users, error="User not found."),404
    user.account_status = 'Blacklisted'
    db.session.commit()
    return redirect('/admin/users')

@admin_bp.route('/admin/users/history/<int:user_id>')
def user_history(user_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    users = User.query.filter_by(role='user').all()
    user = db.session.get(User, user_id)
    if not user:
        return render_template('admin/manage_user.html', users=users, error="User not found."),404
    if user.role!="user":
        return render_template('admin/manage_user.html', users=users, error="Invalid Access"),403

    return render_template('admin/user_history.html',user=user)

@admin_bp.route('/admin/staffs')
def manage_staffs():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    search = request.args.get('search','').strip()

    if search :
        if search.isdigit():
            staffs = User.query.filter(User.user_id == int(search),User.role == 'staff').all()
        else:
            staffs = User.query.filter(User.name.ilike(f"%{search}%"),User.role == 'staff').all()
    else:
        staffs = User.query.filter_by(role='staff').all()
    return render_template('admin/manage_staff.html', staff_profiles=staffs)

@admin_bp.route('/admin/staff/approve/<int:staff_id>', methods=['POST'])
def approve_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    staffs = User.query.filter_by(role='staff').all()
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return render_template('admin/manage_staff.html', staff_profiles=staffs,error="Staff not found."),404
    if staff.approval_status == "Approved":
        return render_template('admin/manage_staff.html', staff_profiles=staffs, error="Staff is already approved.")
    staff.approval_status = 'Approved'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/reject/<int:staff_id>', methods=['POST'])
def reject_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    staffs = User.query.filter_by(role='staff').all()
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return render_template('admin/manage_staff.html', staff_profiles=staffs,error="Staff not found."),404
    staff.approval_status = 'Rejected'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/activate/<int:staff_id>', methods=['POST'])
def activate_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    staffs = User.query.filter_by(role='staff').all()
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return render_template('admin/manage_staff.html', staff_profiles=staffs,error="Staff not found."),404
    staff.account_status = 'Active'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/blacklist/<int:staff_id>', methods=['POST'])
def blacklist_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    
    staffs = User.query.filter_by(role='staff').all()
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return render_template('admin/manage_staff.html', staff_profiles=staffs,error="Staff not found."),404
    active_treks = [t for t in staff.staff_profile.treks if t.status not in ("Completed", "Cancelled")]
    if active_treks:
        return render_template('admin/manage_staff.html', staff_profiles=staffs,error="Cannot blacklist staff with active trek assignments. Reassign or complete their treks first."), 400
    staff.account_status = 'Blacklisted'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/profile/<int:staff_id>')
def staff_profile(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403

    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return render_template('admin/staff_profile.html', staff=staff,error="Staff not found."),404

    return render_template('admin/staff_profile.html', staff=staff)

@admin_bp.route("/admin/bookings", methods=["GET"])
def view_bookings():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return render_template("error.html"), 403
    search = request.args.get('search', '').strip()
    if search:
        if search.isdigit():
            bookings = Booking.query.filter(Booking.booking_id == int(search)).all()
        else:
            bookings = Booking.query.join(User).filter(User.name.ilike(f"%{search}%")).all()
    else:
        bookings = Booking.query.all()
    return render_template('admin/view_booking.html', bookings=bookings)