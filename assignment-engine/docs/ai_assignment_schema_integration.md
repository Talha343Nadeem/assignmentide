# AI Assignment Schema Integration Guide

This guide defines a strict schema contract for AI-generated assignments (Gemini) so your FYP frontend and evaluator backend can integrate safely.

## 1) Canonical schema location

Use these models as the source of truth:

- `app/models/schemas.py`
  - `GenerateAssignmentAIRequest`
  - `GenerateAssignmentAIResponse`
  - `AssignmentPackage`
  - `AssignmentQuestion`
  - `AssignmentHint`
  - `AssignmentSolutionExplainer`
  - `AssignmentEvaluation`

## 2) What Gemini should receive

Gemini input should include enough context to generate one complete assignment package:

```json
{
  "user_id": "student_1",
  "week": 5,
  "syllabus_context": "Week 5 topics: searching, indexing, hash maps",
  "attempted_quiz_topics": ["lists", "hashmaps", "complexity"],
  "preferred_difficulty": "easy"
}
```

This maps directly to `GenerateAssignmentAIRequest`.

## 3) What Gemini should return (strict JSON)

Gemini output must validate against `GenerateAssignmentAIResponse`:

```json
{
  "source": "gemini",
  "package": {
    "assignment_id": "asmt_2026_w05_py_001",
    "question": {
      "question_id": "py_q_001",
      "title": "Two Sum Indices",
      "prompt": "Given a list of integers nums and an integer target, return indices of two numbers such that they add up to target.",
      "difficulty": "easy",
      "week": 5,
      "topics": ["arrays", "hash map"],
      "function_signature": "def solve(nums, target):",
      "input_spec": {
        "nums": "list[int]",
        "target": "int"
      },
      "output_spec": "list[int] with two indices or [-1, -1] if not found",
      "constraints": [
        "2 <= len(nums) <= 10^4",
        "Do not use input()"
      ],
      "examples": [
        {
          "input": { "nums": [2, 7, 11, 15], "target": 9 },
          "output": [0, 1],
          "explanation": "nums[0] + nums[1] = 9"
        }
      ]
    },
    "hints": [
      { "level": 1, "text": "Try using memory to avoid nested loops." },
      { "level": 2, "text": "Track seen numbers and their indices." },
      { "level": 3, "text": "Check target - current before storing current." }
    ],
    "solution_explainer": {
      "title": "Hash Map Strategy",
      "strategy_summary": "Use one pass and complement lookup.",
      "pseudocode": [
        "Create empty map seen",
        "Loop through nums with index",
        "needed = target - x",
        "If needed in seen, return [seen[needed], i]",
        "Store seen[x] = i",
        "Return [-1, -1]"
      ],
      "key_points": [
        "Avoid O(n^2) nested loops",
        "Dictionary lookup is O(1) average"
      ]
    },
    "evaluation": {
      "pass_rule": "All hidden tests must pass",
      "mistake_categories": [
        "wrong_answer",
        "syntax_error",
        "runtime_error",
        "timeout",
        "invalid_return_format"
      ],
      "public_tests": [
        {
          "input": { "nums": [2, 7, 11, 15], "target": 9 },
          "expected": [0, 1]
        }
      ],
      "hidden_tests": [
        {
          "input": { "nums": [3, 3], "target": 6 },
          "expected": [0, 1]
        }
      ]
    }
  }
}
```

## 4) Backend integration pattern (FastAPI)

Recommended flow:

1. Receive `GenerateAssignmentAIRequest` from your FYP service/UI.
2. Build a Gemini prompt that asks for strict JSON only.
3. Parse Gemini JSON.
4. Validate with `GenerateAssignmentAIResponse.model_validate(...)`.
5. If valid, persist package and return to frontend.
6. If invalid, return standardized `validation_error` response.

Reference validation snippet:

```python
from app.models.schemas import GenerateAssignmentAIResponse

raw = gemini_json_text  # model output text
obj = json.loads(raw)
validated = GenerateAssignmentAIResponse.model_validate(obj)
```

## 5) Frontend (FYP) mapping

- `package.question.prompt` -> assignment description panel
- `package.question.function_signature` -> editor starter stub
- `package.hints` -> unlock hints by attempt count
- `package.solution_explainer` -> pseudocode tab (`pseudocode.md`)
- `package.evaluation.public_tests` -> visible test list
- `package.evaluation.hidden_tests` -> backend-only evaluation

## 6) Cursor-friendly implementation notes

If you ask Cursor to implement this, use this exact instruction pattern:

- "Validate Gemini output against `GenerateAssignmentAIResponse` before returning."
- "Reject non-JSON responses from Gemini."
- "Never execute tests from AI output directly without schema validation."
- "Persist only validated `AssignmentPackage` objects."

## 7) Safety and quality checks

- Do not trust AI output without schema validation.
- Keep `hidden_tests` server-side only.
- Keep hints conceptual; do not leak direct final code.
- Keep `difficulty` and `week` mandatory for analytics and reporting.

## 8) Versioning suggestion

Treat this as `ai_schema_v1`.

Non-breaking additions allowed:
- New optional fields in `AssignmentQuestion`
- Extra metadata tags

Breaking changes require:
- New response model (for example `GenerateAssignmentAIResponseV2`)
- New endpoint path (for example `/api/v2/generate-ai`)
