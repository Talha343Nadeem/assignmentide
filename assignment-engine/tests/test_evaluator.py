from app.services.evaluator import Evaluator


def test_evaluator_passed_solution() -> None:
    code = """def solve(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        y = target - x
        if y in seen:
            return [seen[y], i]
        seen[x] = i
    return [-1, -1]
"""
    result = Evaluator().evaluate(code)
    assert result.status == "passed"
    assert result.category == "passed"
    assert result.score == 100


def test_evaluator_syntax_error() -> None:
    bad_code = "def solve(nums, target)\n    return [-1, -1]"
    result = Evaluator().evaluate(bad_code)
    assert result.status == "error"
    assert result.category == "syntax_error"
    assert len(result.mistake_highlights) >= 1
    assert result.mistake_highlights[0].line == 1


def test_evaluator_invalid_return() -> None:
    bad_return = """def solve(nums, target):
    return "oops"
"""
    result = Evaluator().evaluate(bad_return)
    assert result.status == "failed"
    assert result.category == "invalid_return_format"
    assert len(result.mistake_highlights) >= 1
    assert result.mistake_highlights[0].line == 2


def test_evaluator_timeout() -> None:
    infinite = """def solve(nums, target):
    while True:
        pass
"""
    result = Evaluator().evaluate(infinite)
    assert result.status == "error"
    assert result.category == "timeout"
