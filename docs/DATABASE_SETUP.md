# PostgreSQL Database Setup Guide

## Option 1: Using pgAdmin (GUI) - Recommended

### Step 1: Start PostgreSQL Server

**Windows:**
1. Open Windows Services (Services.msc)
2. Find "PostgreSQL" service
3. Right-click → Start (if not running)

**OR** 
- Use pgAdmin itself - it will prompt to start PostgreSQL if needed

### Step 2: Open pgAdmin

1. Launch pgAdmin (usually at `http://localhost:5050`)
2. Login with your PostgreSQL credentials
3. You should see "Servers" in the left panel

### Step 3: Create Database

**Method A: Using pgAdmin GUI**

1. In left panel, right-click on **Servers** → Select your server (usually "PostgreSQL X.X")
2. If prompted, enter password: `postgres`
3. Expand the server to see databases
4. Right-click **Databases** → **Create** → **Database**
5. In dialog that opens:
   - **Database name:** `fde_copilot_enterprise`
   - **Owner:** postgres
   - Click **Save**

6. Database is created!

### Step 4: Verify Tables

1. Expand `fde_copilot_enterprise` database in left panel
2. Right-click **Schemas** → **public** → **Tables**
3. You should see tables after running the Python initialization

---

## Option 2: Using Command Line (psql)

### Step 1: Open Command Prompt/Terminal

### Step 2: Connect to PostgreSQL

```bash
psql -U postgres
```

When prompted, enter password: `postgres`

### Step 3: Create Database

```sql
CREATE DATABASE fde_copilot_enterprise;
```

### Step 4: Verify

```sql
\l
```

You should see `fde_copilot_enterprise` in the list.

### Step 5: Exit

```sql
\q
```

---

## Option 3: Using Python Script

Run this Python script to create the database:

```python
import psycopg2
from psycopg2 import sql

# Connect to default postgres database
conn = psycopg2.connect(
    host="localhost",
    user="postgres",
    password="postgres",
    database="postgres"
)

# Create new database
conn.autocommit = True
cursor = conn.cursor()

cursor.execute("DROP DATABASE IF EXISTS fde_copilot_enterprise;")
cursor.execute("CREATE DATABASE fde_copilot_enterprise;")

print("Database fde_copilot_enterprise created successfully!")

cursor.close()
conn.close()
```

Save as `create_db.py` and run:
```bash
python create_db.py
```

---

## Step 4: Initialize Tables with Python

After database is created, run:

```bash
cd c:\Users\rohan.urmude\office_assistant
python -c "from database_enterprise import init_db; init_db(); print('Tables created!')"
```

---

## Verify Everything Works

### In pgAdmin:
1. Right-click database `fde_copilot_enterprise`
2. Select **Query Tool**
3. Run: `SELECT * FROM information_schema.tables WHERE table_schema = 'public';`
4. You should see all 13 tables listed

### Via Command Line:
```bash
psql -U postgres -d fde_copilot_enterprise -c "\dt"
```

This shows all tables.

---

## Database Configuration

The system expects:
- **Host:** localhost
- **Port:** 5432 (default)
- **User:** postgres
- **Password:** postgres
- **Database:** fde_copilot_enterprise

**Location in code:** `database_enterprise.py` line 24:
```python
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/fde_copilot_enterprise"
```

If your PostgreSQL uses different credentials, update this line.

---

## 13 Tables Created

After running `init_db()`, these tables are created:

**Original Tables (8)**
1. `projects`
2. `agent_executions`
3. `business_needs`
4. `requirements`
5. `requirements_review`
6. `solution_plan`
7. `risk_assessment`
8. `roadmap`

**New Enterprise Tables (5)**
9. `feasibility`
10. `cost_analysis`
11. `security_audit`
12. `generated_report`
13. `generated_code`
14. `async_jobs` (bonus)
15. `webhooks` (bonus)

---

## Troubleshooting

### Error: "psql command not found"
- PostgreSQL is not in PATH
- Add PostgreSQL bin folder to PATH:
  - `C:\Program Files\PostgreSQL\15\bin` (adjust version number)

### Error: "Connection refused"
- PostgreSQL server is not running
- Start PostgreSQL service in Windows Services

### Error: "Role 'postgres' does not exist"
- Use different username during setup
- Check what users exist: `psql -U your_user -d postgres -c "SELECT usename FROM pg_user;"`

### Error: "Database already exists"
- Delete existing database first:
  ```sql
  DROP DATABASE fde_copilot_enterprise;
  CREATE DATABASE fde_copilot_enterprise;
  ```

---

## Quick Setup Checklist

- [ ] PostgreSQL installed and running
- [ ] pgAdmin installed and accessible
- [ ] Database `fde_copilot_enterprise` created
- [ ] Connection verified
- [ ] `init_db()` run successfully
- [ ] 13+ tables visible in pgAdmin
- [ ] Connection string in `database_enterprise.py` correct
- [ ] Ready to run `python main_enterprise.py`

---

## Next Step

Once database is ready, run:

```bash
python main_enterprise.py
```

Server will start at `http://127.0.0.1:8000`

Good luck! 🚀
