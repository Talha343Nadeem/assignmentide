QUESTION = {
    "question_id": "py_q_001",
    "title": "Two Sum Indices",
    "prompt": (
        "Given a list of integers nums and an integer target, return indices of two "
        "numbers such that they add up to target. Return [-1, -1] if no pair exists."
    ),
    "function_signature": "solve(nums, target)",
    "constraints": [
        "Use pure Python only.",
        "Do not read input() or print output.",
        "Return a list of exactly two integers.",
    ],
    "examples": [
        {"nums": [2, 7, 11, 15], "target": 9, "expected": [0, 1]},
        {"nums": [3, 2, 4], "target": 6, "expected": [1, 2]},
        {"nums": [1, 2, 3], "target": 7, "expected": [-1, -1]},
    ],
    "hidden_tests": [
        {"nums": [3, 3], "target": 6, "expected": [0, 1]},
        {"nums": [0, 4, 3, 0], "target": 0, "expected": [0, 3]},
        {"nums": [1, 2, 3, 4], "target": 8, "expected": [-1, -1]},
    ],
    "rubric": {"correctness": 70, "code_quality": 20, "efficiency_sanity": 10},
}
