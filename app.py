from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
import shutil
import re
import pyotp
import qrcode
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

# Security Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Template Configuration - Force reload templates
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# Database Configuration - MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 
    'mysql+pymysql://root:root@localhost:3306/penilaian_360'
)
# Fallback to SQLite for development (uncomment if needed)
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///penilaian_360.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['BACKUP_FOLDER'] = 'backups'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Session Configuration
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Set to True if using HTTPS
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('HTTPS_ENABLED', 'False') == 'True'

db = SQLAlchemy(app)

# Create backup folder if not exists
if not os.path.exists(app.config['BACKUP_FOLDER']):
    os.makedirs(app.config['BACKUP_FOLDER'])

# Models
class User(db.Model):
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Data Identitas
    nip = db.Column(db.String(50), unique=True)
    nama = db.Column(db.String(100), nullable=False)
    tempat_lahir = db.Column(db.String(100))
    tgl_lahir = db.Column(db.Date)
    jenis_kelamin = db.Column(db.String(10))  # L/P
    
    # Data Kontak
    alamat = db.Column(db.Text)
    email = db.Column(db.String(100))
    no_handphone = db.Column(db.String(20))
    
    # Data Login & Akses
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='pegawai')  # admin, operator, pegawai
    mfa_enabled = db.Column(db.Boolean, default=False)
    mfa_secret = db.Column(db.String(32))  # TOTP secret key
    
    # Data Organisasi
    unit_kerja = db.Column(db.String(100), nullable=False)
    jabatan = db.Column(db.String(100), nullable=False)
    atasan_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    instansi_induk = db.Column(db.String(200))
    
    # Data Kepegawaian
    status_kepegawaian = db.Column(db.String(50))  # Tetap/Kontrak/Honorer
    pendidikan = db.Column(db.String(100))
    pangkat_lama = db.Column(db.String(100))
    golongan_lama = db.Column(db.String(50))
    tmt_lama = db.Column(db.Date)
    masa_kerja_gol = db.Column(db.String(50))
    gaji_pokok = db.Column(db.Numeric(15, 2))
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    atasan = db.relationship('User', remote_side=[id], backref='bawahan', foreign_keys=[atasan_id])

class PeriodePenilaian(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_periode = db.Column(db.String(100), nullable=False)
    tahun = db.Column(db.Integer, nullable=False)
    tanggal_mulai = db.Column(db.Date, nullable=False)
    tanggal_selesai = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='aktif')  # aktif, selesai
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class KriteriaPenilaian(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_kriteria = db.Column(db.String(200), nullable=False)
    bobot = db.Column(db.Float, default=1.0)
    kategori = db.Column(db.String(50), nullable=False)  # kompetensi, kinerja, sikap
    deskripsi = db.Column(db.Text)
    jabatan_id = db.Column(db.Integer, db.ForeignKey('jabatan.id'), nullable=True)  # NULL = untuk semua jabatan
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    jabatan = db.relationship('Jabatan', backref='kriteria_list')

class PenilaianKinerja(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    periode_id = db.Column(db.Integer, db.ForeignKey('periode_penilaian.id'), nullable=False)
    yang_dinilai_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    penilai_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    kriteria_id = db.Column(db.Integer, db.ForeignKey('kriteria_penilaian.id'), nullable=False)
    nilai = db.Column(db.Integer, nullable=False)  # 1-5
    komentar = db.Column(db.Text)
    jenis_penilai = db.Column(db.String(20), nullable=False)  # atasan, bawahan, rekan, diri_sendiri
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    periode = db.relationship('PeriodePenilaian', backref='penilaian')
    yang_dinilai = db.relationship('User', foreign_keys=[yang_dinilai_id], backref='dinilai_oleh')
    penilai = db.relationship('User', foreign_keys=[penilai_id], backref='menilai')
    kriteria = db.relationship('KriteriaPenilaian', backref='penilaian')

class UnitKerja(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_unit = db.Column(db.String(100), nullable=False, unique=True)
    kode_unit = db.Column(db.String(20))
    aktif = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Jabatan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_jabatan = db.Column(db.String(100), nullable=False, unique=True)
    level = db.Column(db.String(50))  # Direktur, Manager, Staff, dll
    aktif = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AppConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Helper functions for app config
def get_config(key, default=''):
    config = AppConfig.query.filter_by(key=key).first()
    return config.value if config else default

def set_config(key, value):
    config = AppConfig.query.filter_by(key=key).first()
    if config:
        config.value = value
        config.updated_at = datetime.utcnow()
    else:
        config = AppConfig(key=key, value=value)
        db.session.add(config)
    db.session.commit()

# Security Helper Functions
def validate_input(data, field_name, min_length=1, max_length=255, required=True):
    """Validate user input with length constraints"""
    value = data.get(field_name, '').strip()
    
    if required and not value:
        return False, f'{field_name} tidak boleh kosong'
    
    if value and len(value) < min_length:
        return False, f'{field_name} minimal {min_length} karakter'
    
    if value and len(value) > max_length:
        return False, f'{field_name} maksimal {max_length} karakter'
    
    return True, value

def validate_password_strength(password):
    """
    Validate password complexity:
    - Minimal 8 karakter
    - Minimal 1 huruf besar
    - Minimal 1 huruf kecil
    - Minimal 1 angka
    """
    if len(password) < 8:
        return False, 'Password minimal 8 karakter'
    
    if not re.search(r'[A-Z]', password):
        return False, 'Password harus mengandung minimal 1 huruf besar'
    
    if not re.search(r'[a-z]', password):
        return False, 'Password harus mengandung minimal 1 huruf kecil'
    
    if not re.search(r'\d', password):
        return False, 'Password harus mengandung minimal 1 angka'
    
    return True, 'Password valid'

def sanitize_html(text):
    """Basic HTML sanitization to prevent XSS"""
    if not text:
        return text
    
    # Replace dangerous characters
    text = str(text)
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&#x27;')
    text = text.replace('&', '&amp;')
    
    return text

# MFA Helper Functions
def generate_mfa_secret():
    """Generate a new TOTP secret for MFA"""
    return pyotp.random_base32()

def get_totp_uri(username, secret):
    """Generate TOTP URI for QR code"""
    app_name = get_config('app_name', 'Si-Penja YPPK')
    return pyotp.totp.TOTP(secret).provisioning_uri(
        name=username,
        issuer_name=f"{app_name}"
    )

def verify_totp_token(secret, token):
    """Verify TOTP token"""
    if not secret or not token:
        return False
    
    totp = pyotp.TOTP(secret)
    # Allow 1 time step before and after for clock skew
    return totp.verify(token, valid_window=1)

def generate_qr_code(data):
    """Generate QR code image"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to bytes
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    
    return img_io

# Context processor untuk config
@app.context_processor
def inject_config():
    return {
        'app_name': get_config('app_name', 'Si-Penja YPPK'),
        'app_full_name': get_config('app_full_name', 'Si-Penja YPPK - Sistem Penilaian Kinerja 360°'),
        'organization_name': get_config('organization_name', 'Yayasan Pendidikan dan Persekolahan Kristen'),
    }

# Security Headers
@app.after_request
def set_security_headers(response):
    """Add security headers to all responses"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Only set HSTS if HTTPS is enabled
    if app.config['SESSION_COOKIE_SECURE']:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    # Content Security Policy
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
        "font-src 'self' https://cdnjs.cloudflare.com; "
        "img-src 'self' data:;"
    )
    
    return response

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        mfa_token = request.form.get('mfa_token', '').strip()
        
        # Input validation
        if not username or not password:
            flash('Username dan password harus diisi!', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        # Check if this is MFA verification (password already verified)
        if mfa_token and session.get('mfa_password_verified') and session.get('mfa_user_id'):
            # This is MFA verification step - password was already verified
            if not user or user.id != session.get('mfa_user_id'):
                flash('Session tidak valid. Silakan login kembali.', 'error')
                session.pop('mfa_user_id', None)
                session.pop('mfa_password_verified', None)
                return redirect(url_for('login'))
            
            # Verify MFA token
            if verify_totp_token(user.mfa_secret, mfa_token):
                # MFA verified, complete login
                session.permanent = True
                session['user_id'] = user.id
                session['username'] = user.username
                session['nama'] = user.nama
                session['role'] = user.role
                session['login_time'] = datetime.now().isoformat()
                
                # Clear MFA session
                session.pop('mfa_user_id', None)
                session.pop('mfa_password_verified', None)
                
                flash('Login berhasil!', 'success')
                return redirect(url_for('dashboard'))
            else:
                # MFA token invalid
                flash('Kode MFA salah! Silakan coba lagi.', 'error')
                return render_template('login_mfa.html', username=username)
        
        # This is initial login - verify password
        if user and check_password_hash(user.password_hash, password):
            # Password correct, check if MFA is enabled
            if user.mfa_enabled:
                # MFA is enabled, show MFA input form
                session['mfa_user_id'] = user.id
                session['mfa_password_verified'] = True  # Mark that password is already verified
                return render_template('login_mfa.html', username=username)
            else:
                # MFA not enabled - allow login without MFA
                session.permanent = True
                session['user_id'] = user.id
                session['username'] = user.username
                session['nama'] = user.nama
                session['role'] = user.role
                session['login_time'] = datetime.now().isoformat()
                
                flash('Login berhasil!', 'success')
                return redirect(url_for('dashboard'))
        else:
            # Failed login
            flash('Username atau password salah!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout berhasil!', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    
    # Statistik untuk dashboard
    total_pegawai = User.query.filter_by(role='pegawai').count()
    total_penilaian = PenilaianKinerja.query.count()
    
    return render_template('dashboard.html', 
                         user=user, 
                         periode_aktif=periode_aktif,
                         total_pegawai=total_pegawai,
                         total_penilaian=total_penilaian)

# Additional Routes
@app.route('/penilaian-saya')
def penilaian_saya():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    
    # Get penilaian untuk user ini
    penilaian_data = []
    if periode_aktif:
        penilaian = db.session.query(
            PenilaianKinerja, KriteriaPenilaian, User
        ).join(
            KriteriaPenilaian, PenilaianKinerja.kriteria_id == KriteriaPenilaian.id
        ).join(
            User, PenilaianKinerja.penilai_id == User.id
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).all()
        
        for p, k, penilai in penilaian:
            penilaian_data.append({
                'kriteria': k.nama_kriteria,
                'kategori': k.kategori,
                'nilai': p.nilai,
                'penilai': penilai.nama,
                'jenis_penilai': p.jenis_penilai,
                'komentar': p.komentar
            })
    
    return render_template('penilaian_saya.html', 
                         penilaian_data=penilaian_data,
                         periode_aktif=periode_aktif)

@app.route('/export-penilaian-saya-pdf/<int:user_id>')
def export_penilaian_saya_pdf(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Authorization check - user can only export their own data
    current_user_id = session['user_id']
    if current_user_id != user_id:
        flash('Anda hanya dapat mengekspor data penilaian Anda sendiri', 'danger')
        return redirect(url_for('penilaian_saya'))

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from io import BytesIO
    from flask import send_file

    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    if not periode_aktif:
        flash('Tidak ada periode aktif', 'warning')
        return redirect(url_for('penilaian_saya'))

    user = User.query.get_or_404(user_id)

    # Get penilaian data
    penilaian = db.session.query(
        PenilaianKinerja, KriteriaPenilaian, User
    ).join(
        KriteriaPenilaian, PenilaianKinerja.kriteria_id == KriteriaPenilaian.id
    ).join(
        User, PenilaianKinerja.penilai_id == User.id
    ).filter(
        PenilaianKinerja.yang_dinilai_id == user_id,
        PenilaianKinerja.periode_id == periode_aktif.id
    ).all()

    if not penilaian:
        flash('Belum ada penilaian untuk periode ini', 'warning')
        return redirect(url_for('penilaian_saya'))

    # Calculate statistics
    nilai_list = [p.nilai for p, k, penilai in penilaian]
    rata_rata = round(sum(nilai_list) / len(nilai_list), 2)
    nilai_tertinggi = max(nilai_list)
    nilai_terendah = min(nilai_list)
    total_penilaian = len(nilai_list)

    # Calculate predikat
    if rata_rata >= 4.5:
        predikat = 'SANGAT BAIK'
        praktik_status = 'Melampaui Ekspektasi'
        perilaku_status = 'Melampaui Ekspektasi'
    elif rata_rata >= 3.5:
        predikat = 'BAIK'
        praktik_status = 'Sesuai Ekspektasi'
        perilaku_status = 'Sesuai Ekspektasi'
    elif rata_rata >= 2.5:
        predikat = 'CUKUP'
        praktik_status = 'Cukup Sesuai Ekspektasi'
        perilaku_status = 'Cukup Sesuai Ekspektasi'
    elif rata_rata >= 1.5:
        predikat = 'KURANG'
        praktik_status = 'Di Bawah Ekspektasi'
        perilaku_status = 'Di Bawah Ekspektasi'
    else:
        predikat = 'SANGAT KURANG'
        praktik_status = 'Jauh Di Bawah Ekspektasi'
        perilaku_status = 'Jauh Di Bawah Ekspektasi'

    # Get breakdown per jenis penilai
    breakdown_penilai = []
    jenis_penilai_list = [
        ('atasan', 'Atasan'),
        ('rekan', 'Rekan'),
        ('bawahan', 'Bawahan'),
        ('diri_sendiri', 'Diri Sendiri')
    ]

    for jenis, label in jenis_penilai_list:
        penilaian_jenis = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.jenis_penilai == jenis,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        if penilaian_jenis.jumlah > 0:
            breakdown_penilai.append({
                'jenis_penilai': label,
                'rata_rata': round(penilaian_jenis.rata_rata or 0, 2),
                'jumlah': penilaian_jenis.jumlah
            })

    # Get breakdown per kriteria
    kriteria_list = KriteriaPenilaian.query.all()
    breakdown_kriteria = []

    for kriteria in kriteria_list:
        penilaian_kriteria = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.kriteria_id == kriteria.id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        if penilaian_kriteria.jumlah > 0:
            breakdown_kriteria.append({
                'nama_kriteria': kriteria.nama_kriteria,
                'kategori': kriteria.kategori,
                'rata_rata': round(penilaian_kriteria.rata_rata or 0, 2),
                'jumlah': penilaian_kriteria.jumlah
            })

    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#0066CC'),
        spaceAfter=20,
        alignment=TA_CENTER
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#0066CC'),
        spaceAfter=10,
        spaceBefore=15
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        leading=12
    )

    # Title
    title = Paragraph(f"HASIL PENILAIAN KINERJA 360°", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.1*inch))

    # Employee info
    info_data = [
        ['Nama', ':', user.nama],
        ['Jabatan', ':', user.jabatan],
        ['Unit Kerja', ':', user.unit_kerja],
        ['Periode', ':', periode_aktif.nama_periode],
    ]

    info_table = Table(info_data, colWidths=[1.5*inch, 0.3*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))

    # Summary Cards
    summary_data = [
        ['Rata-rata Keseluruhan', 'Total Penilaian', 'Nilai Tertinggi', 'Nilai Terendah'],
        [str(rata_rata), str(total_penilaian), str(nilai_tertinggi), str(nilai_terendah)]
    ]

    summary_table = Table(summary_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, 1), 12),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 1), (-1, 1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))

    # Predikat Kinerja Section
    elements.append(Paragraph("Predikat Kinerja", heading_style))

    predikat_data = [
        ['Praktik Kinerja', ':', praktik_status],
        ['Perilaku Kerja', ':', perilaku_status],
        ['Predikat Kinerja', ':', predikat],
    ]

    predikat_table = Table(predikat_data, colWidths=[1.5*inch, 0.3*inch, 4*inch])
    predikat_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 2), (2, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTSIZE', (2, 2), (2, 2), 12),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TEXTCOLOR', (2, 2), (2, 2), colors.HexColor('#0066CC')),
    ]))
    elements.append(predikat_table)
    elements.append(Spacer(1, 0.1*inch))

    # Keterangan Predikat
    keterangan_text = Paragraph(
        "<b>Keterangan Predikat:</b><br/>"
        "4.5 - 5.0 = Sangat Baik<br/>"
        "3.5 - 4.4 = Baik<br/>"
        "2.5 - 3.4 = Cukup<br/>"
        "1.5 - 2.4 = Kurang<br/>"
        "&lt; 1.5 = Sangat Kurang",
        normal_style
    )
    elements.append(keterangan_text)
    elements.append(Spacer(1, 0.1*inch))

    # Catatan
    catatan_text = Paragraph(
        "<b>Catatan:</b><br/>"
        "1. Predikat kinerja berdasarkan rata-rata nilai keseluruhan dari penilaian 360°<br/>"
        "2. Penilaian mencakup aspek kompetensi, kinerja, dan sikap kerja<br/>"
        "3. Dokumen ini dapat digunakan untuk konversi Angka Kredit di e-Kinerja BKN",
        normal_style
    )
    elements.append(catatan_text)
    elements.append(Spacer(1, 0.3*inch))

    # Breakdown per jenis penilai
    if breakdown_penilai:
        elements.append(Paragraph("Breakdown per Jenis Penilai", heading_style))

        penilai_data = [['Jenis Penilai', 'Rata-rata', 'Jumlah']]
        for item in breakdown_penilai:
            penilai_data.append([
                item['jenis_penilai'],
                str(item['rata_rata']),
                str(item['jumlah'])
            ])

        penilai_table = Table(penilai_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
        penilai_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(penilai_table)
        elements.append(Spacer(1, 0.2*inch))

    # Breakdown per kriteria
    if breakdown_kriteria:
        elements.append(Paragraph("Breakdown per Kriteria", heading_style))

        kriteria_data = [['Kriteria', 'Kategori', 'Rata-rata', 'Jumlah']]
        for item in breakdown_kriteria:
            kriteria_data.append([
                item['nama_kriteria'],
                item['kategori'].title(),
                str(item['rata_rata']),
                str(item['jumlah'])
            ])

        kriteria_table = Table(kriteria_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1*inch])
        kriteria_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(kriteria_table)

    # Build PDF
    doc.build(elements)
    buffer.seek(0)

    filename = f"Penilaian_Saya_{user.nama.replace(' ', '_')}_{periode_aktif.nama_periode.replace(' ', '_')}.pdf"

    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )


