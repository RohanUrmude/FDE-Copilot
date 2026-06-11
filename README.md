# FDE Copilot Enterprise

**Forward Deployed Engineer Copilot** - AI-powered multi-agent solution engineering platform.

Transform raw client transcripts into production-ready implementation plans in minutes, not hours.

---

## 🚀 Quick Start

### Backend (FastAPI + PostgreSQL)
```bash
cd backend
pip install -r requirements_enterprise.txt
python setup_database.py
python main_enterprise.py
```
Server: **http://127.0.0.1:8000**

### Frontend (React + Tailwind)
```bash
cd frontend
npm install
npm run dev
```
Frontend: **http://127.0.0.1:3000**

---

## 📁 Project Structure

```
office_assistant/
├── backend/                    Python backend (FastAPI + PostgreSQL)
│   ├── main_enterprise.py     Enterprise API with 25+ endpoints
│   ├── database_enterprise.py 13 database tables
│   ├── agents_enterprise.py   3 new agents (Feasibility, Cost, Security)
│   ├── utils_enterprise.py    PDF, code, cost, security utilities
│   ├── setup_database.py      Auto database setup
│   └── requirements_enterprise.txt
│
├── frontend/                   React frontend (Vite + Tailwind)
│   ├── src/
│   │   ├── components/        Reusable UI components
│   │   ├── pages/             Page components (Home, Dashboard, etc)
│   │   ├── services/          API integration
│   │   └── App.jsx            Main app
│   ├── index.html             Entry point
│   ├── package.json
│   └── vite.config.js
│
├── docs/                       Documentation
│   ├── QUICKSTART.md          Quick reference
│   ├── INSTALL.md             Installation guide
│   ├── DATABASE_SETUP.md       Database configuration
│   ├── FRONTEND_SETUP.md       Frontend setup
│   └── START_HERE.md           Getting started
│
└── README.md                   This file
```

---

## 🤖 System Features

| Feature | Count |
|---------|-------|
| **Agents** | 9 (6 original + 3 enterprise) |
| **Database Tables** | 13 |
| **API Endpoints** | 25+ |
| **Python Code** | ~1,600 lines |
| **Key Features** | 10 major |

### The 9 Agents

**Original Agents (1-6)**
- Discovery Agent - Extract business needs
- Requirements Agent - Generate technical specs
- Requirements Reviewer - QA validation
- Solution Architect - Design architecture
- Risk Manager - Risk assessment
- Roadmap Engineer - 4-week timeline

**Enterprise Agents (7-9)**
- Feasibility Analyzer - Technical feasibility
- Cost Optimizer - Cost estimation & ROI
- Security Auditor - OWASP & compliance

---

## ✨ Key Features

✅ **9-Agent Orchestration** - Multi-agent sequential execution
✅ **Production Database** - PostgreSQL with 13 optimized tables
✅ **REST API** - 25+ FastAPI endpoints
✅ **Async Jobs** - Queue long-running tasks
✅ **Real-Time Webhooks** - Event notifications
✅ **PDF Reports** - Generate professional proposals
✅ **Code Generation** - Docker, Python, Node.js boilerplate
✅ **Cost Estimation** - AWS, GCP, Azure pricing
✅ **Security Audit** - OWASP, compliance, threat analysis
✅ **Modern Frontend** - React with Tailwind CSS

---

## 🎨 Design

- **Dark theme** with cyan accents (#00d4ff)
- **Typography**: Inter font family
- **Components**: Card-based, gradient text, smooth transitions
- **Responsive**: Mobile-first design
- **Inspired by**: GreamThemed.com design language

---

## 📚 Documentation

- **[QUICKSTART.md](./docs/QUICKSTART.md)** - Quick reference commands
- **[INSTALL.md](./docs/INSTALL.md)** - Detailed installation
- **[DATABASE_SETUP.md](./docs/DATABASE_SETUP.md)** - Database configuration
- **[FRONTEND_SETUP.md](./docs/FRONTEND_SETUP.md)** - Frontend setup
- **[START_HERE.md](./docs/START_HERE.md)** - Getting started guide

---

## 🔌 API Endpoints (Sample)

```bash
# Create project
POST /projects

# Execute pipeline
POST /projects/{id}/execute

# Get results
GET /projects/{id}/complete

# Generate report
POST /projects/{id}/reports/generate

# Cost estimate
GET /projects/{id}/costs/aws

# Security score
GET /projects/{id}/security/score
```

Full list: See **[QUICKSTART.md](./docs/QUICKSTART.md)**

---

## 🗄️ Database

**13 Tables** in PostgreSQL:
- projects, agent_executions
- business_needs, requirements, requirements_review
- solution_plan, risk_assessment, roadmap
- feasibility, cost_analysis, security_audit
- async_jobs, webhooks

---

## 🚀 Deployment

### Local Development
```bash
# Terminal 1: Backend
cd backend && python main_enterprise.py

# Terminal 2: Frontend
cd frontend && npm run dev

# Terminal 3: Tests
cd backend && python test_client.py
```

### Production
See deployment guides in **docs/** folder for Cloud Run, VPS, or Docker deployment.

---

## 📊 Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18 + Vite + Tailwind CSS |
| **Backend** | FastAPI + Uvicorn |
| **Database** | PostgreSQL + SQLAlchemy |
| **AI** | Vertex AI (Gemini 2.0 Flash) |
| **Cloud** | Google Cloud Platform |

---

## 🎯 Status

✅ **PRODUCTION READY**
- All 9 agents implemented
- All 13 database tables operational
- All 25+ API endpoints working
- Frontend built and styled
- Full test suite included
- Complete documentation

---

## 📖 Getting Started

1. **Read**: Start with [docs/START_HERE.md](./docs/START_HERE.md)
2. **Install**: Follow [docs/INSTALL.md](./docs/INSTALL.md)
3. **Run**: Backend + Frontend + Tests
4. **Build**: Create projects and run pipeline

---

## 🤝 Contributing

All code is organized in:
- `backend/` - Python backend
- `frontend/` - React frontend
- `docs/` - Documentation

Make changes in the appropriate folder.

---

## 📞 Support

For help:
- Installation issues → [docs/INSTALL.md](./docs/INSTALL.md)
- Database help → [docs/DATABASE_SETUP.md](./docs/DATABASE_SETUP.md)
- API reference → [docs/QUICKSTART.md](./docs/QUICKSTART.md)
- Everything else → [docs/START_HERE.md](./docs/START_HERE.md)

---

**Status: ✅ PRODUCTION READY** 🚀

Built with ❤️ using FastAPI, React, and Vertex AI
