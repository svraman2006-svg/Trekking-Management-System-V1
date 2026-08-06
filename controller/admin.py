from flask import Blueprint, redirect, render_template, request, session
from datetime import datetime
from models import db, User, StaffProfile,  Trek, Booking

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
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
        return "Unauthorized access", 403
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
        return "Unauthorized access", 403
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        difficulty = request.form['difficulty']
        price = float(request.form['price'])
        status = request.form['status']
        start_date = datetime.strptime(request.form['start_date'], "%Y-%m-%d").date()
        end_date = datetime.strptime(request.form['end_date'], "%Y-%m-%d").date()
        staff_id = request.form['staff_id']
        available_slots = int(request.form['available_slots'])
        if start_date > end_date:
            return "Start date cannot be after end date. Please try again."
        if available_slots<= 0:
            return "Available slots must be a positive number. Please try again."
        if price < 0:
            return "Price cannot be negative."
        duration = (end_date - start_date).days + 1
        staff_id = int(staff_id) if staff_id else None
        if staff_id:
            staff = db.session.get(User, staff_id)

            if not staff or staff.role != 'staff' or staff.approval_status != 'Approved':
                return "Invalid staff selected."
            staff_id = staff.user_id

        existing_trek = Trek.query.filter(Trek.name==name,Trek.start_date==start_date,Trek.status != "Cancelled").first()
        if existing_trek:
            return "A trek with the same name and start date already exists."
        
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
    
    staff_profiles = User.query.filter_by(role='staff', approval_status='Approved').all()
    return render_template('admin/trek_form.html', staffs=staff_profiles,form_action='/admin/treks/add')

@admin_bp.route('/admin/treks/edit/<int:trek_id>', methods=['GET', 'POST'])
def edit_trek(trek_id):
    if 'user_id' not in session:
        return redirect('/')

    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    
    trek = db.session.get(Trek, trek_id)

    if not trek:
        return "Trek not found.",404

    if trek.status == "Cancelled":
        return "Cancelled treks cannot be edited."
    
    if request.method == 'POST':
        trek.name = request.form['name']
        trek.location = request.form['location']
        trek.difficulty = request.form['difficulty']
        trek.price = float(request.form['price'])
        status = request.form['status']
        trek.start_date = datetime.strptime(request.form['start_date'], "%Y-%m-%d").date()
        trek.end_date = datetime.strptime(request.form['end_date'], "%Y-%m-%d").date()
        trek.available_slots = int(request.form['available_slots'])
        if trek.start_date > trek.end_date:
            return "Start date cannot be after end date. Please try again."
        if trek.available_slots < 0:
            return "Available slots must be a positive number. Please try again."
        if trek.price < 0:
            return "Price cannot be negative."
        trek.duration = (trek.end_date - trek.start_date).days + 1
        staff_id = request.form['staff_id']
        if staff_id:
            staff_id = int(staff_id)
            staff = db.session.get(User, staff_id)
            if not staff or staff.role != 'staff' or staff.approval_status != 'Approved':
                return "Invalid staff selected."
            trek.staff_id = staff.user_id
        else:
            trek.staff_id = None
        if status != "Pending" and trek.staff_id is None:
            return "A trek cannot be marked Open unless a staff member is assigned."

        trek.status = status
        if trek.status == "Completed":
            Booking.query.filter_by(
                trek_id=trek.trek_id,
                status="Booked"
            ).update({"status": "Completed"})
        if trek.status == "Open" and trek.available_slots == 0:
            return "Open treks cannot have zero slots."

        existing_trek = Trek.query.filter(Trek.name == trek.name,
                                          Trek.start_date == trek.start_date,
                                          Trek.trek_id != trek.trek_id,
                                          Trek.status != "Cancelled").first()
        if existing_trek:
            return "A trek with the same name and start date already exists."
        db.session.commit()
        return redirect('/admin/treks')
    staff_profiles = User.query.filter_by(role='staff', approval_status='Approved').all()
    return render_template('admin/trek_form.html', trek=trek, form_action=f'/admin/treks/edit/{trek_id}', staffs=staff_profiles)


@admin_bp.route('/admin/treks/remove/<int:trek_id>', methods=['POST'])
def remove_trek(trek_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return "Trek not found.",404
    if trek.status == 'Cancelled':
        return "Trek is already cancelled."
    if trek.status=="Completed":
        return "Completed Trek cannot be cancelled."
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
        return "Unauthorized access", 403
    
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
        return "Unauthorized access", 403
    user = db.session.get(User, user_id)
    if not user or user.role != 'user':
        return "User not found.",404
    user.account_status = 'Active'
    db.session.commit()
    return redirect('/admin/users')

@admin_bp.route('/admin/users/blacklist/<int:user_id>', methods=['POST'])
def blacklist_user(user_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    user = db.session.get(User, user_id)
    if not user or user.role != 'user':
        return "User not found.",404
    user.account_status = 'Blacklisted'
    db.session.commit()
    return redirect('/admin/users')

@admin_bp.route('/admin/users/history/<int:user_id>')
def user_history(user_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    if user_id==session['user_id']:
        return "Invalid Access",403
    user = db.session.get(User, user_id)
    if not user:
        return "User not found.", 404
    if user.role!="user":
        return "Invalid Access",403

    return render_template('admin/user_history.html',user=user)

@admin_bp.route('/admin/staffs')
def manage_staffs():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    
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
        return "Unauthorized access", 403
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return "Staff not found.",404
    if staff.approval_status == "Approved":
        return "Staff is already approved."
    staff.approval_status = 'Approved'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/reject/<int:staff_id>', methods=['POST'])
def reject_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return "Staff not found.",404
    staff.approval_status = 'Rejected'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/activate/<int:staff_id>', methods=['POST'])
def activate_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return "Staff not found.",404
    staff.account_status = 'Active'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/blacklist/<int:staff_id>', methods=['POST'])
def blacklist_staff(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return "Staff not found.",404
    staff.account_status = 'Blacklisted'
    db.session.commit()
    return redirect('/admin/staffs')

@admin_bp.route('/admin/staff/profile/<int:staff_id>')
def staff_profile(staff_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403

    staff = db.session.get(User, staff_id)
    if not staff or staff.role != 'staff':
        return "Staff not found.", 404

    return render_template('admin/staff_profile.html', staff=staff)

@admin_bp.route("/admin/bookings", methods=["GET"])
def view_bookings():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'admin':
        return "Unauthorized access", 403
    search = request.args.get('search', '').strip()
    if search:
        if search.isdigit():
            bookings = Booking.query.filter(Booking.booking_id == int(search)).all()
        else:
            bookings = Booking.query.join(User).filter(User.name.ilike(f"%{search}%")).all()
    else:
        bookings = Booking.query.all()
    return render_template('admin/view_booking.html', bookings=bookings)