@app.route('/beri-penilaian')
def beri_penilaian():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = User.query.get(user_id)
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    
    # Tentukan siapa yang bisa dinilai berdasarkan hierarki dan unit kerja
    yang_bisa_dinilai = []
    
    if periode_aktif:
        # 1. Atasan langsung (jika ada)
        if user.atasan_id:
            atasan = User.query.get(user.atasan_id)
            if atasan and atasan not in yang_bisa_dinilai:
                yang_bisa_dinilai.append(atasan)
        
        # 2. Bawahan langsung (yang atasan_id-nya adalah user ini)
        bawahan_list = User.query.filter_by(atasan_id=user_id, role='pegawai').all()
        for bawahan in bawahan_list:
            if bawahan not in yang_bisa_dinilai:
                yang_bisa_dinilai.append(bawahan)
        
        # 3. Rekan setingkat (unit kerja sama, bukan diri sendiri, bukan atasan, bukan bawahan)
        rekan_list = User.query.filter(
            User.id != user_id,
            User.role == 'pegawai',
            User.unit_kerja == user.unit_kerja
        ).all()
        
        for rekan in rekan_list:
            # Pastikan bukan atasan dan bukan bawahan
            if rekan.id != user.atasan_id and rekan.atasan_id != user_id:
                if rekan not in yang_bisa_dinilai:
                    yang_bisa_dinilai.append(rekan)
        
        # 4. Diri sendiri (untuk self-assessment)
        if user not in yang_bisa_dinilai:
            yang_bisa_dinilai.append(user)
    
    kriteria = KriteriaPenilaian.query.all()
    
    # Get riwayat penilaian yang sudah dibuat oleh user ini
    riwayat_penilaian = []
    if periode_aktif:
        # Query untuk mendapatkan daftar penilaian yang sudah dibuat
        penilaian_grouped = db.session.query(
            PenilaianKinerja.yang_dinilai_id,
            PenilaianKinerja.jenis_penilai,
            db.func.max(PenilaianKinerja.created_at).label('tanggal')
        ).filter(
            PenilaianKinerja.penilai_id == user_id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).group_by(
            PenilaianKinerja.yang_dinilai_id,
            PenilaianKinerja.jenis_penilai
        ).all()
        
        for yang_dinilai_id, jenis_penilai, tanggal in penilaian_grouped:
            yang_dinilai = User.query.get(yang_dinilai_id)
            if yang_dinilai:
                riwayat_penilaian.append({
                    'yang_dinilai': yang_dinilai,
                    'jenis_penilai': jenis_penilai,
                    'tanggal': tanggal
                })
    
    return render_template('beri_penilaian.html',
                         yang_bisa_dinilai=yang_bisa_dinilai,
                         kriteria=kriteria,
                         periode_aktif=periode_aktif,
                         riwayat_penilaian=riwayat_penilaian,
                         current_user=user)

