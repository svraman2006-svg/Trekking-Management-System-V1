from flask import redirect, render_template, request, Blueprint,session
from models import db, User, Trek, Booking
from datetime import date

user_bp = Blueprint('user', __name__)

@user_bp.route('/user/dashboard',methods=['GET'])
def user_dashboard():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user = User.query.get_or_404(session['user_id'])
    if user.account_status != "Active":
            return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    booking_ids = db.session.query(Booking.trek_id).filter(
    Booking.user_id == session['user_id'],
    Booking.status == "Booked"
    )
    bookings=Booking.query.filter_by(user_id=session['user_id']).order_by(Booking.booking_date.desc()).limit(5).all()
    treks=Trek.query.filter(Trek.status=='Open',Trek.available_slots>0,~Trek.trek_id.in_(booking_ids)).all()
    booked_treks=Booking.query.filter_by(user_id=session['user_id'],status='Booked').count()
    completed_treks=Booking.query.filter_by(user_id=session['user_id'],status='Completed').count()
    available_treks=Trek.query.filter(Trek.status=='Open',Trek.available_slots>0).count()
    available_treks=available_treks if available_treks else 0
    completed_treks=completed_treks if completed_treks else 0
    return render_template('user/dashboard.html',session=session, bookings=bookings,treks=treks,booked_treks=booked_treks,completed_treks=completed_treks,available_treks=available_treks)

@user_bp.route('/user/booking/trek/<int:trek_id>',methods=['GET',"POST"])
def booking(trek_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user = User.query.get_or_404(session['user_id'])
    if user.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    booking_ids=db.session.query(Booking.trek_id).filter(Booking.user_id==session['user_id'],Booking.status=='Booked')
    treks=Trek.query.filter(Trek.status=='Open',Trek.available_slots>0,~Trek.trek_id.in_(booking_ids)).all()

    trek=Trek.query.get_or_404(trek_id)
    if trek.status != "Open":
        return render_template("user/browse_trek.html",treks=treks,error="Trek is not available for booking"),400
    if trek.available_slots<=0:
        return render_template("user/browse_trek.html",treks=treks,error="Slots for the trek is over"),400
    if trek.start_date <= date.today():
        return render_template("user/browse_trek.html",treks=treks,error="This trek is no longer available for booking."), 400
    if request.method=="POST":
        action=request.form.get("action")
        try:
            nop=int(request.form.get("number_of_people"))
        except ValueError:
            return render_template("user/booking.html",trek=trek,error="Invalid Value for number of people"),400
        if action=="calculate":
            if nop<=0:
                return render_template("user/booking.html",trek=trek,error="Invalid Number of people"),400
            if nop > trek.available_slots:
                return render_template("user/booking.html",trek=trek,error="The number of people exceeds the number of slots available"),400
            total_amount=nop*trek.price
            return render_template("user/booking.html",trek=trek,total_amount=total_amount,number_of_people=nop)
        elif action=="confirm":
            if nop<=0:
                return render_template("user/booking.html",trek=trek,error="Invalid Number of people"),400
            if nop > trek.available_slots:
                return render_template("user/booking.html",trek=trek,error="The number of people exceeds the number of slots available"),400
            existing = Booking.query.filter_by(user_id=session['user_id'],trek_id=trek_id,status="Booked").first()
            if existing:
                return render_template("user/booking.html",trek=trek,error="You have already booked this trek."),400
            if nop > trek.available_slots:
                return render_template("user/booking.html",trek=trek,error="The number of people exceeds the number of slots available"),400
            total_amount=nop*trek.price
            new_booking=Booking(user_id=session['user_id'],trek_id=trek_id,number_of_people=nop,total_price=total_amount)
            trek.available_slots-=nop
            if trek.available_slots==0:
                trek.status='Closed'
            db.session.add(new_booking)
            db.session.commit()
            return redirect("/user/bookings")
    return render_template("user/booking.html",trek=trek)

@user_bp.route("/user/bookings",methods=['GET'])
def view_booking():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user = User.query.get_or_404(session['user_id'])
    if user.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    search=request.args.get('search','').strip()
    if search:
        if search.isdigit():
            bookings=Booking.query.filter(Booking.booking_id==int(search),Booking.user_id==session['user_id']).all()
        else:
            bookings=Booking.query.filter(Booking.user_id==session['user_id'],Booking.trek.has(Trek.name.ilike(f"%{search}%"))).all()

    else:
        bookings=Booking.query.filter_by(user_id=session['user_id']).order_by(Booking.booking_date.desc()).all()
    return render_template("user/view_bookings.html",bookings=bookings)

@user_bp.route("/user/booking/<int:booking_id>",methods=['GET'])
def booking_info(booking_id):
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user = User.query.get_or_404(session['user_id'])
    if user.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    
    booking=Booking.query.filter_by(booking_id=booking_id,user_id=session['user_id']).first()
    if booking is None:
        return render_template("user/booking_info.html",booking=booking,error="Booking Not found"),404
    
    return render_template("user/booking_info.html",booking=booking)
    
@user_bp.route("/user/treks",methods=['GET'])
def browse_trek():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user = User.query.get_or_404(session['user_id'])
    if user.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    
    search=request.args.get('search','').strip()

    booking_ids=db.session.query(Booking.trek_id).filter(Booking.user_id==session['user_id'],Booking.status=='Booked')
    query=Trek.query.filter(Trek.status=='Open',Trek.available_slots>0,~Trek.trek_id.in_(booking_ids))
    
    if search:
        query=query.filter((Trek.difficulty.ilike(f"%{search}%"))|(Trek.location.ilike(f"%{search}%")))
    treks=query.all()

    return render_template("user/browse_trek.html",treks=treks)
@user_bp.route("/user/profile",methods=['GET','POST'])
def profile():
    if 'user_id' not in session:
        return redirect('/')
    if session.get('role') != 'user':
        return render_template("error.html"), 403
    user=db.session.get(User,session['user_id'])

    if not user:
        return render_template('login.html',role=session['role'],error="User not found."),404
    if user.account_status != "Active":
        return render_template('login.html',role=session['role'],error="Account is Blacklisted"),403
    
    if request.method=="POST":
        name=request.form['name'].strip()
        email=request.form['email'].strip()
        phone=request.form['phone'].strip()
        if not name:
            return render_template("user/profile.html",user=user,error="Name cannot be empty."), 400
        if len(name) < 3:
            return render_template("user/profile.html",user=user,error="Name must contain atleast 3 characters."), 400
        if not email:
            return render_template("user/profile.html",user=user,error="Email is required."), 400
        if not phone.isdigit() or len(phone) != 10:
            return render_template("user/profile.html",user=user,error="Invalid phone number."), 400
        existing=User.query.filter(User.email==email,User.user_id!=session['user_id']).first()

        if existing:
            return render_template("user/profile.html",user=user,error="Email Already exists."), 400

        user.name=name
        session["name"] = name
        user.phone=phone
        user.email=email
        
        db.session.commit()
        return redirect("/user/dashboard")
    return render_template("user/profile.html",user=user)
        

    
        