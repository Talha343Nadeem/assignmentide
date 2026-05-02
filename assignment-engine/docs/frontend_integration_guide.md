# Frontend Integration Guide (v1)

This guide explains how UI layers should consume the evaluator service.

## Required flow

1. Load assignment using `GET /api/v1/question`.
2. Let learner submit code to `POST /api/v1/submit`.
3. If needed, call `POST /api/v1/hint?level=1..3`.
4. Repeat submit/hint loop until learner passes.

## Frontend state model

Track these UI states:

- `question`: fetched assignment payload
- `submission`: latest `SubmitResponse`
- `hint`: latest `HintResponse`
- `userId`: learner identifier for mistake tracking
- `questionId`: active assignment id (must be `py_q_001` in v1)

## Suggested UI mapping

- `status = passed` -> green success state
- `status = failed` -> warning state with encouragement
- `status = error` -> error state with actionable guidance
- `category` controls hint explanations and issue labels

## Error handling contract

- `404 Unknown question_id`:
  - show "Assignment not found"
  - trigger assignment reload via `/question`
- `422 validation error`:
  - highlight bad input fields (user id, code, question id)
- network failure:
  - show retry prompt and keep editor contents unchanged

## Minimal request examples

### Submit

```json
{
  "user_id": "student_1",
  "question_id": "py_q_001",
  "code": "def solve(nums, target):\n    ...\n"
}
```

### Hint

```json
{
  "user_id": "student_1",
  "question_id": "py_q_001"
}
```

## UX recommendations for FYP demo

- Keep code input persistent after each submit.
- Show score trend and latest category prominently.
- Show hidden test summary (`passed/total`) if response includes `test_results`.
- Offer level-1 hint first, then allow deeper levels.
- Do not auto-show level-3 hint immediately.

## Versioning rule

- Treat this integration as pinned to `/api/v1`.
- If backend introduces breaking fields, migrate frontend to `/api/v2`.
