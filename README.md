# Noha Chit Funds (NCF)

A full-stack chit-fund application with:

- FastAPI backend
- React and Vite frontend
- SQLite database
- Admin and member roles
- Chit schedules and member visibility permissions
- WhatsApp webhook integration
- Optional Google Sheets data migration workflow

## Project structure

```text
noha_chits/
├── backend/                  FastAPI application and uv configuration
│   ├── app/
│   │   ├── routers/          API routes
│   │   ├── services/         WhatsApp and chatbot services
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── tests/                Backend tests
│   ├── seed.py               Loads data files into SQLite
│   └── pyproject.toml
├── frontend/                 React login and dashboard UI
├── data/                     JSON data and SQLite database
│   ├── users.json
│   ├── noha_chit_1.json
│   ├── noha_chit_2.json
│   ├── noha_chit_3.json
│   ├── noha_chit_4.json
│   ├── noha_chit_5.json
│   ├── noha_chit_6.json
│   ├── permissions.json
│   └── chitfund.db
├── .vscode/                  VS Code tasks and launch settings
├── docker-compose.yml
└── README.md
```

## Prerequisites

Install the following on Windows:

1. Python 3.13 or newer
2. Node.js 20 or newer
3. npm
4. uv
5. Docker Desktop, only if running through Docker

Verify installations:

```powershell
python --version
node --version
npm --version
uv --version
```

## Install uv

Using WinGet:

```powershell
winget install --id=astral-sh.uv -e
```

Restart PowerShell after installation if `uv` is not recognized.

## 1. Configure the backend

Open a terminal at the project root:

```powershell
cd D:\Projects\noha_chits
Copy-Item backend\.env.example backend\.env
```

For local development, `backend/.env` can use:

```dotenv
APP_NAME=Noha Chit Funds (NCF)
APP_ENV=development
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///../data/chitfund.db
CORS_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
```

Create the Python environment and install dependencies:

```powershell
cd backend
uv sync
```

## 2. Seed application data

The seed process loads users, all chit schedules, and member visibility permissions from `data/`.

```powershell
cd D:\Projects\noha_chits
uv run --project .\backend python .\backend\seed.py
```

Do not run database or seed commands repeatedly if you do not want to reset seed data. If the SQLite database needs a fresh reset, remove:

```powershell
Remove-Item D:\Projects\noha_chits\data\chitfund.db
```

Then run the seed command again.

## 3. Install and run the React frontend

```powershell
cd D:\Projects\noha_chits\frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## 4. Run the FastAPI backend

Open a separate terminal:

```powershell
cd D:\Projects\noha_chits\backend
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/

## Demo users

The demo accounts are stored in `data/users.json`.

Typical login credentials:

```text
Demo member
Username/mobile: 9999999999
Password: demo1234

Administrator
Username: admin
Password: admin123
```

The login field accepts either a text username or a numeric mobile identifier.

New users can register from the login screen using:

- Name
- Username or mobile number
- Password

Registered users receive the `member` role automatically.

## Administrator features

When signed in as an admin:

1. Select a chit.
2. Click the settings gear on the selected chit card.
3. Edit chit name, code, value, duration, member limit, contribution, and status.
4. Control member visibility for every schedule column.
5. Double-click a schedule row or use the schedule editor to update values.

Member visibility settings are stored per chit in `data/permissions.json` and `chit_member_permissions`.

## Backend tests

```powershell
cd D:\Projects\noha_chits\backend
.\.venv\Scripts\python.exe -m pytest -q
```

## Frontend production build

```powershell
cd D:\Projects\noha_chits\frontend
npm run build
```

Build output is created in `frontend/dist`.

## Docker

Copy the environment file and start the backend:

```powershell
cd D:\Projects\noha_chits
Copy-Item backend\.env.example backend\.env
docker compose up --build
```

The SQLite database is kept in `data/chitfund.db` and mounted into the container.

For PostgreSQL, set:

```dotenv
DATABASE_URL=postgresql+psycopg://username:password@host:5432/database
```

## WhatsApp Cloud API

The backend exposes:

- Verification endpoint: `GET /whatsapp/webhook`
- Incoming message endpoint: `POST /whatsapp/webhook`

Configure these values in `backend/.env`:

```dotenv
WHATSAPP_VERIFY_TOKEN=your-verification-token
WHATSAPP_ACCESS_TOKEN=your-access-token
WHATSAPP_PHONE_NUMBER_ID=your-phone-number-id
WHATSAPP_APP_SECRET=your-app-secret
```

In Meta WhatsApp setup:

1. Add the public HTTPS webhook URL ending in `/whatsapp/webhook`.
2. Use the same verification token configured in `.env`.
3. Subscribe to the `messages` webhook field.

A public HTTPS address or secure tunnel is required for live Meta webhook delivery.

## VS Code

Available tasks and launch settings are in:

- `.vscode/tasks.json`
- `.vscode/launch.json`

Use these launch modes:

- Run FastAPI
- Run React UI
- Python: FastAPI debugger

## Common troubleshooting

### Port already in use

Stop the existing process or choose another port:

```powershell
uv run python -m uvicorn app.main:app --reload --port 8001
npm run dev -- --port 5174
```

Update the frontend proxy and CORS settings if ports change.

### Login or registration fails

1. Confirm FastAPI is running at port 8000.
2. Confirm Vite is running at port 5173.
3. Confirm `backend/.env` exists.
4. Re-run the seed command.
5. Check browser network errors in Developer Tools.

### Frontend cannot reach backend

`frontend/vite.config.js` proxies `/api` requests to:

```text
http://127.0.0.1:8000
```

Both servers must run at the same time.

## Render deployment

This repository includes a root `Dockerfile` and `render.yaml` for a full-stack deployment.

In Render:

1. Create a Web Service from the GitHub repository.
2. Select **Docker** as the runtime.
3. Use `./Dockerfile` as the Dockerfile path.
4. Use `.` as the Docker context.
5. Set `SECRET_KEY` to a secure random value.
6. Set the health check path to `/api/health`.

The Docker image builds the React frontend and FastAPI backend together. The application is available at the service root URL.

Local Docker test:

```powershell
cd D:\Projects\noha_chits
docker build -t noha-chit-funds .
docker run --rm -p 8000:8000 -e PORT=8000 noha-chit-funds
```

Open `http://127.0.0.1:8000`.
