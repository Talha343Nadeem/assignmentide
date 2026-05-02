# Assignment Engine - Quick Commands

## One-command startup (recommended)

From `assignment-engine` folder:

```powershell
.\start-all.bat
```

This opens two terminals automatically:
- Backend (FastAPI + uvicorn)
- Frontend (`npm run dev` in Next.js app)
- If `.env` is missing, backend starts without `--env-file` automatically.

## Optional: create `.env` from template

```powershell
Copy-Item ".env.example" ".env"
```

## Manual startup (if needed)

### Backend

```powershell
cd "C:\Users\talha\OneDrive\Desktop\AssignmnetGeneration\assignment-engine"
python -m uvicorn app.main:app --reload --env-file .env
```

### Frontend

```powershell
cd "C:\Users\talha\OneDrive\Desktop\AssignmnetGeneration\assignment-engine\frontend"
npm install
npm run dev
```

## Open in browser

- Frontend UI: <http://127.0.0.1:3000>
- Backend health: <http://127.0.0.1:8000/health>
- Backend docs (Swagger): <http://127.0.0.1:8000/docs>
