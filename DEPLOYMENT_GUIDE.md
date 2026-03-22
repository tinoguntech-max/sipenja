# Panduan Deployment Si-Penja YPPK

## Daftar Isi
1. [Persiapan](#persiapan)
2. [Deployment ke VPS/Cloud Server](#deployment-ke-vpscloud-server)
3. [Deployment ke Heroku](#deployment-ke-heroku)
4. [Deployment ke PythonAnywhere](#deployment-ke-pythonanywhere)
5. [Deployment ke Railway](#deployment-ke-railway)
6. [Konfigurasi SSL/HTTPS](#konfigurasi-sslhttps)
7. [Maintenance](#maintenance)

---

## Persiapan

### 1. Generate Secret Key Baru
```bash
python generate_secret_key.py
```
Copy secret key yang dihasilkan dan simpan untuk digunakan di environment variables.

### 2. Update requirements.txt
Pastikan semua dependencies sudah tercantum:
```bash
pip freeze > requirements.txt
```

### 3. Backup Database
```bash
# Backup database sebelum deployment
cp instance/penilaian_360.db instance/penilaian_360_backup.db
```

---

## Deployment ke VPS/Cloud Server

### Langkah 1: Setup Server
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python dan dependencies
sudo apt install python3 python3-pip python3-venv nginx -y

# Install supervisor untuk process management
sudo apt install supervisor -y
```

### Langkah 2: Upload Aplikasi
```bash
# Di server, buat direktori
sudo mkdir -p /var/www/yppk_penilaian_360
sudo chown $USER:$USER /var/www/yppk_penilaian_360

# Upload files menggunakan scp, rsync, atau git
# Contoh dengan rsync:
rsync -avz --exclude='instance/' --exclude='__pycache__/' \
  penilaian_kinerja_360/ user@server:/var/www/yppk_penilaian_360/
```

### Langkah 3: Setup Virtual Environment
```bash
cd /var/www/yppk_penilaian_360
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### Langkah 4: Konfigurasi Environment Variables
```bash
# Buat file .env
nano .env

# Isi dengan:
SECRET_KEY=your-generated-secret-key-here
FLASK_ENV=production
DATABASE_URL=sqlite:///instance/penilaian_360.db
```

### Langkah 5: Setup Database
```bash
# Buat direktori instance jika belum ada
mkdir -p instance

# Upload database atau inisialisasi baru
# Jika upload dari local:
scp instance/penilaian_360.db user@server:/var/www/yppk_penilaian_360/instance/

# Set permissions
chmod 664 instance/penilaian_360.db
```

### Langkah 6: Setup Systemd Service
```bash
# Copy file service
sudo cp systemd.service /etc/systemd/system/yppk_penilaian_360.service

# Edit file dan sesuaikan path
sudo nano /etc/systemd/system/yppk_penilaian_360.service

# Enable dan start service
sudo systemctl daemon-reload
sudo systemctl enable yppk_penilaian_360
sudo systemctl start yppk_penilaian_360
sudo systemctl status yppk_penilaian_360
```

### Langkah 7: Setup Nginx
```bash
# Copy konfigurasi nginx
sudo cp nginx.conf /etc/nginx/sites-available/yppk_penilaian_360

# Edit dan sesuaikan domain dan path
sudo nano /etc/nginx/sites-available/yppk_penilaian_360

# Enable site
sudo ln -s /etc/nginx/sites-available/yppk_penilaian_360 /etc/nginx/sites-enabled/

# Test konfigurasi
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx
```

### Langkah 8: Setup Firewall
```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
```

---

## Deployment ke Heroku

### Langkah 1: Install Heroku CLI
Download dari: https://devcenter.heroku.com/articles/heroku-cli

### Langkah 2: Login dan Create App
```bash
heroku login
heroku create nama-aplikasi-anda
```

### Langkah 3: Add Gunicorn ke requirements.txt
```bash
echo "gunicorn==21.2.0" >> requirements.txt
```

### Langkah 4: Set Environment Variables
```bash
heroku config:set SECRET_KEY="your-secret-key-here"
heroku config:set FLASK_ENV=production
```

### Langkah 5: Deploy
```bash
git init
git add .
git commit -m "Initial deployment"
git push heroku main
```

### Langkah 6: Upload Database (Optional)
```bash
# Install heroku-sqlite plugin
heroku plugins:install heroku-sqlite

# Upload database
heroku sqlite:push instance/penilaian_360.db DATABASE_URL
```

---

## Deployment ke PythonAnywhere

### Langkah 1: Buat Akun
Daftar di: https://www.pythonanywhere.com

### Langkah 2: Upload Files
- Gunakan fitur "Files" untuk upload folder aplikasi
- Atau clone dari Git repository

### Langkah 3: Setup Virtual Environment
```bash
# Di Bash console PythonAnywhere
mkvirtualenv --python=/usr/bin/python3.10 yppk_env
pip install -r requirements.txt
```

### Langkah 4: Konfigurasi Web App
1. Buka tab "Web"
2. Klik "Add a new web app"
3. Pilih "Manual configuration" dan Python 3.10
4. Set:
   - Source code: `/home/username/yppk_penilaian_360`
   - Working directory: `/home/username/yppk_penilaian_360`
   - Virtualenv: `/home/username/.virtualenvs/yppk_env`

### Langkah 5: Edit WSGI Configuration
```python
import sys
import os

path = '/home/username/yppk_penilaian_360'
if path not in sys.path:
    sys.path.append(path)

os.environ['SECRET_KEY'] = 'your-secret-key-here'
os.environ['FLASK_ENV'] = 'production'

from app import app as application
```

### Langkah 6: Reload Web App
Klik tombol "Reload" di tab Web.

---

## Deployment ke Railway

### Langkah 1: Buat Akun
Daftar di: https://railway.app

### Langkah 2: Install Railway CLI (Optional)
```bash
npm i -g @railway/cli
railway login
```

### Langkah 3: Deploy via GitHub
1. Push code ke GitHub repository
2. Di Railway dashboard, klik "New Project"
3. Pilih "Deploy from GitHub repo"
4. Pilih repository Anda

### Langkah 4: Set Environment Variables
Di Railway dashboard:
- Buka Settings > Variables
- Tambahkan:
  - `SECRET_KEY`: your-secret-key-here
  - `FLASK_ENV`: production
  - `PORT`: 5001

### Langkah 5: Deploy
Railway akan otomatis deploy aplikasi.

---

## Konfigurasi SSL/HTTPS

### Menggunakan Let's Encrypt (Gratis)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Generate certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal sudah dikonfigurasi otomatis
# Test renewal:
sudo certbot renew --dry-run
```

---

## Maintenance

### Monitoring Logs
```bash
# Systemd service logs
sudo journalctl -u yppk_penilaian_360 -f

# Nginx logs
sudo tail -f /var/log/nginx/yppk_penilaian_360_access.log
sudo tail -f /var/log/nginx/yppk_penilaian_360_error.log

# Application logs
tail -f logs/app.log
```

### Update Aplikasi
```bash
# Pull changes
cd /var/www/yppk_penilaian_360
git pull origin main

# Activate venv
source venv/bin/activate

# Update dependencies
pip install -r requirements.txt

# Restart service
sudo systemctl restart yppk_penilaian_360
```

### Backup Database
```bash
# Manual backup
cp instance/penilaian_360.db backups/backup_$(date +%Y%m%d_%H%M%S).db

# Automated backup (crontab)
crontab -e
# Tambahkan:
0 2 * * * cd /var/www/yppk_penilaian_360 && cp instance/penilaian_360.db backups/backup_$(date +\%Y\%m\%d_\%H\%M\%S).db
```

### Restore Database
```bash
# Stop service
sudo systemctl stop yppk_penilaian_360

# Restore
cp backups/backup_YYYYMMDD_HHMMSS.db instance/penilaian_360.db

# Start service
sudo systemctl start yppk_penilaian_360
```

---

## Troubleshooting

### Aplikasi tidak bisa diakses
```bash
# Check service status
sudo systemctl status yppk_penilaian_360

# Check nginx status
sudo systemctl status nginx

# Check logs
sudo journalctl -u yppk_penilaian_360 -n 50
```

### Database error
```bash
# Check permissions
ls -la instance/penilaian_360.db

# Fix permissions
chmod 664 instance/penilaian_360.db
chown www-data:www-data instance/penilaian_360.db
```

### Port sudah digunakan
```bash
# Check port usage
sudo lsof -i :5001

# Kill process
sudo kill -9 <PID>
```

---

## Keamanan Production

1. **Selalu gunakan HTTPS**
2. **Set SECRET_KEY yang kuat dan unik**
3. **Backup database secara berkala**
4. **Update dependencies secara rutin**
5. **Monitor logs untuk aktivitas mencurigakan**
6. **Gunakan firewall**
7. **Batasi akses SSH**
8. **Gunakan strong password untuk database**

---

## Support

Untuk bantuan lebih lanjut, hubungi administrator sistem atau developer aplikasi.
