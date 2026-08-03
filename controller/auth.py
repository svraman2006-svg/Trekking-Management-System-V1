from flask import Flask, redirect, render_template,Blueprint,session,request
from models import db, User, StaffProfile

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login_redirect():
    role = request.form['role']
    return redirect(f'/login/{role}')

@auth_bp.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if request.method == 'POST':
        email = request.form['email']
        passwd = request.form['passwd']
        user = User.query.filter_by(email=email).first()
        if not user:
            return "Invalid email.Please try again."
        if user.passwd != passwd:
            return "Incorrect password. Please try again."
        if user.role != role:
            return f"Invalid role for this user."
        if user.account_status == 'Blacklisted':
            return "Your account has been blacklisted. Please contact support."
        if user.role == 'staff' and user.approval_status != 'Approved':
            return "Your staff account is not approved yet. Please wait for approval."
        session['user_id'] = user.user_id
        session['role'] = user.role
        session['name'] = user.name
        return redirect(f'/{role}/dashboard')
        
    return render_template('login.html',role=role)

@auth_bp.route('/register/<role>', methods=['GET', 'POST'])
def register(role):
    if role not in ['staff', 'user']:
        return "Invalid role. Please choose either 'staff' or 'user'."
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        passwd = request.form['passwd']
        repasswd = request.form['repasswd']

        if passwd != repasswd:
            return "Passwords do not match. Please try again."

        user = User.query.filter_by(email=email).first()
        if user:
            return "User with this email already exists. Please use a different email."
        elif role == 'staff':
            education = request.form['education']
            experience = request.form['experience']
            company_last_worked = request.form['company_last_worked']
            new_staff = User(name=name, 
                             email=email, 
                             phone=phone, 
                             passwd=passwd, 
                             role=role, 
                             approval_status='Pending')
            db.session.add(new_staff)
            db.session.commit()

            new_staff_profile = StaffProfile(staff_id=new_staff.user_id, 
                                             experience=experience, 
                                             education=education, 
                                             company_last_worked=company_last_worked)
            
            db.session.add(new_staff_profile)
            db.session.commit() 
        else:
            new_user = User(name=name, email=email, phone=phone, passwd=passwd, role=role, approval_status='Approved')
            db.session.add(new_user)
            db.session.commit()

        return redirect(f'/login/{role}')
    return render_template('register.html', role=role)

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')
