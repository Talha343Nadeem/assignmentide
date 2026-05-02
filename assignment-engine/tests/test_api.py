from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_question() -> None:
    response = client.get("/api/v1/question")
    assert response.status_code == 200
    body = response.json()
    assert body["question_id"] == "py_q_001"
    assert "rubric" in body


def test_get_syllabus() -> None:
    response = client.get("/api/v1/syllabus")
    assert response.status_code == 200
    body = response.json()
    assert body["course"] == "Intro to Python Programming"
    assert len(body["weeks"]) >= 1


def test_generate_assignment_uses_contract() -> None:
    response = client.post(
        "/api/v1/generate",
        json={
            "user_id": "u1",
            "week": 5,
            "attempted_quiz_topics": ["lists", "hashmaps", "complexity"],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "hardcoded_mvp"
    assert body["week"] == 5
    assert body["selected_topics"] == ["lists", "hashmaps", "complexity"]
    assert body["question"]["question_id"] == "py_q_001"


def test_submit_wrong_question_id() -> None:
    response = client.post(
        "/api/v1/submit",
        json={"user_id": "u1", "question_id": "unknown", "code": "def solve(nums, target): return [-1,-1]"},
    )
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["message"] == "Unknown question_id"
    assert body["error"]["path"] == "/api/v1/submit"


def test_submit_wrong_answer_and_hint() -> None:
    submit_response = client.post(
        "/api/v1/submit",
        json={
            "user_id": "u1",
            "question_id": "py_q_001",
            "code": "def solve(nums, target):\n    return [0, 0]",
        },
    )
    assert submit_response.status_code == 200
    assert submit_response.json()["category"] == "wrong_answer"

    hint_response = client.post(
        "/api/v1/hint?level=2",
        json={"user_id": "u1", "question_id": "py_q_001"},
    )
    assert hint_response.status_code == 200
    hint_body = hint_response.json()
    assert hint_body["level"] == 2
    assert "hint" in hint_body


def test_generate_validation_error_shape() -> None:
    response = client.post(
        "/api/v1/generate",
        json={"user_id": "u1", "week": 99, "attempted_quiz_topics": []},
    )
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["message"] == "Request validation failed."
    assert body["error"]["path"] == "/api/v1/generate"
    assert isinstance(body["error"]["details"], list)


def test_solution_returns_pseudocode() -> None:
    response = client.post("/api/v1/solution", json={"question_id": "py_q_001"})
    assert response.status_code == 200
    body = response.json()
    assert body["question_id"] == "py_q_001"
    assert len(body["pseudocode"]) >= 3
    assert "strategy_summary" in body
