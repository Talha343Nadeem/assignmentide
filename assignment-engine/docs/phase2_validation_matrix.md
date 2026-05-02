# Phase 2 Validation Matrix (Evaluator MVP)

## Freeze Criteria

- `GET /api/v1/question` returns hardcoded contract successfully.
- `POST /api/v1/submit` handles pass, wrong answer, syntax error, invalid format, and timeout categories.
- `POST /api/v1/hint` returns progressive hints and uses error categories consistently.
- Mistake tracking persists category counts per user/question.

## Core Scenarios

| Scenario | Input type | Expected status | Expected category |
|---|---|---|---|
| Correct solution | Hashmap one-pass | passed | passed |
| Wrong output | Constant return | failed | wrong_answer |
| Syntax issue | Missing colon or bad indent | error | syntax_error |
| Invalid return | String or tuple return | failed | invalid_return_format |
| Runtime crash | Division by zero, bad index | error | runtime_error |
| Infinite loop | Non-terminating logic | error | timeout |

## Result Logging

- Run `pytest` before each demo milestone.
- Use this matrix as the acceptance gate before integrating frontend/dashboard.
