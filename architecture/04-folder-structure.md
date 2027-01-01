# CrisisMind AI — Backend and Frontend Folder Structure

## Backend (`backend/app/`)

```text
backend/
├── app/
│   ├── main.py                # FastAPI entry point & router registration
│   ├── core/
│   │   ├── config.py          # Environment settings
│   │   ├── security.py        # JWT & password hashing
│   │   └── logging.py         # Structured logging
│   ├── db/
│   │   ├── database.py        # SQLAlchemy engine & session
│   │   └── base.py            # Base model class
│   ├── models/                # SQLAlchemy models
│   │   ├── user.py
│   │   ├── incident.py
│   │   ├── report.py
│   │   ├── data_source.py
│   │   ├── ai_analysis.py
│   │   └── incident_update.py
│   ├── schemas/               # Pydantic request/response schemas
│   │   ├── user.py
│   │   ├── incident.py
│   │   ├── auth.py
│   │   └── ai.py
│   ├── api/
│   │   └── v1/
│   │       ├── router.py
│   │       ├── auth.py
│   │       ├── incidents.py
│   │       ├── analytics.py
│   │       ├── ai.py
│   │       ├── ingestion.py
│   │       └── health.py
│   ├── services/              # Business logic
│   │   ├── auth_service.py
│   │   ├── incident_service.py
│   │   ├── ingestion/
│   │   │   ├── reliefweb.py
│   │   │   ├── usgs.py
│   │   │   └── weather.py
│   │   ├── ai/
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   ├── rag.py
│   │   │   └── deepseek_client.py
│   │   └── severity.py
│   └── tests/
├── alembic/                   # Database migrations
├── requirements.txt
└── .env.example






frontend/
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── api/                   # Axios client & API calls
│   ├── components/            # Reusable UI components
│   │   ├── Navbar.jsx
│   │   ├── IncidentCard.jsx
│   │   ├── SeverityBadge.jsx
│   │   ├── MapView.jsx
│   │   └── ChatBox.jsx
│   ├── pages/                 # Route pages
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── Dashboard.jsx
│   │   ├── IncidentExplorer.jsx
│   │   ├── IncidentDetails.jsx
│   │   ├── AIAssistant.jsx
│   │   └── Profile.jsx
│   ├── context/               # Auth context
│   ├── styles/                # CSS theme
│   └── tests/
├── index.html
├── package.json
└── vite.config.js