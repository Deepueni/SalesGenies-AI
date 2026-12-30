# SalesGenie AI
### AI-Powered Sales Assistant & Lead Intelligence Platform

**Developer:** Deepika Lakshmi

SalesGenie AI is a full-stack CRM starter project for managing leads, tracking a sales pipeline, prioritising prospects, drafting outreach messages, and viewing basic sales analytics. It is a personalized implementation inspired by the public SafeGenie repository.

## Features
- Dashboard with lead count, qualified leads, pipeline value, and conversion rate
- Create, update, search, filter, and delete leads
- Transparent lead scoring (0–100) with factor breakdown
- AI-style lead insights and outreach email drafts
- Optional Google Gemini integration (API key stays on the backend)
- CSV lead import
- SQLite database for simple local setup
- FastAPI REST API with interactive Swagger documentation
- Responsive React + Vite frontend

## Technology
- Frontend: React, Vite, JavaScript, CSS
- Backend: Python, FastAPI, Pydantic, SQLAlchemy
- Database: SQLite (no separate database server required)
- Optional AI: Google Gemini API

## Requirements
- Python 3.10+
- Node.js 18+
- npm

## Run the backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Backend: http://127.0.0.1:8000  
API docs: http://127.0.0.1:8000/docs

## Run the frontend
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

## Optional Gemini setup
1. Create an API key in Google AI Studio.
2. Put it in `backend/.env` as `GEMINI_API_KEY=your_key_here`.
3. Restart the backend.

Without a key, the application uses a clearly identified local template-based assistant so the core project remains usable.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/leads` | List/search leads |
| POST | `/api/leads` | Create lead |
| GET | `/api/leads/{id}` | Get one lead |
| PATCH | `/api/leads/{id}` | Update lead |
| DELETE | `/api/leads/{id}` | Delete lead |
| GET | `/api/dashboard` | Dashboard metrics |
| POST | `/api/leads/{id}/insights` | Generate lead insights |
| POST | `/api/leads/{id}/outreach` | Draft an outreach email |
| POST | `/api/import/csv` | Import leads from CSV |

## Project structure
```text
SalesGenieAI_Deepika_Lakshmi/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   └── style.css
│   ├── index.html
│   └── package.json
├── sample_leads.csv
├── .gitignore
└── README.md
```

## Academic / portfolio description
SalesGenie AI demonstrates how a lightweight CRM can combine structured lead management with explainable lead scoring and AI-assisted communication. It can help sales teams organise prospect information, identify promising leads, and prepare consistent follow-up messages.

**Developer:** Deepika Lakshmi

## Attribution and license
This project is a personalized implementation inspired by the public [SafeGenie repository](https://github.com/blessy-23-jeni/SafeGenie), which describes an AI Sales Assistant and Lead Intelligence Platform and is published under the MIT License. This starter project is independently scaffolded and is not represented as the original repository or as work authored by its original contributors. See `LICENSE` and `ATTRIBUTION.md`.