@app.route('/get-kriteria-by-jabatan/<jabatan>')
def get_kriteria_by_jabatan(jabatan):
    """Get kriteria berdasarkan jabatan yang dinilai"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        # Get jabatan object
        jabatan_obj = Jabatan.query.filter_by(nama_jabatan=jabatan).first()
        
        if jabatan_obj:
            # Get kriteria khusus untuk jabatan ini + kriteria umum (jabatan_id = NULL)
            kriteria_list = KriteriaPenilaian.query.filter(
                db.or_(
                    KriteriaPenilaian.jabatan_id == jabatan_obj.id,
                    KriteriaPenilaian.jabatan_id == None
                )
            ).all()
        else:
            # Jika jabatan tidak ditemukan, ambil kriteria umum saja
            kriteria_list = KriteriaPenilaian.query.filter_by(jabatan_id=None).all()
        
        # Convert to JSON
        kriteria_data = []
        for k in kriteria_list:
            kriteria_data.append({
                'id': k.id,
                'nama_kriteria': k.nama_kriteria,
                'kategori': k.kategori,
                'bobot': k.bobot,
                'deskripsi': k.deskripsi or ''
            })
        
        return jsonify({
            'success': True,
            'kriteria': kriteria_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/submit-penilaian', methods=['POST'])
def submit_penilaian():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    penilai_id = session['user_id']
    yang_dinilai_id = request.form['yang_dinilai_id']
    jenis_penilai = request.form['jenis_penilai']
    periode_id = request.form['periode_id']
    
    # Validasi: Pastikan yang dinilai ada dalam daftar yang boleh dinilai
    penilai = User.query.get(penilai_id)
    yang_dinilai = User.query.get(yang_dinilai_id)
    
    if not yang_dinilai:
        flash('Pegawai yang dinilai tidak ditemukan!', 'error')
        return redirect(url_for('beri_penilaian'))
    
    # Validasi relasi (atasan, bawahan, rekan, atau diri sendiri)
    is_valid = False
    
    # Cek apakah diri sendiri
    if int(yang_dinilai_id) == penilai_id:
        is_valid = True
    # Cek apakah atasan langsung
    elif penilai.atasan_id == int(yang_dinilai_id):
        is_valid = True
    # Cek apakah bawahan langsung
    elif yang_dinilai.atasan_id == penilai_id:
        is_valid = True
    # Cek apakah rekan (unit kerja sama, bukan atasan, bukan bawahan)
    elif (penilai.unit_kerja == yang_dinilai.unit_kerja and 
          penilai.atasan_id != int(yang_dinilai_id) and 
          yang_dinilai.atasan_id != penilai_id):
        is_valid = True
    
    if not is_valid:
        flash('Anda tidak memiliki akses untuk menilai pegawai ini!', 'error')
        return redirect(url_for('beri_penilaian'))
    
    # Hapus penilaian lama jika ada
    PenilaianKinerja.query.filter_by(
        penilai_id=penilai_id,
        yang_dinilai_id=yang_dinilai_id,
        periode_id=periode_id,
        jenis_penilai=jenis_penilai
    ).delete()
    
    # Simpan penilaian baru
    kriteria_list = KriteriaPenilaian.query.all()
    for kriteria in kriteria_list:
        nilai = request.form.get(f'nilai_{kriteria.id}')
        komentar = request.form.get(f'komentar_{kriteria.id}', '')
        
        if nilai:
            penilaian = PenilaianKinerja(
                periode_id=periode_id,
                yang_dinilai_id=yang_dinilai_id,
                penilai_id=penilai_id,
                kriteria_id=kriteria.id,
                nilai=int(nilai),
                komentar=komentar,
                jenis_penilai=jenis_penilai
            )
            db.session.add(penilaian)
    
    db.session.commit()
    flash('Penilaian berhasil disimpan!', 'success')
    return redirect(url_for('beri_penilaian'))

@app.route('/detail-penilaian/<int:yang_dinilai_id>/<jenis_penilai>')
def detail_penilaian(yang_dinilai_id, jenis_penilai):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    penilai_id = session['user_id']
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    
    if not periode_aktif:
        flash('Tidak ada periode aktif!', 'error')
        return redirect(url_for('beri_penilaian'))
    
    # Get detail penilaian
    penilaian_detail = db.session.query(
        PenilaianKinerja, KriteriaPenilaian
    ).join(
        KriteriaPenilaian, PenilaianKinerja.kriteria_id == KriteriaPenilaian.id
    ).filter(
        PenilaianKinerja.penilai_id == penilai_id,
        PenilaianKinerja.yang_dinilai_id == yang_dinilai_id,
        PenilaianKinerja.jenis_penilai == jenis_penilai,
        PenilaianKinerja.periode_id == periode_aktif.id
    ).all()
    
    yang_dinilai = User.query.get(yang_dinilai_id)
    
    if not penilaian_detail:
        flash('Data penilaian tidak ditemukan!', 'error')
        return redirect(url_for('beri_penilaian'))
    
    return render_template('detail_penilaian.html',
                         penilaian_detail=penilaian_detail,
                         yang_dinilai=yang_dinilai,
                         jenis_penilai=jenis_penilai,
                         periode_aktif=periode_aktif)

@app.route('/laporan')
def laporan():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    laporan_data = []
    current_user_id = session['user_id']
    is_admin = session.get('role') == 'admin'
    
    # Get unit kerja dan jabatan untuk filter
    unit_kerja_list = UnitKerja.query.filter_by(aktif=True).order_by(UnitKerja.nama_unit).all()
    jabatan_list = Jabatan.query.filter_by(aktif=True).order_by(Jabatan.nama_jabatan).all()
    
    user_role = session.get('role')
    is_admin = user_role == 'admin'
    is_operator = user_role == 'operator'
    
    if periode_aktif:
        # Tentukan users berdasarkan role
        if is_admin:
            # Admin bisa lihat semua
            users = User.query.filter_by(role='pegawai').all()
        elif is_operator:
            # Operator hanya bisa lihat pegawai di unit kerjanya
            current_user = User.query.get(current_user_id)
            users = User.query.filter_by(
                role='pegawai',
                unit_kerja=current_user.unit_kerja
            ).all()
        else:
            # Pegawai hanya bisa lihat dirinya sendiri
            users = User.query.filter_by(id=current_user_id).all()
        
        for user in users:
            penilaian = db.session.query(
                db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
                db.func.count(PenilaianKinerja.id).label('jumlah')
            ).filter(
                PenilaianKinerja.yang_dinilai_id == user.id,
                PenilaianKinerja.periode_id == periode_aktif.id
            ).first()
            
            laporan_data.append({
                'id': user.id,
                'nama': user.nama,
                'jabatan': user.jabatan,
                'unit_kerja': user.unit_kerja,
                'rata_rata': round(penilaian.rata_rata or 0, 2),
                'jumlah_penilaian': penilaian.jumlah or 0
            })
    
    return render_template('laporan.html',
                         laporan_data=laporan_data,
                         periode_aktif=periode_aktif,
                         is_admin=is_admin or is_operator,  # Operator juga bisa lihat semua fitur laporan unit-nya
                         unit_kerja_list=unit_kerja_list,
                         jabatan_list=jabatan_list)

@app.route('/detail-laporan/<int:user_id>')
def detail_laporan(user_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    # Authorization check: pegawai hanya bisa lihat data dirinya sendiri
    current_user_id = session['user_id']
    is_admin = session.get('role') == 'admin'
    
    if not is_admin and current_user_id != user_id:
        return jsonify({'success': False, 'message': 'Anda tidak memiliki akses ke data ini'})
    
    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    if not periode_aktif:
        return jsonify({'success': False, 'message': 'Tidak ada periode aktif'})
    
    user = User.query.get_or_404(user_id)
    
    # Get penilaian breakdown per kriteria
    kriteria_list = KriteriaPenilaian.query.all()
    breakdown_kriteria = []
    
    for kriteria in kriteria_list:
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.kriteria_id == kriteria.id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()
        
        if penilaian.jumlah > 0:
            breakdown_kriteria.append({
                'nama_kriteria': kriteria.nama_kriteria,
                'kategori': kriteria.kategori,
                'rata_rata': round(penilaian.rata_rata or 0, 2),
                'jumlah': penilaian.jumlah
            })
    
    # Get penilaian breakdown per jenis penilai
    breakdown_penilai = []
    jenis_penilai_list = ['atasan', 'rekan', 'bawahan', 'diri_sendiri']
    
    for jenis in jenis_penilai_list:
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.jenis_penilai == jenis,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()
        
        if penilaian.jumlah > 0:
            breakdown_penilai.append({
                'jenis_penilai': jenis,
                'rata_rata': round(penilaian.rata_rata or 0, 2),
                'jumlah': penilaian.jumlah
            })
    
    # Get overall average
    overall = db.session.query(
        db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
        db.func.count(PenilaianKinerja.id).label('jumlah')
    ).filter(
        PenilaianKinerja.yang_dinilai_id == user_id,
        PenilaianKinerja.periode_id == periode_aktif.id
    ).first()
    
    return jsonify({
        'success': True,
        'data': {
            'nama': user.nama,
            'jabatan': user.jabatan,
            'unit_kerja': user.unit_kerja,
            'rata_rata_keseluruhan': round(overall.rata_rata or 0, 2),
            'total_penilaian': overall.jumlah or 0,
            'breakdown_kriteria': breakdown_kriteria,
            'breakdown_penilai': breakdown_penilai
        }
    })

@app.route('/export-excel')
def export_excel():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Check authorization
    user_role = session.get('role')
    if user_role not in ['admin', 'operator']:
        flash('Anda tidak memiliki akses untuk export data', 'danger')
        return redirect(url_for('laporan'))

    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from io import BytesIO
    from flask import send_file

    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    if not periode_aktif:
        flash('Tidak ada periode aktif', 'warning')
        return redirect(url_for('laporan'))

    # Get data based on role
    current_user_id = session['user_id']
    is_admin = user_role == 'admin'

    if is_admin:
        users = User.query.filter_by(role='pegawai').all()
    else:  # operator
        current_user = User.query.get(current_user_id)
        users = User.query.filter_by(
            role='pegawai',
            unit_kerja=current_user.unit_kerja
        ).all()

    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Laporan Penilaian"

    # Header styling
    header_fill = PatternFill(start_color="0066CC", end_color="0066CC", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Title
    ws.merge_cells('A1:G1')
    ws['A1'] = f"LAPORAN PENILAIAN KINERJA 360° - {periode_aktif.nama_periode}"
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')

    # Headers
    headers = ['No', 'Nama Pegawai', 'Jabatan', 'Unit Kerja', 'Rata-rata Nilai', 'Jumlah Penilaian', 'Status']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border

    # Data
    row = 4
    for idx, user in enumerate(users, 1):
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user.id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        rata_rata = round(penilaian.rata_rata or 0, 2)
        jumlah = penilaian.jumlah or 0

        if jumlah >= 3:
            status = 'Lengkap'
        elif jumlah > 0:
            status = 'Parsial'
        else:
            status = 'Belum Ada'

        ws.cell(row=row, column=1, value=idx).border = border
        ws.cell(row=row, column=2, value=user.nama).border = border
        ws.cell(row=row, column=3, value=user.jabatan).border = border
        ws.cell(row=row, column=4, value=user.unit_kerja).border = border
        ws.cell(row=row, column=5, value=rata_rata).border = border
        ws.cell(row=row, column=5).alignment = Alignment(horizontal='center')
        ws.cell(row=row, column=6, value=jumlah).border = border
        ws.cell(row=row, column=6).alignment = Alignment(horizontal='center')
        ws.cell(row=row, column=7, value=status).border = border
        ws.cell(row=row, column=7).alignment = Alignment(horizontal='center')

        row += 1

    # Adjust column widths
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 25
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 18
    ws.column_dimensions['G'].width = 15

    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"Laporan_Penilaian_{periode_aktif.nama_periode.replace(' ', '_')}.xlsx"

    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )

@app.route('/export-pdf')
def export_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Check authorization
    user_role = session.get('role')
    if user_role not in ['admin', 'operator']:
        flash('Anda tidak memiliki akses untuk export data', 'danger')
        return redirect(url_for('laporan'))

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER
    from io import BytesIO
    from flask import send_file

    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    if not periode_aktif:
        flash('Tidak ada periode aktif', 'warning')
        return redirect(url_for('laporan'))

    # Get data based on role
    current_user_id = session['user_id']
    is_admin = user_role == 'admin'

    if is_admin:
        users = User.query.filter_by(role='pegawai').all()
    else:  # operator
        current_user = User.query.get(current_user_id)
        users = User.query.filter_by(
            role='pegawai',
            unit_kerja=current_user.unit_kerja
        ).all()

    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#0066CC'),
        spaceAfter=30,
        alignment=TA_CENTER
    )

    # Title
    title = Paragraph(f"LAPORAN PENILAIAN KINERJA 360°<br/>{periode_aktif.nama_periode}", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))

    # Table data
    data = [['No', 'Nama Pegawai', 'Jabatan', 'Unit Kerja', 'Rata-rata', 'Jumlah', 'Status']]

    for idx, user in enumerate(users, 1):
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user.id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        rata_rata = round(penilaian.rata_rata or 0, 2)
        jumlah = penilaian.jumlah or 0

        if jumlah >= 3:
            status = 'Lengkap'
        elif jumlah > 0:
            status = 'Parsial'
        else:
            status = 'Belum Ada'

        data.append([
            str(idx),
            user.nama,
            user.jabatan,
            user.unit_kerja,
            str(rata_rata),
            str(jumlah),
            status
        ])

    # Create table
    table = Table(data, colWidths=[0.5*inch, 2*inch, 1.8*inch, 1.8*inch, 1*inch, 1*inch, 1*inch])

    # Table style
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))

    elements.append(table)

    # Build PDF
    doc.build(elements)
    buffer.seek(0)

    filename = f"Laporan_Penilaian_{periode_aktif.nama_periode.replace(' ', '_')}.pdf"

    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )

@app.route('/export-individual-pdf/<int:user_id>')
def export_individual_pdf(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Authorization check
    current_user_id = session['user_id']
    user_role = session.get('role')
    is_admin = user_role == 'admin'
    is_operator = user_role == 'operator'

    # Pegawai hanya bisa export data dirinya sendiri
    if not is_admin and not is_operator and current_user_id != user_id:
        flash('Anda tidak memiliki akses ke data ini', 'danger')
        return redirect(url_for('laporan'))

    # Operator hanya bisa export data pegawai di unit kerjanya
    if is_operator:
        current_user = User.query.get(current_user_id)
        target_user = User.query.get_or_404(user_id)
        if target_user.unit_kerja != current_user.unit_kerja:
            flash('Anda tidak memiliki akses ke data ini', 'danger')
            return redirect(url_for('laporan'))

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from io import BytesIO
    from flask import send_file

    periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
    if not periode_aktif:
        flash('Tidak ada periode aktif', 'warning')
        return redirect(url_for('laporan'))

    user = User.query.get_or_404(user_id)

    # Get penilaian data
    kriteria_list = KriteriaPenilaian.query.all()
    breakdown_kriteria = []

    for kriteria in kriteria_list:
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.kriteria_id == kriteria.id,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        if penilaian.jumlah > 0:
            breakdown_kriteria.append({
                'nama_kriteria': kriteria.nama_kriteria,
                'kategori': kriteria.kategori,
                'rata_rata': round(penilaian.rata_rata or 0, 2),
                'jumlah': penilaian.jumlah
            })

    # Get breakdown per jenis penilai
    breakdown_penilai = []
    jenis_penilai_list = [
        ('atasan', 'Atasan'),
        ('rekan', 'Rekan'),
        ('bawahan', 'Bawahan'),
        ('diri_sendiri', 'Diri Sendiri')
    ]

    for jenis, label in jenis_penilai_list:
        penilaian = db.session.query(
            db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
            db.func.count(PenilaianKinerja.id).label('jumlah')
        ).filter(
            PenilaianKinerja.yang_dinilai_id == user_id,
            PenilaianKinerja.jenis_penilai == jenis,
            PenilaianKinerja.periode_id == periode_aktif.id
        ).first()

        if penilaian.jumlah > 0:
            breakdown_penilai.append({
                'jenis_penilai': label,
                'rata_rata': round(penilaian.rata_rata or 0, 2),
                'jumlah': penilaian.jumlah
            })

    # Get overall average
    overall = db.session.query(
        db.func.avg(PenilaianKinerja.nilai).label('rata_rata'),
        db.func.count(PenilaianKinerja.id).label('jumlah')
    ).filter(
        PenilaianKinerja.yang_dinilai_id == user_id,
        PenilaianKinerja.periode_id == periode_aktif.id
    ).first()

    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#0066CC'),
        spaceAfter=20,
        alignment=TA_CENTER
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#0066CC'),
        spaceAfter=10,
        spaceBefore=15
    )

    # Title
    title = Paragraph(f"LAPORAN PENILAIAN KINERJA 360°", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.1*inch))

    # Employee info
    info_data = [
        ['Nama', ':', user.nama],
        ['Jabatan', ':', user.jabatan],
        ['Unit Kerja', ':', user.unit_kerja],
        ['Periode', ':', periode_aktif.nama_periode],
    ]

    info_table = Table(info_data, colWidths=[1.5*inch, 0.3*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))

    # Summary
    summary_data = [
        ['Rata-rata Keseluruhan', 'Total Penilaian'],
        [str(round(overall.rata_rata or 0, 2)), str(overall.jumlah or 0)]
    ]

    summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTSIZE', (0, 1), (-1, 1), 14),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 1), (-1, 1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))

    # Breakdown per jenis penilai
    if breakdown_penilai:
        elements.append(Paragraph("Breakdown per Jenis Penilai", heading_style))

        penilai_data = [['Jenis Penilai', 'Rata-rata', 'Jumlah']]
        for item in breakdown_penilai:
            penilai_data.append([
                item['jenis_penilai'],
                str(item['rata_rata']),
                str(item['jumlah'])
            ])

        penilai_table = Table(penilai_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
        penilai_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(penilai_table)
        elements.append(Spacer(1, 0.2*inch))

    # Breakdown per kriteria
    if breakdown_kriteria:
        elements.append(Paragraph("Breakdown per Kriteria", heading_style))

        kriteria_data = [['Kriteria', 'Kategori', 'Rata-rata', 'Jumlah']]
        for item in breakdown_kriteria:
            kriteria_data.append([
                item['nama_kriteria'],
                item['kategori'].title(),
                str(item['rata_rata']),
                str(item['jumlah'])
            ])

        kriteria_table = Table(kriteria_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1*inch])
        kriteria_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(kriteria_table)

    # Build PDF
    doc.build(elements)
    buffer.seek(0)

    filename = f"Laporan_{user.nama.replace(' ', '_')}_{periode_aktif.nama_periode.replace(' ', '_')}.pdf"

    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )


# Admin Routes
@app.route('/kelola-pegawai')
def kelola_pegawai():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role')
    
    # Hanya admin dan operator yang bisa akses
    if user_role not in ['admin', 'operator']:
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    # Jika operator, hanya tampilkan pegawai di unit kerjanya
    if user_role == 'operator':
        current_user = User.query.get(session['user_id'])
        pegawai = User.query.filter_by(unit_kerja=current_user.unit_kerja).all()
        # Operator hanya bisa pilih atasan dari unit kerja yang sama
        atasan_list = User.query.filter_by(
            role='pegawai',
            unit_kerja=current_user.unit_kerja
        ).order_by(User.nama).all()
    else:
        # Admin bisa lihat semua
        pegawai = User.query.all()
        # Admin bisa pilih atasan dari semua unit kerja
        atasan_list = User.query.filter_by(role='pegawai').order_by(User.nama).all()
    
    unit_kerja_list = UnitKerja.query.filter_by(aktif=True).order_by(UnitKerja.nama_unit).all()
    jabatan_list = Jabatan.query.filter_by(aktif=True).order_by(Jabatan.nama_jabatan).all()
    
    return render_template('admin/kelola_pegawai.html', 
                         pegawai=pegawai,
                         unit_kerja_list=unit_kerja_list,
                         jabatan_list=jabatan_list,
                         atasan_list=atasan_list,
                         is_operator=(user_role == 'operator'))

@app.route('/kelola-periode')
def kelola_periode():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    periode = PeriodePenilaian.query.all()
    return render_template('admin/kelola_periode.html', periode=periode)

@app.route('/kelola-kriteria')
def kelola_kriteria():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    kriteria = KriteriaPenilaian.query.all()
    jabatan_list = Jabatan.query.filter_by(aktif=True).order_by(Jabatan.nama_jabatan).all()
    return render_template('admin/kelola_kriteria.html', kriteria=kriteria, jabatan_list=jabatan_list)

# CRUD Routes untuk Kriteria
@app.route('/add-kriteria', methods=['POST'])
def add_kriteria():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        nama_kriteria = request.form['nama_kriteria']
        kategori = request.form['kategori']
        bobot = float(request.form['bobot'])
        deskripsi = request.form.get('deskripsi', '')
        jabatan_id = request.form.get('jabatan_id', '')
        
        # Convert empty string to None for NULL in database
        if jabatan_id == '' or jabatan_id == 'semua':
            jabatan_id = None
        else:
            jabatan_id = int(jabatan_id)
        
        kriteria = KriteriaPenilaian(
            nama_kriteria=nama_kriteria,
            kategori=kategori,
            bobot=bobot,
            deskripsi=deskripsi,
            jabatan_id=jabatan_id
        )
        
        db.session.add(kriteria)
        db.session.commit()
        
        flash('Kriteria berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_kriteria'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_kriteria'))

@app.route('/edit-kriteria/<int:id>', methods=['POST'])
def edit_kriteria(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        kriteria = KriteriaPenilaian.query.get_or_404(id)
        
        kriteria.nama_kriteria = request.form['nama_kriteria']
        kriteria.kategori = request.form['kategori']
        kriteria.bobot = float(request.form['bobot'])
        kriteria.deskripsi = request.form.get('deskripsi', '')
        
        jabatan_id = request.form.get('jabatan_id', '')
        if jabatan_id == '' or jabatan_id == 'semua':
            kriteria.jabatan_id = None
        else:
            kriteria.jabatan_id = int(jabatan_id)
        
        db.session.commit()
        
        flash('Kriteria berhasil diupdate!', 'success')
        return redirect(url_for('kelola_kriteria'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_kriteria'))

@app.route('/delete-kriteria/<int:id>', methods=['POST'])
def delete_kriteria(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        kriteria = KriteriaPenilaian.query.get_or_404(id)
        
        # Cek apakah kriteria sudah digunakan dalam penilaian
        penilaian_count = PenilaianKinerja.query.filter_by(kriteria_id=id).count()
        if penilaian_count > 0:
            flash(f'Kriteria tidak dapat dihapus karena sudah digunakan dalam {penilaian_count} penilaian!', 'error')
            return redirect(url_for('kelola_kriteria'))
        
        db.session.delete(kriteria)
        db.session.commit()
        
        flash('Kriteria berhasil dihapus!', 'success')
        return redirect(url_for('kelola_kriteria'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_kriteria'))

@app.route('/get-kriteria/<int:id>')
def get_kriteria(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        kriteria = KriteriaPenilaian.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': {
                'id': kriteria.id,
                'nama_kriteria': kriteria.nama_kriteria,
                'kategori': kriteria.kategori,
                'bobot': kriteria.bobot,
                'deskripsi': kriteria.deskripsi or '',
                'jabatan_id': kriteria.jabatan_id or ''
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# CRUD Routes untuk Pegawai
@app.route('/add-pegawai', methods=['POST'])
def add_pegawai():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    user_role = session.get('role')
    
    # Hanya admin dan operator yang bisa akses
    if user_role not in ['admin', 'operator']:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        # Input validation
        valid, nama = validate_input(request.form, 'nama', min_length=3, max_length=100)
        if not valid:
            flash(nama, 'error')
            return redirect(url_for('kelola_pegawai'))
        
        valid, username = validate_input(request.form, 'username', min_length=3, max_length=50)
        if not valid:
            flash(username, 'error')
            return redirect(url_for('kelola_pegawai'))
        
        password = request.form.get('password', '')
        if not password:
            flash('Password tidak boleh kosong!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Password strength validation
        valid, message = validate_password_strength(password)
        if not valid:
            flash(message, 'error')
            return redirect(url_for('kelola_pegawai'))
        
        valid, unit_kerja = validate_input(request.form, 'unit_kerja', min_length=2, max_length=100)
        if not valid:
            flash(unit_kerja, 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Validasi untuk Operator: unit kerja harus sama dengan unit kerja operator
        if user_role == 'operator':
            current_user = User.query.get(session['user_id'])
            if unit_kerja != current_user.unit_kerja:
                flash('Operator hanya bisa menambah pegawai di unit kerja sendiri!', 'error')
                return redirect(url_for('kelola_pegawai'))
        
        valid, jabatan = validate_input(request.form, 'jabatan', min_length=2, max_length=100)
        if not valid:
            flash(jabatan, 'error')
            return redirect(url_for('kelola_pegawai'))
        
        role = request.form.get('role', 'pegawai')
        if role not in ['admin', 'operator', 'pegawai']:
            flash('Role tidak valid!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Get atasan_id (optional)
        atasan_id = request.form.get('atasan_id', '')
        if atasan_id == '' or atasan_id == 'none':
            atasan_id = None
        else:
            atasan_id = int(atasan_id)
            
            # Validasi untuk Operator: atasan harus dari unit kerja yang sama
            if user_role == 'operator':
                atasan = User.query.get(atasan_id)
                current_user = User.query.get(session['user_id'])
                if atasan and atasan.unit_kerja != current_user.unit_kerja:
                    flash('Operator hanya bisa set atasan dari unit kerja yang sama!', 'error')
                    return redirect(url_for('kelola_pegawai'))
        
        # Cek username sudah ada atau belum
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username sudah digunakan!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Sanitize inputs
        nama = sanitize_html(nama)
        username = sanitize_html(username)
        unit_kerja = sanitize_html(unit_kerja)
        jabatan = sanitize_html(jabatan)
        
        # Get field baru (opsional)
        nip = request.form.get('nip', '').strip() or None
        tempat_lahir = request.form.get('tempat_lahir', '').strip() or None
        tgl_lahir_str = request.form.get('tgl_lahir', '').strip()
        tgl_lahir = datetime.strptime(tgl_lahir_str, '%Y-%m-%d').date() if tgl_lahir_str else None
        jenis_kelamin = request.form.get('jenis_kelamin', '').strip() or None
        alamat = request.form.get('alamat', '').strip() or None
        email = request.form.get('email', '').strip() or None
        no_handphone = request.form.get('no_handphone', '').strip() or None
        instansi_induk = request.form.get('instansi_induk', '').strip() or None
        status_kepegawaian = request.form.get('status_kepegawaian', '').strip() or None
        pendidikan = request.form.get('pendidikan', '').strip() or None
        pangkat_lama = request.form.get('pangkat_lama', '').strip() or None
        golongan_lama = request.form.get('golongan_lama', '').strip() or None
        tmt_lama_str = request.form.get('tmt_lama', '').strip()
        tmt_lama = datetime.strptime(tmt_lama_str, '%Y-%m-%d').date() if tmt_lama_str else None
        masa_kerja_gol = request.form.get('masa_kerja_gol', '').strip() or None
        gaji_pokok_str = request.form.get('gaji_pokok', '').strip()
        gaji_pokok = float(gaji_pokok_str) if gaji_pokok_str else None
        
        # Cek NIP jika diisi (harus unique)
        if nip:
            existing_nip = User.query.filter_by(nip=nip).first()
            if existing_nip:
                flash('NIP sudah digunakan!', 'error')
                return redirect(url_for('kelola_pegawai'))
        
        user = User(
            # Data wajib
            nama=nama,
            username=username,
            password_hash=generate_password_hash(password),
            unit_kerja=unit_kerja,
            jabatan=jabatan,
            role=role,
            atasan_id=atasan_id,
            # Data identitas
            nip=nip,
            tempat_lahir=tempat_lahir,
            tgl_lahir=tgl_lahir,
            jenis_kelamin=jenis_kelamin,
            # Data kontak
            alamat=alamat,
            email=email,
            no_handphone=no_handphone,
            # Data organisasi
            instansi_induk=instansi_induk,
            # Data kepegawaian
            status_kepegawaian=status_kepegawaian,
            pendidikan=pendidikan,
            pangkat_lama=pangkat_lama,
            golongan_lama=golongan_lama,
            tmt_lama=tmt_lama,
            masa_kerja_gol=masa_kerja_gol,
            gaji_pokok=gaji_pokok
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Pegawai berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_pegawai'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_pegawai'))

@app.route('/delete-pegawai/<int:id>', methods=['POST'])
def delete_pegawai(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        user = User.query.get_or_404(id)
        
        # Jangan hapus admin
        if user.role == 'admin':
            flash('Admin tidak dapat dihapus!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Cek apakah user sudah terlibat dalam penilaian
        penilaian_count = PenilaianKinerja.query.filter(
            (PenilaianKinerja.yang_dinilai_id == id) | 
            (PenilaianKinerja.penilai_id == id)
        ).count()
        
        if penilaian_count > 0:
            flash(f'Pegawai tidak dapat dihapus karena sudah terlibat dalam {penilaian_count} penilaian!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        db.session.delete(user)
        db.session.commit()
        
        flash('Pegawai berhasil dihapus!', 'success')
        return redirect(url_for('kelola_pegawai'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_pegawai'))

@app.route('/get-pegawai/<int:id>')
def get_pegawai(id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    user_role = session.get('role')
    
    # Hanya admin dan operator yang bisa akses
    if user_role not in ['admin', 'operator']:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})

    try:
        user = User.query.get_or_404(id)
        
        # Jika operator, validasi bahwa pegawai ada di unit kerjanya
        if user_role == 'operator':
            current_user = User.query.get(session['user_id'])
            if user.unit_kerja != current_user.unit_kerja:
                return jsonify({'success': False, 'message': 'Akses ditolak!'})
        
        return jsonify({
            'success': True,
            'data': {
                'id': user.id,
                # Data identitas
                'nip': user.nip or '',
                'nama': user.nama,
                'tempat_lahir': user.tempat_lahir or '',
                'tgl_lahir': user.tgl_lahir.strftime('%Y-%m-%d') if user.tgl_lahir else '',
                'jenis_kelamin': user.jenis_kelamin or '',
                # Data kontak
                'alamat': user.alamat or '',
                'email': user.email or '',
                'no_handphone': user.no_handphone or '',
                # Data login
                'username': user.username,
                'role': user.role,
                # Data organisasi
                'unit_kerja': user.unit_kerja,
                'jabatan': user.jabatan,
                'atasan_id': user.atasan_id if user.atasan_id else '',
                'instansi_induk': user.instansi_induk or '',
                # Data kepegawaian
                'status_kepegawaian': user.status_kepegawaian or '',
                'pendidikan': user.pendidikan or '',
                'pangkat_lama': user.pangkat_lama or '',
                'golongan_lama': user.golongan_lama or '',
                'tmt_lama': user.tmt_lama.strftime('%Y-%m-%d') if user.tmt_lama else '',
                'masa_kerja_gol': user.masa_kerja_gol or '',
                'gaji_pokok': float(user.gaji_pokok) if user.gaji_pokok else ''
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/update-pegawai/<int:id>', methods=['POST'])
def update_pegawai(id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    user_role = session.get('role')
    
    # Hanya admin dan operator yang bisa akses
    if user_role not in ['admin', 'operator']:
        return jsonify({'success': False, 'message': 'Akses ditolak!'})

    try:
        user = User.query.get_or_404(id)
        
        # Jika operator, validasi bahwa pegawai ada di unit kerjanya
        if user_role == 'operator':
            current_user = User.query.get(session['user_id'])
            if user.unit_kerja != current_user.unit_kerja:
                flash('Anda hanya bisa mengelola pegawai di unit kerja Anda!', 'error')
                return redirect(url_for('kelola_pegawai'))

        nama = request.form['nama']
        username = request.form['username']
        unit_kerja = request.form['unit_kerja']
        jabatan = request.form['jabatan']
        role = request.form['role']
        password = request.form.get('password', '')
        
        # Get atasan_id (optional)
        atasan_id = request.form.get('atasan_id', '')
        if atasan_id == '' or atasan_id == 'none':
            atasan_id = None
        else:
            atasan_id = int(atasan_id)
            
            # Validasi: tidak bisa set diri sendiri sebagai atasan
            if atasan_id == id:
                flash('Pegawai tidak bisa menjadi atasan diri sendiri!', 'error')
                return redirect(url_for('kelola_pegawai'))
            
            # Validasi untuk Operator: atasan harus dari unit kerja yang sama
            if user_role == 'operator':
                atasan = User.query.get(atasan_id)
                current_user = User.query.get(session['user_id'])
                if atasan and atasan.unit_kerja != current_user.unit_kerja:
                    flash('Operator hanya bisa set atasan dari unit kerja yang sama!', 'error')
                    return redirect(url_for('kelola_pegawai'))

        # Cek username sudah ada atau belum (kecuali username sendiri)
        existing_user = User.query.filter(User.username == username, User.id != id).first()
        if existing_user:
            flash('Username sudah digunakan!', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Get field baru (opsional)
        nip = request.form.get('nip', '').strip() or None
        tempat_lahir = request.form.get('tempat_lahir', '').strip() or None
        tgl_lahir_str = request.form.get('tgl_lahir', '').strip()
        tgl_lahir = datetime.strptime(tgl_lahir_str, '%Y-%m-%d').date() if tgl_lahir_str else None
        jenis_kelamin = request.form.get('jenis_kelamin', '').strip() or None
        alamat = request.form.get('alamat', '').strip() or None
        email = request.form.get('email', '').strip() or None
        no_handphone = request.form.get('no_handphone', '').strip() or None
        instansi_induk = request.form.get('instansi_induk', '').strip() or None
        status_kepegawaian = request.form.get('status_kepegawaian', '').strip() or None
        pendidikan = request.form.get('pendidikan', '').strip() or None
        pangkat_lama = request.form.get('pangkat_lama', '').strip() or None
        golongan_lama = request.form.get('golongan_lama', '').strip() or None
        tmt_lama_str = request.form.get('tmt_lama', '').strip()
        tmt_lama = datetime.strptime(tmt_lama_str, '%Y-%m-%d').date() if tmt_lama_str else None
        masa_kerja_gol = request.form.get('masa_kerja_gol', '').strip() or None
        gaji_pokok_str = request.form.get('gaji_pokok', '').strip()
        gaji_pokok = float(gaji_pokok_str) if gaji_pokok_str else None
        
        # Cek NIP jika diisi dan berubah (harus unique)
        if nip and nip != user.nip:
            existing_nip = User.query.filter(User.nip == nip, User.id != id).first()
            if existing_nip:
                flash('NIP sudah digunakan!', 'error')
                return redirect(url_for('kelola_pegawai'))

        # Update data wajib
        user.nama = nama
        user.username = username
        user.unit_kerja = unit_kerja
        user.jabatan = jabatan
        user.role = role
        user.atasan_id = atasan_id
        
        # Update data identitas
        user.nip = nip
        user.tempat_lahir = tempat_lahir
        user.tgl_lahir = tgl_lahir
        user.jenis_kelamin = jenis_kelamin
        
        # Update data kontak
        user.alamat = alamat
        user.email = email
        user.no_handphone = no_handphone
        
        # Update data organisasi
        user.instansi_induk = instansi_induk
        
        # Update data kepegawaian
        user.status_kepegawaian = status_kepegawaian
        user.pendidikan = pendidikan
        user.pangkat_lama = pangkat_lama
        user.golongan_lama = golongan_lama
        user.tmt_lama = tmt_lama
        user.masa_kerja_gol = masa_kerja_gol
        user.gaji_pokok = gaji_pokok

        # Update password jika diisi
        if password:
            user.password_hash = generate_password_hash(password)

        db.session.commit()

        flash('Data pegawai berhasil diupdate!', 'success')
        return redirect(url_for('kelola_pegawai'))

    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_pegawai'))


# CRUD Routes untuk Unit Kerja
@app.route('/kelola-unit-kerja')
def kelola_unit_kerja():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    unit_kerja_list = UnitKerja.query.order_by(UnitKerja.nama_unit).all()
    return render_template('admin/kelola_unit_kerja.html', unit_kerja_list=unit_kerja_list)

@app.route('/add-unit-kerja', methods=['POST'])
def add_unit_kerja():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        nama_unit = request.form['nama_unit']
        kode_unit = request.form.get('kode_unit', '')
        
        # Cek apakah unit kerja sudah ada
        existing = UnitKerja.query.filter_by(nama_unit=nama_unit).first()
        if existing:
            flash('Unit kerja sudah ada!', 'error')
            return redirect(url_for('kelola_unit_kerja'))
        
        unit_kerja = UnitKerja(nama_unit=nama_unit, kode_unit=kode_unit)
        db.session.add(unit_kerja)
        db.session.commit()
        
        flash('Unit kerja berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_unit_kerja'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_unit_kerja'))

@app.route('/get-unit-kerja/<int:id>')
def get_unit_kerja(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        unit_kerja = UnitKerja.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': {
                'id': unit_kerja.id,
                'nama_unit': unit_kerja.nama_unit,
                'kode_unit': unit_kerja.kode_unit or '',
                'aktif': unit_kerja.aktif
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/update-unit-kerja/<int:id>', methods=['POST'])
def update_unit_kerja(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        unit_kerja = UnitKerja.query.get_or_404(id)
        nama_unit = request.form['nama_unit']
        kode_unit = request.form.get('kode_unit', '')
        aktif = request.form.get('aktif') == 'true'
        
        # Cek apakah nama unit sudah ada (kecuali unit sendiri)
        existing = UnitKerja.query.filter(UnitKerja.nama_unit == nama_unit, UnitKerja.id != id).first()
        if existing:
            flash('Unit kerja sudah ada!', 'error')
            return redirect(url_for('kelola_unit_kerja'))
        
        unit_kerja.nama_unit = nama_unit
        unit_kerja.kode_unit = kode_unit
        unit_kerja.aktif = aktif
        
        db.session.commit()
        
        flash('Unit kerja berhasil diupdate!', 'success')
        return redirect(url_for('kelola_unit_kerja'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_unit_kerja'))

@app.route('/delete-unit-kerja/<int:id>', methods=['POST'])
def delete_unit_kerja(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        unit_kerja = UnitKerja.query.get_or_404(id)
        
        # Cek apakah unit kerja masih digunakan
        user_count = User.query.filter_by(unit_kerja=unit_kerja.nama_unit).count()
        if user_count > 0:
            flash(f'Unit kerja tidak dapat dihapus karena masih digunakan oleh {user_count} pegawai!', 'error')
            return redirect(url_for('kelola_unit_kerja'))
        
        db.session.delete(unit_kerja)
        db.session.commit()
        
        flash('Unit kerja berhasil dihapus!', 'success')
        return redirect(url_for('kelola_unit_kerja'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_unit_kerja'))

# CRUD Routes untuk Jabatan
@app.route('/kelola-jabatan')
def kelola_jabatan():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    jabatan_list = Jabatan.query.order_by(Jabatan.nama_jabatan).all()
    return render_template('admin/kelola_jabatan.html', jabatan_list=jabatan_list)

@app.route('/add-jabatan', methods=['POST'])
def add_jabatan():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        nama_jabatan = request.form['nama_jabatan']
        level = request.form.get('level', '')
        
        # Cek apakah jabatan sudah ada
        existing = Jabatan.query.filter_by(nama_jabatan=nama_jabatan).first()
        if existing:
            flash('Jabatan sudah ada!', 'error')
            return redirect(url_for('kelola_jabatan'))
        
        jabatan = Jabatan(nama_jabatan=nama_jabatan, level=level)
        db.session.add(jabatan)
        db.session.commit()
        
        flash('Jabatan berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_jabatan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_jabatan'))

@app.route('/get-jabatan/<int:id>')
def get_jabatan(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        jabatan = Jabatan.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': {
                'id': jabatan.id,
                'nama_jabatan': jabatan.nama_jabatan,
                'level': jabatan.level or '',
                'aktif': jabatan.aktif
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/update-jabatan/<int:id>', methods=['POST'])
def update_jabatan(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        jabatan = Jabatan.query.get_or_404(id)
        nama_jabatan = request.form['nama_jabatan']
        level = request.form.get('level', '')
        aktif = request.form.get('aktif') == 'true'
        
        # Cek apakah nama jabatan sudah ada (kecuali jabatan sendiri)
        existing = Jabatan.query.filter(Jabatan.nama_jabatan == nama_jabatan, Jabatan.id != id).first()
        if existing:
            flash('Jabatan sudah ada!', 'error')
            return redirect(url_for('kelola_jabatan'))
        
        jabatan.nama_jabatan = nama_jabatan
        jabatan.level = level
        jabatan.aktif = aktif
        
        db.session.commit()
        
        flash('Jabatan berhasil diupdate!', 'success')
        return redirect(url_for('kelola_jabatan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_jabatan'))

@app.route('/delete-jabatan/<int:id>', methods=['POST'])
def delete_jabatan(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        jabatan = Jabatan.query.get_or_404(id)
        
        # Cek apakah jabatan masih digunakan
        user_count = User.query.filter_by(jabatan=jabatan.nama_jabatan).count()
        if user_count > 0:
            flash(f'Jabatan tidak dapat dihapus karena masih digunakan oleh {user_count} pegawai!', 'error')
            return redirect(url_for('kelola_jabatan'))
        
        db.session.delete(jabatan)
        db.session.commit()
        
        flash('Jabatan berhasil dihapus!', 'success')
        return redirect(url_for('kelola_jabatan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_jabatan'))


# CRUD Routes untuk Periode
@app.route('/add-periode', methods=['POST'])
def add_periode():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        from datetime import datetime
        
        nama_periode = request.form['nama_periode']
        tahun = int(request.form['tahun'])
        tanggal_mulai = datetime.strptime(request.form['tanggal_mulai'], '%Y-%m-%d').date()
        tanggal_selesai = datetime.strptime(request.form['tanggal_selesai'], '%Y-%m-%d').date()
        
        if tanggal_mulai >= tanggal_selesai:
            flash('Tanggal mulai harus lebih kecil dari tanggal selesai!', 'error')
            return redirect(url_for('kelola_periode'))
        
        periode = PeriodePenilaian(
            nama_periode=nama_periode,
            tahun=tahun,
            tanggal_mulai=tanggal_mulai,
            tanggal_selesai=tanggal_selesai,
            status='aktif'
        )
        
        db.session.add(periode)
        db.session.commit()
        
        flash('Periode berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_periode'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_periode'))

@app.route('/toggle-periode/<int:id>', methods=['POST'])
def toggle_periode(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        periode = PeriodePenilaian.query.get_or_404(id)
        
        if periode.status == 'aktif':
            periode.status = 'selesai'
            flash('Periode berhasil ditutup!', 'success')
        else:
            # Tutup semua periode aktif lainnya
            PeriodePenilaian.query.filter_by(status='aktif').update({'status': 'selesai'})
            periode.status = 'aktif'
            flash('Periode berhasil diaktifkan!', 'success')
        
        db.session.commit()
        return redirect(url_for('kelola_periode'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_periode'))

@app.route('/edit-periode/<int:id>', methods=['POST'])
def edit_periode(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        periode = PeriodePenilaian.query.get_or_404(id)
        
        periode.nama_periode = request.form['nama_periode']
        periode.tahun = int(request.form['tahun'])
        periode.tanggal_mulai = datetime.strptime(request.form['tanggal_mulai'], '%Y-%m-%d').date()
        periode.tanggal_selesai = datetime.strptime(request.form['tanggal_selesai'], '%Y-%m-%d').date()
        
        if periode.tanggal_mulai >= periode.tanggal_selesai:
            flash('Tanggal mulai harus lebih kecil dari tanggal selesai!', 'error')
            return redirect(url_for('kelola_periode'))
        
        db.session.commit()
        
        flash('Periode berhasil diupdate!', 'success')
        return redirect(url_for('kelola_periode'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_periode'))

@app.route('/get-periode/<int:id>')
def get_periode(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        periode = PeriodePenilaian.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': {
                'id': periode.id,
                'nama_periode': periode.nama_periode,
                'tahun': periode.tahun,
                'tanggal_mulai': periode.tanggal_mulai.strftime('%Y-%m-%d'),
                'tanggal_selesai': periode.tanggal_selesai.strftime('%Y-%m-%d'),
                'status': periode.status
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/delete-periode/<int:id>', methods=['POST'])
def delete_periode(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        periode = PeriodePenilaian.query.get_or_404(id)
        
        # Cek apakah periode sudah digunakan dalam penilaian
        penilaian_count = PenilaianKinerja.query.filter_by(periode_id=id).count()
        if penilaian_count > 0:
            flash(f'Periode tidak dapat dihapus karena sudah digunakan dalam {penilaian_count} penilaian!', 'error')
            return redirect(url_for('kelola_periode'))
        
        db.session.delete(periode)
        db.session.commit()
        
        flash('Periode berhasil dihapus!', 'success')
        return redirect(url_for('kelola_periode'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_periode'))

# Backup & Restore Routes
@app.route('/backup-restore')
def backup_restore():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    # Get list of SQLite backups
    sqlite_backups = []
    mysql_backups = []
    
    if os.path.exists(app.config['BACKUP_FOLDER']):
        for filename in os.listdir(app.config['BACKUP_FOLDER']):
            filepath = os.path.join(app.config['BACKUP_FOLDER'], filename)
            file_stat = os.stat(filepath)
            backup_info = {
                'filename': filename,
                'size': round(file_stat.st_size / 1024, 2),  # KB
                'created': datetime.fromtimestamp(file_stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
            }
            
            if filename.endswith('.db'):
                sqlite_backups.append(backup_info)
            elif filename.endswith('.sql'):
                mysql_backups.append(backup_info)
    
    # Sort by created date (newest first)
    sqlite_backups.sort(key=lambda x: x['created'], reverse=True)
    mysql_backups.sort(key=lambda x: x['created'], reverse=True)
    
    # Detect database type
    db_uri = app.config['SQLALCHEMY_DATABASE_URI']
    db_type = 'mysql' if 'mysql' in db_uri else 'sqlite'
    
    # Debug logging
    print(f"[DEBUG] DB URI: {db_uri}")
    print(f"[DEBUG] DB Type: {db_type}")
    print(f"[DEBUG] SQLite backups: {len(sqlite_backups)}")
    print(f"[DEBUG] MySQL backups: {len(mysql_backups)}")
    
    return render_template('admin/backup_restore.html', 
                         sqlite_backups=sqlite_backups,
                         mysql_backups=mysql_backups,
                         db_type=db_type)

@app.route('/create-backup', methods=['POST'])
def create_backup():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'backup_{timestamp}.db'
        backup_path = os.path.join(app.config['BACKUP_FOLDER'], backup_filename)
        
        # Copy database file
        db_path = os.path.join('instance', 'penilaian_360.db')
        shutil.copy2(db_path, backup_path)
        
        flash(f'Backup berhasil dibuat: {backup_filename}', 'success')
        return redirect(url_for('backup_restore'))
        
    except Exception as e:
        flash(f'Error saat membuat backup: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

@app.route('/download-backup/<filename>')
def download_backup(filename):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        # Security: prevent directory traversal
        filename = secure_filename(filename)
        backup_path = os.path.join(app.config['BACKUP_FOLDER'], filename)
        
        if not os.path.exists(backup_path):
            flash('File backup tidak ditemukan!', 'error')
            return redirect(url_for('backup_restore'))
        
        return send_file(backup_path, as_attachment=True, download_name=filename)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

@app.route('/restore-backup', methods=['POST'])
def restore_backup():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        if 'backup_file' not in request.files:
            flash('Tidak ada file yang dipilih!', 'error')
            return redirect(url_for('backup_restore'))
        
        file = request.files['backup_file']
        
        if file.filename == '':
            flash('Tidak ada file yang dipilih!', 'error')
            return redirect(url_for('backup_restore'))
        
        if not file.filename.endswith('.db'):
            flash('File harus berformat .db!', 'error')
            return redirect(url_for('backup_restore'))
        
        # Create backup of current database before restore
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        auto_backup_filename = f'auto_backup_before_restore_{timestamp}.db'
        auto_backup_path = os.path.join(app.config['BACKUP_FOLDER'], auto_backup_filename)
        db_path = os.path.join('instance', 'penilaian_360.db')
        shutil.copy2(db_path, auto_backup_path)
        
        # Save uploaded file temporarily
        temp_path = os.path.join(app.config['BACKUP_FOLDER'], 'temp_restore.db')
        file.save(temp_path)
        
        # Replace current database with uploaded file
        shutil.copy2(temp_path, db_path)
        os.remove(temp_path)
        
        flash(f'Database berhasil di-restore! Backup otomatis dibuat: {auto_backup_filename}', 'success')
        return redirect(url_for('backup_restore'))
        
    except Exception as e:
        flash(f'Error saat restore: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

@app.route('/delete-backup/<filename>', methods=['POST'])
def delete_backup(filename):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        # Security: prevent directory traversal
        filename = secure_filename(filename)
        backup_path = os.path.join(app.config['BACKUP_FOLDER'], filename)
        
        if not os.path.exists(backup_path):
            flash('File backup tidak ditemukan!', 'error')
            return redirect(url_for('backup_restore'))
        
        os.remove(backup_path)
        flash(f'Backup {filename} berhasil dihapus!', 'success')
        return redirect(url_for('backup_restore'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

# MySQL Backup Routes
@app.route('/create-mysql-backup', methods=['POST'])
def create_mysql_backup():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        import pymysql
        
        # Parse database URI
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        if 'mysql' not in db_uri:
            flash('Database saat ini bukan MySQL!', 'error')
            return redirect(url_for('backup_restore'))
        
        # Extract connection info from URI
        # Format: mysql+pymysql://user:password@host:port/database
        import re
        match = re.match(r'mysql\+pymysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', db_uri)
        if not match:
            flash('Format database URI tidak valid!', 'error')
            return redirect(url_for('backup_restore'))
        
        user, password, host, port, database = match.groups()
        port = int(port)
        
        # Generate backup filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'mysql_backup_{timestamp}.sql'
        backup_path = os.path.join(app.config['BACKUP_FOLDER'], backup_filename)
        
        # Connect to MySQL
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        
        # Create backup file
        with open(backup_path, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"-- MySQL Backup\n")
            f.write(f"-- Database: {database}\n")
            f.write(f"-- Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"SET FOREIGN_KEY_CHECKS=0;\n")
            f.write(f"SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';\n\n")
            
            # Backup each table
            for table in tables:
                # Get CREATE TABLE statement
                cursor.execute(f"SHOW CREATE TABLE `{table}`")
                create_table = cursor.fetchone()[1]
                
                f.write(f"\n-- Table: {table}\n")
                f.write(f"DROP TABLE IF EXISTS `{table}`;\n")
                f.write(f"{create_table};\n\n")
                
                # Get table data
                cursor.execute(f"SELECT * FROM `{table}`")
                rows = cursor.fetchall()
                
                if rows:
                    cursor.execute(f"DESCRIBE `{table}`")
                    columns = [col[0] for col in cursor.fetchall()]
                    column_names = ', '.join([f"`{col}`" for col in columns])
                    
                    f.write(f"INSERT INTO `{table}` ({column_names}) VALUES\n")
                    
                    for i, row in enumerate(rows):
                        values = []
                        for val in row:
                            if val is None:
                                values.append('NULL')
                            elif isinstance(val, (int, float)):
                                values.append(str(val))
                            elif isinstance(val, bool):
                                values.append('1' if val else '0')
                            else:
                                val_str = str(val).replace('\\', '\\\\').replace("'", "\\'")
                                values.append(f"'{val_str}'")
                        
                        values_str = ', '.join(values)
                        
                        if i < len(rows) - 1:
                            f.write(f"({values_str}),\n")
                        else:
                            f.write(f"({values_str});\n")
                    
                    f.write(f"\n")
            
            f.write(f"\nSET FOREIGN_KEY_CHECKS=1;\n")
        
        conn.close()
        
        flash(f'Backup MySQL berhasil dibuat: {backup_filename}', 'success')
        return redirect(url_for('backup_restore'))
        
    except Exception as e:
        flash(f'Error saat membuat backup MySQL: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

@app.route('/restore-mysql-backup/<filename>', methods=['POST'])
def restore_mysql_backup(filename):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        import pymysql
        
        # Parse database URI
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        if 'mysql' not in db_uri:
            flash('Database saat ini bukan MySQL!', 'error')
            return redirect(url_for('backup_restore'))
        
        # Extract connection info
        import re
        match = re.match(r'mysql\+pymysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', db_uri)
        if not match:
            flash('Format database URI tidak valid!', 'error')
            return redirect(url_for('backup_restore'))
        
        user, password, host, port, database = match.groups()
        port = int(port)
        
        # Security: prevent directory traversal
        filename = secure_filename(filename)
        backup_path = os.path.join(app.config['BACKUP_FOLDER'], filename)
        
        if not os.path.exists(backup_path):
            flash('File backup tidak ditemukan!', 'error')
            return redirect(url_for('backup_restore'))
        
        # Create backup before restore
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        pre_restore_backup = f'mysql_before_restore_{timestamp}.sql'
        
        # Connect to MySQL
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # Read backup file
        with open(backup_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Split and execute SQL statements
        statements = []
        current_statement = []
        
        for line in sql_content.split('\n'):
            line = line.strip()
            if not line or line.startswith('--'):
                continue
            
            current_statement.append(line)
            
            if line.endswith(';'):
                statement = ' '.join(current_statement)
                statements.append(statement)
                current_statement = []
        
        # Execute statements
        for statement in statements:
            try:
                cursor.execute(statement)
            except:
                pass  # Ignore errors for compatibility
        
        conn.commit()
        conn.close()
        
        flash(f'Database berhasil di-restore dari: {filename}', 'success')
        return redirect(url_for('backup_restore'))
        
    except Exception as e:
        flash(f'Error saat restore MySQL: {str(e)}', 'error')
        return redirect(url_for('backup_restore'))

# Panduan Route
@app.route('/panduan')
def panduan():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('panduan.html')

@app.route('/download-panduan-pdf')
def download_panduan_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        pdf_path = 'PANDUAN PENILAIAN KINERJA PEGAWAI YPPK.pdf'
        
        if not os.path.exists(pdf_path):
            flash('File panduan PDF tidak ditemukan!', 'error')
            return redirect(url_for('panduan'))
        
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='PANDUAN_PENILAIAN_KINERJA_PEGAWAI_YPPK.pdf'
        )
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('panduan'))

# Pengaturan Aplikasi Route (Admin Only)
@app.route('/pengaturan-aplikasi')
def pengaturan_aplikasi():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak!', 'error')
        return redirect(url_for('dashboard'))
    
    # Get current config values
    app_name = get_config('app_name', 'Si-Penja YPPK')
    app_full_name = get_config('app_full_name', 'Si-Penja YPPK - Sistem Penilaian Kinerja 360°')
    organization_name = get_config('organization_name', 'Yayasan Pendidikan dan Persekolahan Kristen')
    
    return render_template('admin/pengaturan_aplikasi.html',
                         app_name=app_name,
                         app_full_name=app_full_name,
                         organization_name=organization_name)

@app.route('/update-pengaturan-aplikasi', methods=['POST'])
def update_pengaturan_aplikasi():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        app_name = request.form['app_name']
        app_full_name = request.form['app_full_name']
        organization_name = request.form['organization_name']
        
        # Update config values
        set_config('app_name', app_name)
        set_config('app_full_name', app_full_name)
        set_config('organization_name', organization_name)
        
        flash('Pengaturan aplikasi berhasil diupdate!', 'success')
        return redirect(url_for('pengaturan_aplikasi'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('pengaturan_aplikasi'))

# Pengaturan Route
@app.route('/pengaturan')
def pengaturan():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    return render_template('pengaturan.html', user=user)

@app.route('/update-profil', methods=['POST'])
def update_profil():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        user = User.query.get(session['user_id'])
        
        user.nama = request.form['nama']
        
        db.session.commit()
        
        # Update session
        session['nama'] = user.nama
        
        flash('Profil berhasil diupdate!', 'success')
        return redirect(url_for('pengaturan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('pengaturan'))

@app.route('/update-password', methods=['POST'])
def update_password():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        user = User.query.get(session['user_id'])
        
        password_lama = request.form.get('password_lama', '')
        password_baru = request.form.get('password_baru', '')
        password_konfirmasi = request.form.get('password_konfirmasi', '')
        
        # Input validation
        if not password_lama or not password_baru or not password_konfirmasi:
            flash('Semua field password harus diisi!', 'error')
            return redirect(url_for('pengaturan'))
        
        # Cek password lama
        if not check_password_hash(user.password_hash, password_lama):
            flash('Password lama tidak sesuai!', 'error')
            return redirect(url_for('pengaturan'))
        
        # Cek password baru dan konfirmasi
        if password_baru != password_konfirmasi:
            flash('Password baru dan konfirmasi tidak sama!', 'error')
            return redirect(url_for('pengaturan'))
        
        # Password strength validation
        valid, message = validate_password_strength(password_baru)
        if not valid:
            flash(message, 'error')
            return redirect(url_for('pengaturan'))
        
        # Update password
        user.password_hash = generate_password_hash(password_baru)
        db.session.commit()
        
        flash('Password berhasil diubah!', 'success')
        return redirect(url_for('pengaturan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('pengaturan'))

# MFA Routes
@app.route('/force-setup-mfa')
def force_setup_mfa():
    """Force MFA setup before allowing login"""
    if 'mfa_setup_user_id' not in session:
        flash('Session expired. Silakan login kembali.', 'error')
        return redirect(url_for('login'))
    
    user_id = session.get('mfa_setup_user_id')
    user = User.query.get(user_id)
    
    if not user:
        session.pop('mfa_setup_user_id', None)
        session.pop('mfa_setup_username', None)
        flash('User tidak ditemukan.', 'error')
        return redirect(url_for('login'))
    
    if user.mfa_enabled:
        # MFA already enabled, redirect to login
        session.pop('mfa_setup_user_id', None)
        session.pop('mfa_setup_username', None)
        flash('MFA sudah aktif. Silakan login.', 'info')
        return redirect(url_for('login'))
    
    # Generate new secret
    secret = generate_mfa_secret()
    
    # Store in session temporarily
    session['mfa_setup_secret'] = secret
    
    # Generate QR code URI
    totp_uri = get_totp_uri(user.username, secret)
    
    return render_template('force_setup_mfa.html', 
                         secret=secret, 
                         totp_uri=totp_uri,
                         username=user.username,
                         nama=user.nama)

@app.route('/verify-force-mfa-setup', methods=['POST'])
def verify_force_mfa_setup():
    """Verify and activate MFA during forced setup"""
    if 'mfa_setup_user_id' not in session or 'mfa_setup_secret' not in session:
        flash('Session expired. Silakan login kembali.', 'error')
        return redirect(url_for('login'))
    
    try:
        user_id = session.get('mfa_setup_user_id')
        user = User.query.get(user_id)
        secret = session.get('mfa_setup_secret')
        token = request.form.get('token', '').strip()
        
        if not token:
            flash('Kode verifikasi harus diisi!', 'error')
            return redirect(url_for('force_setup_mfa'))
        
        # Verify token
        if verify_totp_token(secret, token):
            # Save secret to user
            user.mfa_secret = secret
            user.mfa_enabled = True
            db.session.commit()
            
            # Clear setup session
            session.pop('mfa_setup_secret', None)
            session.pop('mfa_setup_user_id', None)
            session.pop('mfa_setup_username', None)
            
            flash('MFA berhasil diaktifkan! Silakan login dengan MFA.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Kode verifikasi salah! Pastikan waktu di perangkat Anda sudah benar.', 'error')
            return redirect(url_for('force_setup_mfa'))
            
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('force_setup_mfa'))

@app.route('/setup-mfa')
def setup_mfa():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.mfa_enabled:
        flash('MFA sudah diaktifkan!', 'info')
        return redirect(url_for('pengaturan'))
    
    # Generate new secret
    secret = generate_mfa_secret()
    
    # Store in session temporarily
    session['mfa_setup_secret'] = secret
    
    # Generate QR code URI
    totp_uri = get_totp_uri(user.username, secret)
    
    return render_template('setup_mfa.html', 
                         secret=secret, 
                         totp_uri=totp_uri,
                         username=user.username)

@app.route('/mfa-qr-code')
def mfa_qr_code():
    # Support both regular setup and forced setup
    if 'user_id' in session and 'mfa_setup_secret' in session:
        # Regular setup (from pengaturan)
        user = User.query.get(session['user_id'])
        secret = session.get('mfa_setup_secret')
    elif 'mfa_setup_user_id' in session and 'mfa_setup_secret' in session:
        # Forced setup (before login)
        user = User.query.get(session['mfa_setup_user_id'])
        secret = session.get('mfa_setup_secret')
    else:
        # No valid session
        return redirect(url_for('login'))
    
    if not user or not secret:
        return redirect(url_for('login'))
    
    totp_uri = get_totp_uri(user.username, secret)
    qr_img = generate_qr_code(totp_uri)
    
    return send_file(qr_img, mimetype='image/png')

@app.route('/verify-mfa-setup', methods=['POST'])
def verify_mfa_setup():
    if 'user_id' not in session or 'mfa_setup_secret' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        user = User.query.get(session['user_id'])
        secret = session.get('mfa_setup_secret')
        token = request.form.get('token', '').strip()
        
        if not token:
            flash('Kode verifikasi harus diisi!', 'error')
            return redirect(url_for('setup_mfa'))
        
        # Verify token
        if verify_totp_token(secret, token):
            # Save secret to user
            user.mfa_secret = secret
            user.mfa_enabled = True
            db.session.commit()
            
            # Clear session
            session.pop('mfa_setup_secret', None)
            
            flash('MFA berhasil diaktifkan!', 'success')
            return redirect(url_for('pengaturan'))
        else:
            flash('Kode verifikasi salah! Pastikan waktu di perangkat Anda sudah benar.', 'error')
            return redirect(url_for('setup_mfa'))
            
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('setup_mfa'))

@app.route('/disable-mfa', methods=['POST'])
def disable_mfa():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        user = User.query.get(session['user_id'])
        password = request.form.get('password', '')
        token = request.form.get('token', '').strip()
        
        # Verify password
        if not check_password_hash(user.password_hash, password):
            flash('Password salah!', 'error')
            return redirect(url_for('pengaturan'))
        
        # Verify MFA token
        if not verify_totp_token(user.mfa_secret, token):
            flash('Kode MFA salah!', 'error')
            return redirect(url_for('pengaturan'))
        
        # Disable MFA
        user.mfa_enabled = False
        user.mfa_secret = None
        db.session.commit()
        
        flash('MFA berhasil dinonaktifkan!', 'success')
        return redirect(url_for('pengaturan'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('pengaturan'))

@app.route('/admin/reset-mfa/<int:user_id>', methods=['POST'])
def admin_reset_mfa(user_id):
    """Admin route to reset MFA for a user"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Akses ditolak!'})
    
    try:
        user = User.query.get_or_404(user_id)
        
        # Don't allow resetting admin's own MFA through this route
        if user.id == session['user_id']:
            flash('Anda tidak dapat mereset MFA Anda sendiri melalui menu ini. Gunakan menu Pengaturan.', 'error')
            return redirect(url_for('kelola_pegawai'))
        
        # Check if MFA is enabled
        if not user.mfa_enabled:
            flash(f'MFA untuk {user.nama} belum diaktifkan.', 'info')
            return redirect(url_for('kelola_pegawai'))
        
        # Reset MFA
        user.mfa_enabled = False
        user.mfa_secret = None
        db.session.commit()
        
        flash(f'MFA untuk {user.nama} berhasil direset! User harus setup MFA kembali saat login berikutnya.', 'success')
        return redirect(url_for('kelola_pegawai'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('kelola_pegawai'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Initialize default config values if not exists
        if not AppConfig.query.filter_by(key='app_name').first():
            set_config('app_name', 'Si-Penja YPPK')
        if not AppConfig.query.filter_by(key='app_full_name').first():
            set_config('app_full_name', 'Si-Penja YPPK - Sistem Penilaian Kinerja 360°')
        if not AppConfig.query.filter_by(key='organization_name').first():
            set_config('organization_name', 'Yayasan Pendidikan dan Persekolahan Kristen')
    
    # Use environment variable to control debug mode
    debug_mode = os.environ.get('FLASK_ENV', 'production') == 'development'
    
    if debug_mode:
        print("⚠️  WARNING: Running in DEBUG mode. Do not use in production!")
    else:
        print("✓ Running in PRODUCTION mode")
    
    app.run(debug=debug_mode, host='127.0.0.1', port=5001, threaded=True)