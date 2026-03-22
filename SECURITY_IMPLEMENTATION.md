# Implementasi Perbaikan Keamanan

## Status: ✅ IMPLEMENTED

Tanggal: 22 Februari 2026

---

## Fitur Keamanan yang Telah Diimplementasikan

### 1. ✅ Session Timeout (8 Jam)

**Implementasi:**
- Session otomatis expire setelah 8 jam
- User harus login ulang setelah timeout
- Session lifetime configurable via environment variable

**Konfigurasi:**
```python
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)
session.permanent = True  # Set di login route
```

**Testing:**
1. Login ke aplikasi
2. Tunggu 8 jam (atau ubah config untuk testing)
3. Refresh page → harus redirect ke login

---

### 2. ✅ HTTPS Support & Secure Cookies

**Implementasi:**
- Support untuk HTTPS via environment variable
- Secure cookie flags (HttpOnly, SameSite)
- Security headers (X-Frame-Options, CSP, dll)

**Konfigurasi:**
```python
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = True  # Jika HTTPS enabled
```

**Security Headers:**
- X-Content-Type-Options: nosniff
- X-Frame-Options: SAMEORIGIN
- X-XSS-Protection: 1; mode=block
- Content-Security-Policy: Restrictive policy
- Strict-Transport-Security: HSTS (jika HTTPS)

**Setup HTTPS:**
1. Set `HTTPS_ENABLED=True` di .env
2. Configure nginx/Apache sebagai reverse proxy
3. Install SSL certificate (Let's Encrypt recommended)

**Contoh Nginx Config:**
```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

### 3. ✅ Server-Side Input Validation

**Implementasi:**
- Validasi panjang input (min/max length)
- Validasi required fields
- Sanitasi HTML untuk prevent XSS
- Type validation

**Functions:**
```python
validate_input(data, field_name, min_length, max_length, required)
sanitize_html(text)
validate_password_strength(password)
```

**Validasi di Routes:**
- ✅ add_pegawai: Validasi nama, username, password, unit kerja, jabatan
- ✅ update_password: Validasi password lama, baru, konfirmasi
- ✅ login: Validasi username dan password tidak kosong

**Password Strength Requirements:**
- Minimal 8 karakter
- Minimal 1 huruf besar (A-Z)
- Minimal 1 huruf kecil (a-z)
- Minimal 1 angka (0-9)

**Testing:**
1. Coba tambah pegawai dengan nama 1 karakter → ditolak
2. Coba password "12345678" → ditolak (no uppercase)
3. Coba password "Password1" → diterima ✓

---

### 4. ✅ Brute Force Protection

**Implementasi:**
- Login attempt tracking per username
- Account lockout setelah 5 failed attempts
- Lockout duration: 15 menit
- Counter sisa percobaan login

**Mekanisme:**
```python
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)

# Functions:
check_login_attempts(username)
record_failed_login(username)
reset_login_attempts(username)
```

**Flow:**
1. User login dengan password salah
2. System record failed attempt
3. Tampilkan sisa percobaan (4, 3, 2, 1)
4. Setelah 5x gagal → akun terkunci 15 menit
5. Setelah 15 menit → lockout expired, bisa coba lagi
6. Login sukses → reset counter

**Testing:**
1. Login dengan password salah 5x
2. Harus muncul pesan "Akun terkunci selama 15 menit"
3. Coba login lagi → ditolak
4. Tunggu 15 menit → bisa login lagi

**Catatan:**
- Tracking in-memory (reset saat restart app)
- Untuk production, consider Redis/database storage

---

## Environment Configuration

### File .env

Buat file `.env` di root folder:

```bash
# Generate secret key
python generate_secret_key.py

