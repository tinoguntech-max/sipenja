# Quick Commands Reference

## 🎮 Control Panel (Recommended)

```bash
menu.bat
```

---

## 🚀 Basic Commands

```bash
start.bat      # Start aplikasi
stop.bat       # Stop aplikasi
restart.bat    # Restart aplikasi
status.bat     # Check status
```

---

## 💾 Database Commands

```bash
python db_viewer.py                              # Interactive viewer
python quick_db_query.py "SELECT * FROM user"   # Quick query
python test_db_access.py                         # Test connection
```

---

## 🌐 URLs

```
Application:  http://localhost:5001
Login:        http://localhost:5001/login
Laporan:      http://localhost:5001/laporan
```

---

## 📊 Quick Checks

```bash
# Check if running
netstat -aon | findstr :5001

# Check Python
python --version

# Check database
dir instance\penilaian_360.db
```

---

## 🔧 Troubleshooting

```bash
# Force stop
taskkill /F /IM python.exe

# Restart
restart.bat

# View logs
# Check window "Penilaian Kinerja 360"
```

---

## 💡 One-Liners

```bash
# Start and open browser
start.bat && timeout /t 3 && start http://localhost:5001

# Backup database
copy instance\penilaian_360.db backups\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%.db

# View users
python quick_db_query.py "SELECT nama, role FROM user"
```

---

## 📁 Important Paths

```
Database:     instance\penilaian_360.db
Backups:      backups\
Templates:    templates\
Static:       static\
```

---

## 🎯 Common Tasks

| Task | Command |
|------|---------|
| Start app | `start.bat` |
| Stop app | `stop.bat` |
| Restart | `restart.bat` |
| Check status | `status.bat` |
| View DB | `python db_viewer.py` |
| Backup | `menu.bat` → 8 |
| Open browser | `start http://localhost:5001` |

---

**Pro Tip:** Use `menu.bat` for everything! 🎉
