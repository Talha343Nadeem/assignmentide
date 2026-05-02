class HintService:
    _HINTS = {
        "default": [
            "Define solve(nums, target) and return a list of two indices.",
            "Try storing seen values in a hashmap where key=value and value=index.",
            "In one pass, compute needed = target - current and check if needed is already seen.",
        ],
        "syntax_error": [
            "Fix syntax first: check colons, indentation, and matching parentheses.",
            "Run the function with a tiny input and ensure Python parses it.",
            "Keep the function minimal: define solve and return a list result.",
        ],
        "invalid_return_format": [
            "Return exactly a list of two integers, e.g. [i, j] or [-1, -1].",
            "Do not return tuples, strings, or None.",
            "Ensure indices are integers from the same nums list.",
        ],
        "wrong_answer": [
            "Validate against examples before submitting.",
            "Hashmap approach helps avoid missing valid pairs.",
            "Make sure you return indices, not values.",
        ],
        "runtime_error": [
            "Check function body for operations that may crash at runtime.",
            "Validate edge cases before indexing into lists or dicts.",
            "Start with simple defensive logic, then optimize.",
        ],
        "timeout": [
            "Avoid loops that never end; ensure loop conditions progress.",
            "Prefer one-pass hashmap approach instead of nested loops.",
            "Keep the solution linear time and return as soon as pair is found.",
        ],
    }

    def get_hint(self, category: str | None, level: int) -> str:
        selected = self._HINTS.get(category or "", self._HINTS["default"])
        idx = min(max(level - 1, 0), len(selected) - 1)
        return selected[idx]