# Atau manual:
SECRET_KEY=your-generated-64-char-hex-string
FLASK_ENV=development
HTTPS_ENABLED=False
```

### Generate SECRET_KEY

**Option 1: Menggunakan script**
```bash
python generate_secret_key.py
```

**Option 2: Manual**
```python
import secrets
print(secrets.token_hex(32))
```

**Option 3: Command line**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## Debug Mode Control

**Development:**
```bash
FLASK_ENV=development  # Debug mode ON
```

**Production:**
```bash
FLASK_ENV=production  # Debug mode OFF
```

**Verifikasi:**
- Development: Console menampilkan "⚠️ WARNING: Running in DEBUG mode"
- Production: Console menampilkan "✓ Running in PRODUCTION mode"

---

## Security Checklist

### ✅ Implemented
- [x] Session timeout (8 hours)
- [x] Secure cookie flags
- [x] Security headers
- [x] HTTPS support
- [x] Server-side input validation
- [x] Password strength requirements
- [x] Brute force protection
- [x] HTML sanitization
- [x] Debug mode control
- [x] Environment-based configuration

### ⚠️ Recommended (Future)
- [ ] CSRF tokens (Flask-WTF)
- [ ] Rate limiting (Flask-Limiter)
- [ ] Audit logging
- [ ] Two-factor authentication
- [ ] Password reset via email
- [ ] Account activation
- [ ] IP whitelist/blacklist

---

## Testing Security Features

### Test 1: Session Timeout
```bash
# Set short timeout for testing
# In app.py: timedelta(minutes=1)
1. Login
2. Wait 1 minute
3. Refresh → should redirect to login
```

### Test 2: Password Strength
```bash
# Try weak passwords
1. "123456" → Rejected (too short)
2. "12345678" → Rejected (no uppercase)
3. "Password" → Rejected (no number)
4. "Password1" → Accepted ✓
```

### Test 3: Brute Force Protection
```bash
1. Login with wrong password 5 times
2. Should show "Akun terkunci selama 15 menit"
3. Try login again → Rejected
4. Wait 15 minutes → Can login again
```

### Test 4: Input Validation
```bash
# Try invalid inputs
1. Nama: "A" → Rejected (min 3 chars)
2. Username: "AB" → Rejected (min 3 chars)
3. Password: "Pass1" → Rejected (min 8 chars)
```

### Test 5: Security Headers
```bash
# Check headers in browser DevTools
curl -I http://localhost:5001/login

# Should see:
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
X-XSS-Protection: 1; mode=block
Content-Security-Policy: ...
```

---

## Deployment Guide

### Development Environment

```bash
# 1. Generate .env
python generate_secret_key.py

# 2. Set development mode
# .env:
FLASK_ENV=development
HTTPS_ENABLED=False

# 3. Run
python app.py
```

### Production Environment

```bash
# 1. Generate strong SECRET_KEY
python generate_secret_key.py

# 2. Configure .env
SECRET_KEY=<generated-key>
FLASK_ENV=production
HTTPS_ENABLED=True

# 3. Setup HTTPS (nginx + SSL)
# See nginx config example above

# 4. Run with production server
# Option A: Gunicorn
pip install gunicorn
gunicorn -w 4 -b 127.0.0.1:5001 app:app

# Option B: uWSGI
pip install uwsgi
uwsgi --http 127.0.0.1:5001 --wsgi-file app.py --callable app
```

---

## Troubleshooting

### Issue: Session tidak expire
**Solution:** 
- Pastikan `session.permanent = True` di login route
- Check `PERMANENT_SESSION_LIFETIME` config

### Issue: "Akun terkunci" tidak hilang setelah 15 menit
**Solution:**
- Tracking in-memory, reset saat restart app
- Untuk persistent, implement database/Redis storage

### Issue: Password strength validation terlalu ketat
**Solution:**
- Edit function `validate_password_strength()` di app.py
- Adjust requirements sesuai kebutuhan

### Issue: HTTPS redirect loop
**Solution:**
- Check nginx/Apache config
- Pastikan `X-Forwarded-Proto` header di-set

---

## Maintenance

### Weekly
- Review failed login attempts
- Check for suspicious activity
- Monitor session timeouts

### Monthly
- Rotate SECRET_KEY (optional)
- Review password policies
- Update dependencies

### Quarterly
- Full security audit
- Penetration testing
- Review access logs

---

## Contact

Untuk pertanyaan atau issue terkait keamanan:
- Security Team: security@yppk.org
- IT Admin: admin@yppk.org

---

## Changelog

### v1.1 (22 Feb 2026)
- ✅ Added session timeout (8 hours)
- ✅ Added HTTPS support
- ✅ Added server-side input validation
- ✅ Added brute force protection
- ✅ Added password strength requirements
- ✅ Added security headers
- ✅ Added HTML sanitization
- ✅ Added debug mode control
- ✅ Added environment configuration

### v1.0 (Initial)
- Basic authentication
- Password hashing
- Role-based access control
