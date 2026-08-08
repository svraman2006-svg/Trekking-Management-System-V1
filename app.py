from flask import Flask, render_template
from models import db, User
from controller.admin import admin_bp
from controller.auth import auth_bp
from controller.staff import staff_bp
from controller.user import user_bp
from werkzeug.security import generate_password_hash

app = Flask(__name__)

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(user_bp)

app.secret_key = 'TrekkingAppSecretKey'  
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def create_admin():
    admin=User.query.filter_by(role='admin').first()
    if not admin:
        admin = User(name='Admin', 
                     passwd=generate_password_hash('admin123'), 
                     phone='9087654321', 
                     email='admin@trekking.com', 
                     approval_status='Approved', 
                     account_status='Active', 
                     role='admin')
        db.session.add(admin)
        db.session.commit()

with app.app_context():
    db.create_all()
    create_admin()

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
