# API Contract v1 (Frozen)

This document freezes the evaluator MVP contract for `/api/v1`.

## Base URL

- Local: `http://127.0.0.1:8000`
- Versioned prefix: `/api/v1`

## Endpoints

### `GET /health`

Purpose: health check for service status.

Example response:

```json
{
  "status": "ok"
}
```

### `GET /api/v1/question`

Purpose: fetch the active hardcoded assignment.

Response shape:

```json
{
  "question_id": "py_q_001",
  "title": "Two Sum Indices",
  "prompt": "Given a list of integers nums and an integer target, return indices of two numbers such that they add up to target. Return [-1, -1] if no pair exists.",
  "function_signature": "solve(nums, target)",
  "constraints": [
    "Use pure Python only.",
    "Do not read input() or print output.",
    "Return a list of exactly two integers."
  ],
  "examples": [
    { "nums": [2, 7, 11, 15], "target": 9, "expected": [0, 1] }
  ],
  "rubric": {
    "correctness": 70,
    "code_quality": 20,
    "efficiency_sanity": 10
  }
}
```

### `GET /api/v1/syllabus`

Purpose: return course weeks/topics used by assignment generation flow.

Response shape:

```json
{
  "course": "Intro to Python Programming",
  "weeks": [
    {
      "week": 1,
      "title": "Python Basics",
      "topics": ["variables", "types", "operators"]
    }
  ]
}
```

### `POST /api/v1/generate`

Purpose: generate an assignment for a learner using week and attempted topic context.

Current MVP behavior: returns the same hardcoded evaluator question while preserving
the service contract for future dynamic generation.

Request body:

```json
{
  "user_id": "student_1",
  "week": 5,
  "attempted_quiz_topics": ["lists", "hashmaps", "complexity"]
}
```

Response shape:

```json
{
  "source": "hardcoded_mvp",
  "week": 5,
  "selected_topics": ["lists", "hashmaps", "complexity"],
  "question": {
    "question_id": "py_q_001",
    "title": "Two Sum Indices",
    "prompt": "Given a list of integers nums and an integer target, return indices of two numbers such that they add up to target. Return [-1, -1] if no pair exists.",
    "function_signature": "solve(nums, target)",
    "constraints": ["Use pure Python only."],
    "examples": [],
    "rubric": { "correctness": 70, "code_quality": 20, "efficiency_sanity": 10 }
  }
}
```

### `POST /api/v1/submit`

Purpose: evaluate a student's Python solution.

Request body:

```json
{
  "user_id": "student_1",
  "question_id": "py_q_001",
  "code": "def solve(nums, target):\n    return [-1, -1]"
}
```

Success response shape:

```json
{
  "status": "failed",
  "score": 0,
  "category": "wrong_answer",
  "message": "Passed 0/3 hidden tests.",
  "test_results": [
    {
      "input": { "nums": [3, 3], "target": 6 },
      "expected": [0, 1],
      "actual": [-1, -1],
      "passed": false
    }
  ]
}
```

Validation and known error responses (standardized shape):

```json
{
  "error": {
    "code": "not_found",
    "message": "Unknown question_id",
    "path": "/api/v1/submit",
    "details": null
  }
}
```

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "path": "/api/v1/generate",
    "details": [
      {
        "type": "less_than_equal",
        "loc": ["body", "week"],
        "msg": "Input should be less than or equal to 16",
        "input": 99,
        "ctx": { "le": 16 }
      }
    ]
  }
}
```

### `POST /api/v1/hint?level=1..3`

Purpose: provide progressive hints based on learner history or explicit error category.

Request body:

```json
{
  "user_id": "student_1",
  "question_id": "py_q_001",
  "last_error_category": "wrong_answer"
}
```

Response shape:

```json
{
  "level": 2,
  "hint": "Hashmap approach helps avoid missing valid pairs.",
  "based_on_category": "wrong_answer"
}
```

## Frozen enums and semantics

### `SubmitResponse.status`

- `passed`: all hidden tests passed
- `failed`: submission executed but did not satisfy rubric/output requirements
- `error`: submission execution/setup problem

### `SubmitResponse.category` (current)

- `passed`
- `wrong_answer`
- `invalid_return_format`
- `syntax_error`
- `runtime_error`
- `timeout`

### Score semantics

- Range: `0..100`
- Current rubric: correctness `70`, code quality `20`, efficiency sanity `10`
- Full `100` only when all hidden tests pass

## Compatibility policy

- This is frozen as `v1`.
- Non-breaking additions allowed (new optional fields/endpoints).
- Breaking changes must move to `/api/v2`.
