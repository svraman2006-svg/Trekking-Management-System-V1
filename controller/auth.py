from flask import redirect, render_template, Blueprint, session, request
from models import db, User, StaffProfile
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login_redirect():
    role = request.form['role']
    return redirect(f'/login/{role}')

@auth_bp.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if request.method == 'POST':
        email = request.form['email'].strip()
        passwd = request.form['passwd'].strip()
        user = User.query.filter_by(email=email).first()
        if not user:
            return render_template('login.html',role=role,error="Invalid email.Please try again.")
        if not check_password_hash(user.passwd, passwd):
            return render_template('login.html',role=role,error="Incorrect password. Please try again.")
        if user.role != role:
            return render_template('login.html',role=role,error="Invalid role for this user.")
        if user.account_status == 'Blacklisted':
            return render_template('login.html',role=role,error="Your account has been blacklisted. Please contact support."),403
        if user.role == 'staff' and user.approval_status != 'Approved':
            return render_template('login.html',role=role,error="Your staff account is not approved yet. Please wait for approval."),403
        session['user_id'] = user.user_id
        session['role'] = user.role
        session['name'] = user.name
        return redirect(f'/{role}/dashboard')
        
    return render_template('login.html',role=role)

@auth_bp.route('/register/<role>', methods=['GET', 'POST'])
def register(role):
    if role not in ['staff', 'user']:
        return redirect('/')
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        passwd = request.form['passwd'].strip()
        repasswd = request.form['repasswd'].strip()

        if passwd != repasswd:
            return render_template('register.html', role=role,error="Passwords do not match. Please try again.")
        if len(phone) != 10 or not phone.isdigit():
            return render_template('register.html', role=role,error="Invalid phone number."), 400
        if not name:
            return render_template("register.html",role=role,error="Name cannot be empty."), 400
        if len(name)<3:
            return render_template('register.html', role=role,error="Name must contain atleast 3 characters"),400
        if not email:
            return render_template("register.html",role=role,error="Email is required."), 400

        user = User.query.filter_by(email=email).first()
        if user:
            return render_template('register.html', role=role,error="User with this email already exists. Please use a different email.")
        elif role == 'staff':
            education = request.form['education'].strip()
            try:
                experience = int(request.form['experience'])
            except ValueError:
                return render_template('register.html', role=role,error="Invalid Value for experience"), 400
            company_last_worked = request.form['company_last_worked'].strip()
            if experience < 0:
                return render_template('register.html', role=role,error="Experience cannot be negative."), 400
            if not education:
                return render_template('register.html', role=role,error="Education is required."), 400
            if not company_last_worked:
                return render_template('register.html', role=role,error="Previous company is required."), 400
            hashed_passwd = generate_password_hash(passwd)
            new_staff = User(name=name, 
                             email=email, 
                             phone=phone, 
                             passwd=hashed_passwd, 
                             role=role, 
                             approval_status='Pending')
            db.session.add(new_staff)
            db.session.flush()

            new_staff_profile = StaffProfile(staff_id=new_staff.user_id, 
                                             experience=experience, 
                                             education=education, 
                                             company_last_worked=company_last_worked)
            
            db.session.add(new_staff_profile)
            db.session.commit() 
        else:
            hashed_passwd = generate_password_hash(passwd)
            new_user = User(name=name, email=email, phone=phone, passwd=hashed_passwd, role=role, approval_status='Approved')
            db.session.add(new_user)
            db.session.commit()

        return redirect(f'/login/{role}')
    return render_template('register.html', role=role)

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')
