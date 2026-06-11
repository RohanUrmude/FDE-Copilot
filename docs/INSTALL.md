# FDE COPILOT ENTERPRISE: Complete Installation Guide

## Prerequisites

You need to install:
1. Python 3.8+
2. PostgreSQL 12+
3. Git (optional)

---

## Step 1: Install PostgreSQL

### Windows

1. **Download** PostgreSQL from: https://www.postgresql.org/download/windows/
2. **Run installer** and follow prompts
3. **Remember** the password you set for user `postgres`
4. **Note** the port (usually 5432)
5. **Finish** installation

### Verify PostgreSQL is running:
- Open Windows Services (Services.msc)
- Look for "PostgreSQL" service
- Status should be "Running"

---

## Step 2: Install Python Dependencies

```bash
cd c:\Users\rohan.urmude\office_assistant

pip install -r requirements_enterprise.txt
```

Wait for all packages to install.

---

## Step 3: Setup Database

### Option A: Automatic Setup (Recommended)

```bash
python setup_database.py
```

This will:
1. Check PostgreSQL connection
2. Create database `fde_copilot_enterprise`
3. Create all 13 tables
4. Verify setup

### Option B: Manual Setup (pgAdmin)

1. Open pgAdmin (http://localhost:5050)
2. Login with postgres / postgres
3. Right-click **Databases** → **Create** → **Database**
4. Name: `fde_copilot_enterprise`
5. Save
6. Run initialization:
   ```bash
   python -c "from database_enterprise import init_db; init_db()"
   ```

See `DATABASE_SETUP.md` for detailed instructions.

---

## Step 4: Verify Installation

```bash
python -c "
from database_enterprise import init_db, SessionLocal
import sys

try:
    db = SessionLocal()
    db.execute('SELECT 1')
    print('✓ Database connection OK')
    db.close()
except Exception as e:
    print(f'✗ Database error: {e}')
    sys.exit(1)
"
```

Should print: `✓ Database connection OK`

---

## Step 5: Start the Server

```bash
python main_enterprise.py
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

---

## Step 6: Test the System (New Terminal)

```bash
python test_client.py
```

This will:
1. Create a test project
2. Run all 9 agents
3. Display results
4. Show completion status

---

## Troubleshooting

### PostgreSQL Connection Error

**Error:** "could not connect to server"

**Solution:**
1. Ensure PostgreSQL is running
2. Check credentials in `database_enterprise.py` line 24
3. Default should be: `postgresql://postgres:postgres@localhost:5432/fde_copilot_enterprise`
4. If different, update the line

### Module Not Found Error

**Error:** "No module named 'fastapi'"

**Solution:**
```bash
pip install -r requirements_enterprise.txt
```

Re-run to install all dependencies.

### Database Already Exists

**Error:** "database 'fde_copilot_enterprise' already exists"

**Solution:**
```bash
# Option 1: Drop and recreate
python -c "
import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgres@localhost:5432/postgres')
conn.autocommit = True
cursor = conn.cursor()
cursor.execute('DROP DATABASE IF EXISTS fde_copilot_enterprise;')
cursor.execute('CREATE DATABASE fde_copilot_enterprise;')
print('Database recreated')
cursor.close()
conn.close()
"

# Then initialize tables:
python -c "from database_enterprise import init_db; init_db()"
```

### Port Already in Use

**Error:** "Address already in use" (port 8000)

**Solution:**
```bash
# Use different port:
python -c "
import uvicorn
from main_enterprise import app
uvicorn.run(app, host='127.0.0.1', port=8001)
"
```

Access at: `http://127.0.0.1:8001`

---

## Quick Reference

| Component | Details |
|-----------|---------|
| **Database** | PostgreSQL 12+ |
| **Database Name** | fde_copilot_enterprise |
| **User** | postgres |
| **Password** | postgres (default) |
| **Host** | localhost |
| **Port** | 5432 |
| **API Server** | http://127.0.0.1:8000 |
| **Framework** | FastAPI + SQLAlchemy |

---

## System Information

After successful setup, you'll have:

✓ 9 Agents (Discovery, Requirements, Reviewer, Architect, Risk, Roadmap, Feasibility, Cost, Security)
✓ 13 Database Tables (PostgreSQL)
✓ 25+ REST API Endpoints
✓ ~1,600 lines of production code
✓ Full test suite

---

## Next Steps

### Run the System

```bash
python main_enterprise.py
```

### Test the API

```bash
# In new terminal
python test_client.py
```

### Access Documentation

- Quick start: `QUICKSTART.md`
- Full guide: `ENTERPRISE_COMPLETE.md`
- Database setup: `DATABASE_SETUP.md`

### Deploy to Production

See `ENTERPRISE_COMPLETE.md` for cloud deployment instructions (Cloud Run, VPS, etc.)

---

## Support

- PostgreSQL docs: https://www.postgresql.org/docs/
- pgAdmin docs: https://www.pgadmin.org/docs/
- FastAPI docs: https://fastapi.tiangolo.com/
- SQLAlchemy docs: https://docs.sqlalchemy.org/

---

## Success Checklist

- [ ] Python 3.8+ installed
- [ ] PostgreSQL 12+ installed and running
- [ ] Dependencies installed: `pip install -r requirements_enterprise.txt`
- [ ] Database created: `fde_copilot_enterprise`
- [ ] Tables initialized: 13 tables created
- [ ] Server starts: `python main_enterprise.py`
- [ ] Tests pass: `python test_client.py`
- [ ] API accessible: http://127.0.0.1:8000/health

---

Ready to go! 🚀
