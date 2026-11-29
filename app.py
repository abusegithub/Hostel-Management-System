import os
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal
from functools import wraps
from urllib.parse import quote_plus
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import func, or_
from werkzeug.security import generate_password_hash, check_password_hash
load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'local-development-secret-change-before-deployment')
u, p = (os.getenv('DB_USER', 'root'), quote_plus(os.getenv('DB_PASSWORD', '')))
h, port, name = (os.getenv('DB_HOST', '127.0.0.1'), os.getenv('DB_PORT', '3306'), os.getenv('DB_NAME', 'hostel_management_db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{u}:{p}@{h}:{port}/{name}?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['REMEMBER_COOKIE_HTTPONLY'] = True
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_pre_ping': True, 'pool_recycle': 280}
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
csrf = CSRFProtect(app)
ROLES = ['Warden 1', 'Warden 2', 'Warden 3', 'Principal', 'Manager']
MASTER_ROLE = 'Master Admin'
IST = ZoneInfo('Asia/Kolkata')

def local_now():
    return datetime.now(IST).replace(tzinfo=None)

def local_today():
    return local_now().date()

def valid_phone(value, required=False):
    value = (value or '').strip()
    if not value and (not required):
        return True
    return bool(re.fullmatch('[6-9][0-9]{9}', value))

def valid_password(value):
    return bool(re.fullmatch('(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[^A-Za-z0-9]).{8,}', value or ''))

def password_error():
    return 'Password must be at least 8 characters and include uppercase, lowercase, number and special character.'
FEES = {'BSc Nursing': Decimal('60000'), 'GNM': Decimal('50000')}

class Staff(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admission_no = db.Column(db.String(35), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    course = db.Column(db.String(20), nullable=False)
    academic_year = db.Column(db.Integer, default=1, nullable=False)
    batch = db.Column(db.String(30))
    dob = db.Column(db.Date)
    gender = db.Column(db.String(15), nullable=False)
    hostel = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    guardian_name = db.Column(db.String(120), nullable=False)
    guardian_phone = db.Column(db.String(20), nullable=False)
    emergency_phone = db.Column(db.String(20))
    blood_group = db.Column(db.String(5))
    address = db.Column(db.Text)
    admission_date = db.Column(db.Date, default=local_today, nullable=False)
    status = db.Column(db.String(20), default='Active', nullable=False)
    created_at = db.Column(db.DateTime, default=local_now)

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hostel = db.Column(db.String(10), nullable=False)
    room_number = db.Column(db.String(20), unique=True, nullable=False)
    floor = db.Column(db.String(20), nullable=False)
    capacity = db.Column(db.Integer, default=4, nullable=False)

class Facility(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hostel = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    floor = db.Column(db.String(30), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    notes = db.Column(db.String(255))

class Allocation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    start_date = db.Column(db.Date, default=local_today)
    end_date = db.Column(db.Date)
    active = db.Column(db.Boolean, default=True)
    student = db.relationship('Student', backref='allocations')
    room = db.relationship('Room', backref='allocations')

class Installment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    academic_year = db.Column(db.Integer, nullable=False)
    installment_no = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    paid_amount = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Pending')
    student = db.relationship('Student', backref='installments')
    __table_args__ = (db.UniqueConstraint('student_id', 'academic_year', 'installment_no', name='uq_student_year_inst'),)

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    installment_id = db.Column(db.Integer, db.ForeignKey('installment.id'), nullable=False)
    receipt_no = db.Column(db.String(40), unique=True, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(30), nullable=False)
    reference = db.Column(db.String(100))
    received_by = db.Column(db.String(120), nullable=False)
    paid_at = db.Column(db.DateTime, default=local_now)
    installment = db.relationship('Installment', backref='payments')

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    attendance_date = db.Column(db.Date, default=local_today)
    status = db.Column(db.String(20), default='Present')
    remarks = db.Column(db.String(255))
    student = db.relationship('Student', backref='attendance_records')
    __table_args__ = (db.UniqueConstraint('student_id', 'attendance_date', name='uq_att_student_day'),)

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(40))
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), default='Normal')
    status = db.Column(db.String(20), default='Open')
    created_at = db.Column(db.DateTime, default=local_now)
    student = db.relationship('Student', backref='complaints')

class Visitor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    visitor_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    purpose = db.Column(db.String(255))
    check_in = db.Column(db.DateTime, default=local_now)
    check_out = db.Column(db.DateTime)
    student = db.relationship('Student', backref='visitors')

@login_manager.user_loader
def load_user(uid):
    staff = db.session.get(Staff, int(uid))
    return staff if staff and staff.active else None

@app.context_processor
def globals_for_templates():
    return {'today': local_today(), 'annual_fees': FEES, 'hostel_name': 'Deepganga', 'local_now': local_now}

def roles_required(*roles):

    def deco(fn):

        @wraps(fn)
        @login_required
        def inner(*a, **kw):
            if current_user.role not in roles:
                abort(403)
            return fn(*a, **kw)
        return inner
    return deco

def active_alloc(sid):
    return Allocation.query.filter_by(student_id=sid, active=True).first()

def create_schedule(student, year, first_due=None):
    half = FEES[student.course] / 2
    d1 = first_due or local_today()
    for n, due in [(1, d1), (2, d1 + timedelta(days=180))]:
        if not Installment.query.filter_by(student_id=student.id, academic_year=year, installment_no=n).first():
            db.session.add(Installment(student_id=student.id, academic_year=year, installment_no=n, amount=half, due_date=due))

def seed_property():
    if Room.query.count() == 0:
        for n in range(1, 26):
            db.session.add(Room(hostel='Girls', room_number=f'G-{n:02d}', floor='Ground Floor' if n <= 13 else 'First Floor', capacity=4))
        for n in range(1, 9):
            db.session.add(Room(hostel='Boys', room_number=f'B-{n:02d}', floor='Ground Floor', capacity=4))
    if Facility.query.count() == 0:
        data = [('Girls', 'Guest Room', 'Ground Floor', 1, 'Guest accommodation'), ('Girls', 'Library', 'Ground Floor', 1, 'Reading and study'), ('Girls', 'Library', 'First Floor', 1, 'Reading and study'), ('Girls', 'Warden Office', 'Ground Floor', 1, 'Girls hostel office'), ('Boys', 'Study Room', 'Ground Floor', 1, 'Student study area'), ('Boys', 'Guest Floor', 'Ground Floor', 1, 'Guest accommodation area'), ('Shared', 'Common Mess', 'Shared', 1, 'One mess for both hostels')]
        for x in data:
            db.session.add(Facility(hostel=x[0], name=x[1], floor=x[2], quantity=x[3], notes=x[4]))
    db.session.commit()

@app.route('/')
def index():
    return redirect(url_for('dashboard' if current_user.is_authenticated else 'login'))

@app.route('/setup', methods=['GET', 'POST'])
def setup():
    if Staff.query.first():
        return redirect(url_for('login'))
    if request.method == 'POST':
        master_name = request.form.get('master_name', '').strip()
        master_user = request.form.get('master_user', '').strip()
        master_pass = request.form.get('master_pass', '')
        rows = []
        used = {master_user.lower()}
        errors = []
        if not master_name or not master_user or (not valid_password(master_pass)):
            errors.append('Enter Master Admin details and use a strong password. ' + password_error())
        for i, role in enumerate(ROLES, 1):
            nm = request.form.get(f'name_{i}', '').strip()
            un = request.form.get(f'user_{i}', '').strip()
            pw = request.form.get(f'pass_{i}', '')
            if not nm or not un or (not valid_password(pw)):
                errors.append(f'{role}: enter name, username and a strong password. ' + password_error())
            if not un or un.lower() in used:
                errors.append('All usernames must be unique.')
            used.add(un.lower())
            rows.append((nm, un, pw, role))
        if errors:
            for error in errors:
                flash(error, 'danger')
        else:
            db.session.add(Staff(full_name=master_name, username=master_user, password_hash=generate_password_hash(master_pass), role=MASTER_ROLE))
            for nm, un, pw, role in rows:
                db.session.add(Staff(full_name=nm, username=un, password_hash=generate_password_hash(pw), role=role))
            db.session.commit()
            flash('Master Admin and five staff accounts created.', 'success')
            return redirect(url_for('login'))
    return render_template('setup.html', roles=ROLES)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if not Staff.query.first():
        return redirect(url_for('setup'))
    if request.method == 'POST':
        failures = session.get('login_failures', 0)
        if failures >= 8:
            flash('Too many failed attempts. Close the browser and try again later.', 'danger')
        else:
            staff = Staff.query.filter_by(username=request.form.get('username', '').strip(), active=True).first()
            if staff and check_password_hash(staff.password_hash, request.form.get('password', '')):
                session.pop('login_failures', None)
                login_user(staff)
                return redirect(url_for('dashboard'))
            session['login_failures'] = failures + 1
            flash('Incorrect username or password.', 'danger')
    return render_template('login.html')

@app.post('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    girls_count = Allocation.query.join(Room).filter(Allocation.active.is_(True), Room.hostel == 'Girls').count()
    boys_count = Allocation.query.join(Room).filter(Allocation.active.is_(True), Room.hostel == 'Boys').count()
    pending = db.session.query(func.coalesce(func.sum(Installment.amount - Installment.paid_amount), 0)).filter(Installment.status != 'Paid').scalar() or 0
    collected = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).scalar() or 0
    return render_template('dashboard.html', students_count=girls_count + boys_count, girls_count=girls_count, boys_count=boys_count, girls_beds=100, boys_beds=32, open_complaints=Complaint.query.filter_by(status='Open').count(), pending=pending, collected=collected, recent=Student.query.order_by(Student.created_at.desc()).limit(6).all())

@app.route('/students')
@login_required
def students():
    q = request.args.get('q', '').strip()
    hostel = request.args.get('hostel', '')
    course = request.args.get('course', '')
    query = Student.query
    if q:
        query = query.filter(or_(Student.full_name.ilike(f'%{q}%'), Student.admission_no.ilike(f'%{q}%'), Student.phone.ilike(f'%{q}%')))
    if hostel in ['Girls', 'Boys']:
        query = query.filter_by(hostel=hostel)
    if course in ['BSc Nursing', 'GNM']:
        query = query.filter_by(course=course)
    return render_template('students.html', students=query.order_by(Student.full_name).all(), q=q, hostel=hostel, course=course)

@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def student_add():
    if request.method == 'POST':
        try:
            hostel = request.form['hostel']
            gender = request.form['gender']
            if request.form['course'] not in FEES:
                raise ValueError('Select a valid course.')
            if not valid_phone(request.form.get('phone'), True) or not valid_phone(request.form.get('guardian_phone'), True) or (not valid_phone(request.form.get('emergency_phone'))):
                raise ValueError('Phone numbers must be valid 10-digit Indian mobile numbers.')
            if hostel not in ['Girls', 'Boys'] or (hostel == 'Girls' and gender != 'Female') or (hostel == 'Boys' and gender != 'Male'):
                raise ValueError('Select a valid hostel and matching gender.')
            if not request.form.get('full_name', '').strip() or not request.form.get('admission_no', '').strip() or (not request.form.get('guardian_name', '').strip()):
                raise ValueError('Complete all required student and guardian details.')
            email = request.form.get('email', '').strip()
            if email and (not re.fullmatch('[^@\\s]+@[^@\\s]+\\.[^@\\s]+', email)):
                raise ValueError('Enter a valid email address.')
            admission_day = date.fromisoformat(request.form['admission_date'])
            birth_day = date.fromisoformat(request.form['dob']) if request.form.get('dob') else None
            if admission_day > local_today() or (birth_day and birth_day > local_today()):
                raise ValueError('Dates cannot be in the future.')
            if birth_day and birth_day >= admission_day:
                raise ValueError('Date of birth must be earlier than the admission date.')
            academic_year = int(request.form['academic_year'])
            if academic_year not in range(1, (5 if request.form['course'] == 'BSc Nursing' else 4)):
                raise ValueError('Select a valid academic year.')
            s = Student(admission_no=request.form['admission_no'].strip(), full_name=request.form['full_name'].strip(), course=request.form['course'], academic_year=academic_year, batch=request.form.get('batch', ''), dob=birth_day, gender=gender, hostel=hostel, phone=request.form['phone'].strip(), email=request.form.get('email', '').strip(), guardian_name=request.form['guardian_name'].strip(), guardian_phone=request.form['guardian_phone'].strip(), emergency_phone=request.form.get('emergency_phone', ''), blood_group=request.form.get('blood_group', ''), address=request.form.get('address', ''), admission_date=admission_day)
            db.session.add(s)
            db.session.flush()
            create_schedule(s, s.academic_year, s.admission_date)
            db.session.commit()
            flash('Student added and two fee installments generated.', 'success')
            return redirect(url_for('student_detail', sid=s.id))
        except Exception as e:
            db.session.rollback()
            flash(str(e) or 'Could not save. Check admission number is unique.', 'danger')
    return render_template('student_form.html', student=None)

@app.route('/students/<int:sid>')
@login_required
def student_detail(sid):
    s = db.get_or_404(Student, sid)
    allocation = active_alloc(s.id)
    paid = sum((p.amount for i in s.installments for p in i.payments), Decimal('0'))
    return render_template('student_detail.html', student=s, allocation=allocation, total_paid=paid)

@app.route('/students/<int:sid>/edit', methods=['GET', 'POST'])
@login_required
def student_edit(sid):
    s = db.get_or_404(Student, sid)
    if request.method == 'POST':
        if not valid_phone(request.form.get('phone'), True) or not valid_phone(request.form.get('guardian_phone'), True) or (not valid_phone(request.form.get('emergency_phone'))):
            flash('Phone numbers must be valid 10-digit Indian mobile numbers.', 'danger')
            return render_template('student_form.html', student=s)
        if not request.form.get('full_name', '').strip() or not request.form.get('guardian_name', '').strip():
            flash('Student name and guardian name are required.', 'danger')
            return render_template('student_form.html', student=s)
        email = request.form.get('email', '').strip()
        if email and (not re.fullmatch('[^@\\s]+@[^@\\s]+\\.[^@\\s]+', email)):
            flash('Enter a valid email address.', 'danger')
            return render_template('student_form.html', student=s)
        for key in ['full_name', 'phone', 'email', 'guardian_name', 'guardian_phone', 'emergency_phone', 'blood_group', 'address', 'status']:
            setattr(s, key, request.form.get(key, '').strip())
        db.session.commit()
        flash('Student profile updated.', 'success')
        return redirect(url_for('student_detail', sid=s.id))
    return render_template('student_form.html', student=s)

@app.route('/rooms')
@login_required
def rooms():
    data = []
    for r in Room.query.order_by(Room.hostel, Room.floor, Room.room_number):
        data.append((r, Allocation.query.filter_by(room_id=r.id, active=True).count()))
    return render_template('rooms.html', room_data=data, facilities=Facility.query.order_by(Facility.hostel, Facility.name).all())

@app.route('/allocations', methods=['GET', 'POST'])
@login_required
def allocations():
    if request.method == 'POST':
        try:
            s = db.get_or_404(Student, int(request.form['student_id']))
            r = db.get_or_404(Room, int(request.form['room_id']))
            if s.hostel != r.hostel:
                raise ValueError('Select a room in the same hostel as the student.')
            if active_alloc(s.id):
                raise ValueError('Student already has an active allocation.')
            if Allocation.query.filter_by(room_id=r.id, active=True).count() >= r.capacity:
                raise ValueError('Room is full.')
            db.session.add(Allocation(student_id=s.id, room_id=r.id))
            db.session.commit()
            flash('Room allocated.', 'success')
            return redirect(url_for('allocations'))
        except Exception as e:
            db.session.rollback()
            flash(str(e), 'danger')
    students = [s for s in Student.query.filter_by(status='Active').all() if not active_alloc(s.id)]
    rooms = Room.query.all()
    counts = {r.id: Allocation.query.filter_by(room_id=r.id, active=True).count() for r in rooms}
    return render_template('allocations.html', allocations=Allocation.query.filter_by(active=True).all(), students=students, rooms=rooms, counts=counts)

@app.post('/allocations/<int:aid>/checkout')
@login_required
def checkout(aid):
    a = db.get_or_404(Allocation, aid)
    a.active = False
    a.end_date = local_today()
    db.session.commit()
    flash('Student checked out.', 'success')
    return redirect(url_for('allocations'))

@app.route('/fees')
@roles_required('Principal', 'Manager', 'Master Admin')
def fees():
    return render_template('fees.html', installments=Installment.query.join(Student).order_by(Installment.due_date.desc()).all())

@app.post('/fees/generate/<int:sid>')
@roles_required('Principal', 'Manager', 'Master Admin')
def generate_next_year(sid):
    s = db.get_or_404(Student, sid)
    y = s.academic_year + 1
    if Installment.query.filter_by(student_id=s.id, academic_year=y).first():
        flash('Next year fee plan already exists.', 'warning')
    else:
        create_schedule(s, y)
        db.session.commit()
        flash(f'Two installments generated for year {y}.', 'success')
    return redirect(url_for('student_detail', sid=s.id))

@app.post('/fees/<int:iid>/pay')
@roles_required('Principal', 'Manager', 'Master Admin')
def pay(iid):
    i = db.get_or_404(Installment, iid)
    try:
        amount = Decimal(request.form['amount'])
        balance = Decimal(i.amount) - Decimal(i.paid_amount)
        if request.form.get('method') not in ['Cash', 'UPI', 'Bank transfer', 'Card']:
            raise ValueError('Select a valid payment method.')
        if amount <= 0 or amount > balance:
            raise ValueError('Payment must be greater than zero and cannot exceed the balance.')
        p = Payment(installment_id=i.id, receipt_no='PENDING', amount=amount, method=request.form['method'], reference=request.form.get('reference', ''), received_by=current_user.full_name)
        db.session.add(p)
        db.session.flush()
        p.receipt_no = f'DG-{local_now().year}-{p.id:06d}'
        i.paid_amount = Decimal(i.paid_amount) + amount
        i.status = 'Paid' if i.paid_amount >= i.amount else 'Partial'
        db.session.commit()
        flash('Payment recorded. Receipt is ready.', 'success')
        return redirect(url_for('receipt', pid=p.id))
    except Exception as e:
        db.session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('fees'))

@app.route('/receipts')
@roles_required('Principal', 'Manager', 'Master Admin')
def receipts():
    return render_template('receipts.html', payments=Payment.query.order_by(Payment.paid_at.desc()).all())

@app.route('/receipts/<int:pid>')
@roles_required('Principal', 'Manager', 'Master Admin')
def receipt(pid):
    return render_template('receipt.html', payment=db.get_or_404(Payment, pid))

@app.route('/attendance', methods=['GET', 'POST'])
@login_required
def attendance():
    try:
        day = date.fromisoformat(request.args.get('day', local_today().isoformat()))
    except ValueError:
        day = local_today()
    if request.method == 'POST':
        sid = int(request.form['student_id'])
        if request.form.get('status') not in ['Present', 'Absent', 'Late', 'Leave']:
            abort(400)
        if not db.session.get(Student, sid):
            abort(404)
        row = Attendance.query.filter_by(student_id=sid, attendance_date=day).first()
        if row:
            row.status = request.form['status']
            row.remarks = request.form.get('remarks', '')
        else:
            db.session.add(Attendance(student_id=sid, attendance_date=day, status=request.form['status'], remarks=request.form.get('remarks', '')))
        db.session.commit()
        flash('Attendance saved.', 'success')
        return redirect(url_for('attendance', day=day.isoformat()))
    return render_template('attendance.html', day=day, records=Attendance.query.filter_by(attendance_date=day).all(), students=Student.query.filter_by(status='Active').all())

@app.route('/complaints', methods=['GET', 'POST'])
@login_required
def complaints():
    if request.method == 'POST':
        if request.form.get('priority') not in ['Low', 'Normal', 'High', 'Urgent'] or not request.form.get('subject', '').strip():
            flash('Enter a subject and choose a valid priority.', 'danger')
            return redirect(url_for('complaints'))
        if not db.session.get(Student, int(request.form['student_id'])):
            abort(404)
        db.session.add(Complaint(student_id=int(request.form['student_id']), subject=request.form['subject'].strip(), category=request.form['category'], description=request.form['description'].strip(), priority=request.form['priority']))
        db.session.commit()
        flash('Complaint recorded.', 'success')
        return redirect(url_for('complaints'))
    return render_template('complaints.html', complaints=Complaint.query.order_by(Complaint.id.desc()).all(), students=Student.query.all())

@app.post('/complaints/<int:cid>/status')
@login_required
def complaint_status(cid):
    c = db.get_or_404(Complaint, cid)
    if request.form.get('status') not in ['Open', 'In Progress', 'Resolved', 'Rejected']:
        abort(400)
    c.status = request.form['status']
    db.session.commit()
    return redirect(url_for('complaints'))

@app.route('/visitors', methods=['GET', 'POST'])
@login_required
def visitors():
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        if not valid_phone(phone):
            flash('Enter a valid 10-digit Indian mobile number.', 'danger')
            return redirect(url_for('visitors'))
        db.session.add(Visitor(student_id=int(request.form['student_id']), visitor_name=request.form['visitor_name'].strip(), phone=phone, purpose=request.form.get('purpose', '').strip()))
        db.session.commit()
        flash('Visitor recorded.', 'success')
        return redirect(url_for('visitors'))
    return render_template('visitors.html', visitors=Visitor.query.order_by(Visitor.id.desc()).limit(200).all(), students=Student.query.all())

@app.post('/visitors/<int:vid>/checkout')
@login_required
def visitor_checkout(vid):
    v = db.get_or_404(Visitor, vid)
    v.check_out = local_now()
    db.session.commit()
    return redirect(url_for('visitors'))

@app.route('/staff', methods=['GET', 'POST'])
@roles_required('Master Admin')
def staff_management():
    if request.method == 'POST':
        name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', '')
        if not name or not username or role not in ROLES or (not valid_password(password)):
            flash('Enter valid staff details and a strong password. ' + password_error(), 'danger')
        elif Staff.query.filter(func.lower(Staff.username) == username.lower()).first():
            flash('That username is already in use.', 'danger')
        else:
            db.session.add(Staff(full_name=name, username=username, password_hash=generate_password_hash(password), role=role))
            db.session.commit()
            flash('Staff account created.', 'success')
            return redirect(url_for('staff_management'))
    staff = Staff.query.order_by(Staff.role, Staff.full_name).all()
    return render_template('staff.html', staff=staff, roles=ROLES)

@app.post('/staff/<int:staff_id>/update')
@roles_required('Master Admin')
def staff_update(staff_id):
    member = db.get_or_404(Staff, staff_id)
    name = request.form.get('full_name', '').strip()
    username = request.form.get('username', '').strip()
    role = request.form.get('role', '')
    duplicate = Staff.query.filter(func.lower(Staff.username) == username.lower(), Staff.id != member.id).first()
    if not name or not username or role not in ROLES or duplicate or (member.role == MASTER_ROLE and role != MASTER_ROLE and (Staff.query.filter_by(role=MASTER_ROLE, active=True).count() <= 1)):
        flash('Check the name, username and role. Keep at least one active Master Admin account.', 'danger')
    else:
        member.full_name = name
        member.username = username
        member.role = role
        db.session.commit()
        flash('Staff account updated.', 'success')
    return redirect(url_for('staff_management'))

@app.post('/staff/<int:staff_id>/password')
@roles_required('Master Admin')
def staff_password(staff_id):
    member = db.get_or_404(Staff, staff_id)
    password = request.form.get('password', '')
    if not valid_password(password):
        flash(password_error(), 'danger')
    else:
        member.password_hash = generate_password_hash(password)
        db.session.commit()
        flash('Password reset successfully.', 'success')
    return redirect(url_for('staff_management'))

@app.post('/staff/<int:staff_id>/toggle')
@roles_required('Master Admin')
def staff_toggle(staff_id):
    member = db.get_or_404(Staff, staff_id)
    if member.id == current_user.id:
        flash('You cannot deactivate your own account.', 'danger')
    elif member.role == MASTER_ROLE and Staff.query.filter_by(role=MASTER_ROLE, active=True).count() <= 1:
        flash('At least one active Master Admin must remain.', 'danger')
    else:
        member.active = not member.active
        db.session.commit()
        flash('Staff account status updated.', 'success')
    return redirect(url_for('staff_management'))

@app.cli.command('create-master-admin')
def create_master_admin():
    """Create the first Master Admin for an existing installation."""
    with app.app_context():
        if Staff.query.filter_by(role=MASTER_ROLE).first():
            print('A Master Admin already exists.')
            return
        from getpass import getpass
        full_name = input('Full name: ').strip()
        username = input('Username: ').strip()
        password = getpass('Password: ')
        if not full_name or not username or (not valid_password(password)):
            print(password_error())
            return
        if Staff.query.filter(func.lower(Staff.username) == username.lower()).first():
            print('That username is already in use.')
            return
        db.session.add(Staff(full_name=full_name, username=username, password_hash=generate_password_hash(password), role=MASTER_ROLE))
        db.session.commit()
        print('Master Admin created.')

@app.route('/health')
def health():
    try:
        db.session.execute(db.text('SELECT 1'))
        return {'application': 'Hostel Management System', 'database': 'Connected', 'status': 'success'}
    except Exception as e:
        return ({'database': 'Disconnected', 'status': 'error', 'message': str(e)}, 500)

@app.errorhandler(403)
def forbidden(e):
    return (render_template('error.html', code=403, message='Your staff role cannot access this section.'), 403)

@app.errorhandler(404)
def missing(e):
    return (render_template('error.html', code=404, message='Page not found.'), 404)
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_property()
    app.run(host="0.0.0.0", port=5000, debug=True)
