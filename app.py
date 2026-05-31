from flask import Flask, render_template, request, redirect, session, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)
app.secret_key = "secret"

# =========================
# DATABASE CONFIG
# =========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

os.makedirs('static/uploads', exist_ok=True)
os.makedirs('pdf', exist_ok=True)

# =========================
# MODELS
# =========================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    password = db.Column(db.String(100))
    photo = db.Column(db.String(100))


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    father_name = db.Column(db.String(100))
    mobile = db.Column(db.String(20))
    address = db.Column(db.String(200))
    email = db.Column(db.String(100))
    age = db.Column(db.String(10))
    gender = db.Column(db.String(20))
    date = db.Column(db.String(50))
    time = db.Column(db.String(50))
    hospital = db.Column(db.String(100))
    doctor = db.Column(db.String(100))
    payment_method = db.Column(db.String(50))
    amount = db.Column(db.String(20))


class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    password = db.Column(db.String(100))
    specialist = db.Column(db.String(100))
    hospital = db.Column(db.String(100))


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))


# =========================
# HOME
# =========================
@app.route('/')
def home():
    return render_template('index.html')


# =========================
# SIGNUP
# =========================
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        file = request.files['photo']
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        user = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            photo=filename
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('signup.html')


# =========================
# LOGIN
# =========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            email=request.form['email'],
            password=request.form['password']
        ).first()

        if user:
            session['user'] = user.name
            session['photo'] = user.photo
            return redirect('/dashboard')

    return render_template('login.html')


# =========================
# DASHBOARD
# =========================
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    doctors = Doctor.query.all()

    return render_template(
        'dashboard.html',
        user=session.get('user'),
        photo=session.get('photo'),
        doctors=doctors
    )


# =========================
# PROFILE (FIXED - SINGLE VERSION)
# =========================
@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect('/login')

    user = User.query.filter_by(name=session['user']).first()

    return render_template('profile.html', user=user)


# =========================
# BOOKING
# =========================
@app.route('/booking', methods=['GET', 'POST'])
def booking():
    if request.method == 'POST':

        data = Appointment(
            patient_name=request.form['patient_name'],
            father_name=request.form['father_name'],
            mobile=request.form['mobile'],
            address=request.form['address'],
            email=request.form['email'],
            age=request.form['age'],
            gender=request.form['gender'],
            date=request.form['date'],
            time=request.form['time'],
            hospital=request.form['hospital'],
            doctor=request.form['doctor'],
            payment_method="Pending",
            amount="500"
        )

        db.session.add(data)
        db.session.commit()

        session['appointment_id'] = data.id
        return redirect('/payment')

    return render_template('booking.html')


# =========================
# PAYMENT
# =========================
@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if 'appointment_id' not in session:
        return redirect('/booking')

    appointment = Appointment.query.get(session['appointment_id'])

    if request.method == 'POST':
        appointment.payment_method = request.form['method']
        db.session.commit()
        return redirect('/payment-success')

    return render_template('payment.html', appointment=appointment)


# =========================
# PAYMENT SUCCESS
# =========================
@app.route('/payment-success')
def payment_success():
    return render_template('payment_success.html')


# =========================
# RECEIPT
# =========================
@app.route('/receipt')
def receipt():
    if 'appointment_id' not in session:
        return redirect('/booking')

    appointment = Appointment.query.get(session['appointment_id'])
    return render_template('receipt.html', a=appointment)


# =========================
# DOWNLOAD PDF
# =========================
@app.route('/download')
def download():
    if 'appointment_id' not in session:
        return redirect('/booking')

    appointment = Appointment.query.get(session['appointment_id'])

    pdf_path = "pdf/receipt.pdf"
    c = canvas.Canvas(pdf_path)

    c.drawString(100, 800, "Doctor Appointment Receipt")
    c.drawString(100, 760, f"Patient Name: {appointment.patient_name}")
    c.drawString(100, 740, f"Father Name: {appointment.father_name}")
    c.drawString(100, 720, f"Doctor: {appointment.doctor}")
    c.drawString(100, 700, f"Hospital: {appointment.hospital}")
    c.drawString(100, 680, f"Date: {appointment.date}")
    c.drawString(100, 660, f"Time: {appointment.time}")
    c.drawString(100, 640, f"Payment: {appointment.payment_method}")
    c.drawString(100, 620, f"Amount: ₹{appointment.amount}")

    c.save()

    return send_file(pdf_path, as_attachment=True)


# =========================
# DOCTOR LOGIN
# =========================
@app.route('/doctor-login', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        doctor = Doctor.query.filter_by(
            doctor_id=request.form['doctor_id'],
            password=request.form['password']
        ).first()

        if doctor:
            session['doctor'] = doctor.doctor_name
            return redirect('/doctor-dashboard')

    return render_template('doctor_login.html')


# =========================
# DOCTOR DASHBOARD
# =========================
@app.route('/doctor-dashboard')
def doctor_dashboard():
    if 'doctor' not in session:
        return redirect('/doctor-login')

    appointments = Appointment.query.all()

    return render_template(
        'doctor_dashboard.html',
        appointments=appointments,
        doctor=session['doctor']
    )


# =========================
# COMPLETE APPOINTMENT
# =========================
@app.route('/complete-appointment/<int:id>')
def complete_appointment(id):
    appointment = Appointment.query.get(id)

    if appointment:
        appointment.payment_method = "Completed"
        db.session.commit()

    return redirect('/doctor-dashboard')


# =========================
# ADMIN LOGIN
# =========================
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin = Admin.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if admin:
            session['admin'] = admin.username
            return redirect('/admin-dashboard')

    return render_template('admin_login.html')


# =========================
# ADMIN DASHBOARD
# =========================
@app.route('/admin-dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect('/admin-login')

    return render_template(
        'admin_dashboard.html',
        users=User.query.all(),
        doctors=Doctor.query.all(),
        appointments=Appointment.query.all()
    )


# =========================
# ADD DOCTOR
# =========================
@app.route('/add-doctor', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        doctor = Doctor(
            doctor_id=request.form['doctor_id'],
            doctor_name=request.form['doctor_name'],
            password=request.form['password'],
            specialist=request.form['specialist'],
            hospital=request.form['hospital']
        )

        db.session.add(doctor)
        db.session.commit()

        return redirect('/admin-dashboard')

    return render_template('add_doctor.html')


# =========================
# APPOINTMENTS (FIXED - SINGLE VERSION)
# =========================
@app.route('/appointments')
def appointments():
    if 'user' not in session:
        return redirect('/login')

    return render_template(
        'appointments.html',
        appointments=Appointment.query.all(),
        user=session.get('user'),
        photo=session.get('photo')
    )


# =========================
# DELETE APPOINTMENT
# =========================
@app.route('/delete-appointment/<int:id>')
def delete_appointment(id):
    appointment = Appointment.query.get(id)

    if appointment:
        db.session.delete(appointment)
        db.session.commit()

    return redirect('/appointments')


# =========================
# LOGOUT
# =========================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)