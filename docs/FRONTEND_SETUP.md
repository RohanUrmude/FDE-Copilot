# FDE Copilot Frontend Setup Guide

## Directory Structure

```
office_assistant/
├── backend/                    (All Python backend code)
│   ├── main_enterprise.py
│   ├── database_enterprise.py
│   ├── agents_enterprise.py
│   ├── utils_enterprise.py
│   ├── requirements_enterprise.txt
│   ├── setup_database.py
│   └── .env
│
├── frontend/                   (Modern React frontend)
│   ├── src/
│   │   ├── components/
│   │   │   └── Navigation.jsx
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── ProjectDetail.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── .gitignore
│
└── (Documentation & config files)
```

---

## Setup Instructions

### Step 1: Backend Setup

```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements_enterprise.txt

# Setup database
python setup_database.py

# Start server
python main_enterprise.py
```

Server runs on: **http://127.0.0.1:8000**

---

### Step 2: Frontend Setup

```bash
# Open NEW terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs on: **http://127.0.0.1:3000**

---

## Design System

### Colors
- **Dark Background**: `#0f1419`
- **Dark Secondary**: `#1a1f2e`
- **Cyan Accent**: `#00d4ff`
- **Text**: `#e0e7ff`

### Typography
- **Font**: Inter
- **Weights**: 300, 400, 500, 600, 700

### Components
- Buttons: `.btn-cyan`, `.btn-outline`
- Cards: `.card`
- Section Titles: `.section-title`
- Gradient Text: `.gradient-text`

---

## Features

✅ **Home Page**
- Hero section with CTA
- Feature grid (4 features)
- Stats section

✅ **Dashboard**
- Project list
- Create new project form
- Project status indicators

✅ **Project Detail**
- Project information
- Execute pipeline button
- Agent status tracking

✅ **Navigation**
- Logo with icon
- Navigation links
- Sign in button

---

## API Integration

The frontend connects to the backend at:
```
http://127.0.0.1:8000
```

Proxied requests:
- `GET /projects` - List all projects
- `POST /projects` - Create new project
- `GET /projects/{id}` - Get project details
- `POST /projects/{id}/execute` - Execute agent pipeline

---

## Development Commands

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

---

## Design Inspiration

The frontend uses the same design language as **GreamThemed.com**:
- Dark theme with cyan accents
- Clean typography with Inter font
- Smooth transitions and hover effects
- Modern card-based layout
- Professional gradient text

---

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

---

## Next Steps

1. Backend running: `python main_enterprise.py`
2. Frontend running: `npm run dev`
3. Access frontend: `http://127.0.0.1:3000`
4. Create projects and run agent pipeline

---

## Troubleshooting

### Frontend won't connect to backend
- Ensure backend is running on http://127.0.0.1:8000
- Check CORS is enabled (it should be by default in FastAPI)

### Dependencies won't install
```bash
npm install --legacy-peer-deps
```

### Port 3000 already in use
```bash
npm run dev -- --port 3001
```

---

**Your FDE Copilot frontend is ready!** 🚀
