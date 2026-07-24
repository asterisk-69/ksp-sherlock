# KSP Insight Copilot 🚀

KSP Insight Copilot is a production-quality hackathon platform designed for real-time telemetry tracking, vehicle flight mapping, and data visualizations. 

This repository contains the scaffolded architecture setup for both the **FastAPI** backend and the **React + Vite** frontend.

---

## Technical Stack

### Frontend
- **Framework**: React (Vite)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **State & Data Fetching**: TanStack Query (React Query)
- **Routing**: React Router DOM (v6)
- **Maps**: Leaflet & React Leaflet
- **Charts**: Recharts
- **HTTP Client**: Axios

### Backend
- **Framework**: FastAPI
- **Web Server**: Uvicorn
- **ORM**: SQLAlchemy (v2.0+)
- **Migrations**: Alembic
- **Validation**: Pydantic (v2.0+)
- **Database**: SQLite (local)

---

## Directory Structure

```
ksp-insight-copilot/
├── README.md
├── backend/
│   ├── requirements.txt      # Python dependencies
│   ├── alembic.ini           # Alembic migration configuration
│   ├── run.py                # Uvicorn entrypoint runner script
│   ├── .env.example          # Environment variables template
│   └── app/
│       ├── __init__.py
│       ├── main.py           # FastAPI server initializer
│       ├── core/             # Configuration, Logging setups
│       ├── database/         # Session local management, get_db provider
│       ├── models/           # SQLAlchemy Declarative base models
│       ├── schemas/          # Pydantic schemas definition
│       ├── routes/           # Routing endpoints
│       ├── services/         # Business logic layer
│       ├── seed/             # Seeding databases
│       └── utils/            # Helper utils
└── frontend/
    ├── package.json          # Node dependencies & run scripts
    ├── tsconfig.json         # TypeScript main configuration
    ├── vite.config.ts        # Vite bundle builder setup
    ├── tailwind.config.js    # Tailwind layout and theme rules
    ├── components.json       # shadcn/ui components mapping
    └── src/
        ├── main.tsx          # DOM root mounting script
        ├── App.tsx           # Providers (Router, QueryClient) setup
        ├── index.css         # Styling, scrollbars, and shadcn CSS variables
        ├── assets/           # Dynamic assets / images
        ├── components/       # UI Components library
        ├── pages/            # Application views
        ├── hooks/            # Custom React hooks
        ├── layouts/          # Layout containers (e.g. MainLayout)
        ├── services/         # Axios wrapper config (api.ts)
        ├── types/            # TypeScript declarations
        └── utils/            # Shared utilities (cn.ts)
```

---

## Getting Started

### Prerequisites
- [Node.js](https://nodejs.org/) (v18+)
- [Python](https://www.python.org/) (v3.10+)

---

### Backend Startup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   ```bash
   # Windows PowerShell
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Prepare Environment Variables**:
   ```bash
   copy .env.example .env
   # Or on macOS/Linux: cp .env.example .env
   ```

5. **Run the API server**:
   ```bash
   python run.py
   ```
   The API will be available at `http://localhost:8000`. You can visit the interactive docs (Swagger UI) at `http://localhost:8000/docs`.

---

### Frontend Startup

1. **Navigate to the frontend directory**:
   ```bash
   cd ../frontend
   ```

2. **Install node modules**:
   ```bash
   npm install
   ```

3. **Run the Vite development server**:
   ```bash
   npm run dev
   ```
   The application will start at `http://localhost:5173`.

---

## Verification and Compilation

To verify that the frontend compiles cleanly and has no TypeScript or bundle issues:
```bash
npm run build
```
This runs `tsc -b` followed by `vite build` to ensure all configurations are syntactically and logically correct.
