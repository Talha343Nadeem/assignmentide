# Assignment Engine (Evaluator MVP)

FastAPI backend for a modular assignment evaluator with one hardcoded Python question.

## Endpoints

- `GET /health`
- `GET /api/v1/syllabus`
- `GET /api/v1/question`
- `POST /api/v1/generate`
- `POST /api/v1/run`
- `POST /api/v1/submit`
- `POST /api/v1/hint?level=1..3`
- `POST /api/v1/solution`

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

You can also load environment values:

```bash
uvicorn app.main:app --reload --env-file .env
```

## Frontend (Next.js + TypeScript)

Open a second terminal inside `frontend/` and run:

```bash
npm install
npm run dev
```

Then open:

- `http://127.0.0.1:3000`

Make sure backend is running at:

- `http://127.0.0.1:8000`

## Dockerized run

From `assignment-engine/`:

```bash
docker compose up --build
```

Open:

- Frontend: `http://127.0.0.1:5500`
- Backend health: `http://127.0.0.1:8000/health`
- Swagger: `http://127.0.0.1:8000/docs`

Stop containers:

```bash
docker compose down
```

## Run tests

```bash
python -m pytest
```

## Standard Error Response (Phase 3)

All API errors return a consistent JSON structure:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "path": "/api/v1/generate",
    "details": []
  }
}
```

Error fields:

- `code`: machine-readable error type (e.g. `not_found`, `validation_error`, `internal_error`)
- `message`: human-readable summary
- `path`: request path where the error occurred
- `details`: extra context (`null` or a list of validation items)

## Phase 3 docs (frozen v1)

- API contract: `docs/api_contract_v1.md`
- Frontend integration guide: `docs/frontend_integration_guide.md`
- Env template: `.env.example`

## Phase 2 hardening notes

- Submissions are executed in a subprocess sandbox with restricted builtins.
- Each test case has a timeout guard (2 seconds) and returns `timeout` category on breach.
- Import statements inside submissions are blocked in the local sandbox path.

## Example submit payload

```json
{
  "user_id": "student_1",
  "question_id": "py_q_001",
  "code": "def solve(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        y = target - x\n        if y in seen:\n            return [seen[y], i]\n        seen[x] = i\n    return [-1, -1]"
}
```