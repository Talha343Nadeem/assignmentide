from __future__ import annotations

import multiprocessing as mp
import queue
import traceback
from typing import Any

from app.content.hardcoded_question import QUESTION
from app.models.schemas import MistakeHighlight, SubmitResponse, TestCaseResult

TIMEOUT_SECONDS = 2.0


def _restricted_import(*_args: Any, **_kwargs: Any) -> Any:
    raise ImportError("Imports are disabled in evaluator sandbox.")


def _worker(code: str, nums: list[int], target: int, out_queue: mp.Queue) -> None:
    safe_builtins = {
        "len": len,
        "range": range,
        "enumerate": enumerate,
        "int": int,
        "list": list,
        "dict": dict,
        "set": set,
        "tuple": tuple,
        "abs": abs,
        "min": min,
        "max": max,
        "sum": sum,
        "__import__": _restricted_import,
    }
    safe_globals: dict[str, Any] = {"__builtins__": safe_builtins}
    safe_locals: dict[str, Any] = {}

    try:
        compiled = compile(code, "<submission>", "exec")
        exec(compiled, safe_globals, safe_locals)
        solve_fn = safe_locals.get("solve")
        if not callable(solve_fn):
            out_queue.put({"kind": "error", "category": "runtime_error", "message": "Function solve(nums, target) is missing."})
            return
        actual = solve_fn(nums, target)
        out_queue.put({"kind": "ok", "actual": actual})
    except SyntaxError as exc:
        out_queue.put(
            {
                "kind": "error",
                "category": "syntax_error",
                "message": f"Syntax error: {exc.msg}",
                "line": exc.lineno,
            }
        )
    except ImportError as exc:
        out_queue.put({"kind": "error", "category": "runtime_error", "message": str(exc)})
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        submission_line: int | None = None
        for frame in reversed(tb):
            if frame.filename == "<submission>":
                submission_line = frame.lineno
                break
        out_queue.put(
            {
                "kind": "error",
                "category": "runtime_error",
                "message": f"{type(exc).__name__}: {exc}",
                "line": submission_line,
            }
        )


def _normalize_pair(value: Any) -> list[int] | None:
    if not isinstance(value, list) or len(value) != 2:
        return None
    if not all(isinstance(x, int) for x in value):
        return None
    return value


class Evaluator:
    def evaluate(self, code: str) -> SubmitResponse:
        hidden_tests = QUESTION["hidden_tests"]
        results: list[TestCaseResult] = []

        passed_count = 0
        invalid_format = False
        runtime_failed = False
        runtime_message = ""
        timeout_failed = False
        highlights: list[MistakeHighlight] = []

        for case in hidden_tests:
            out_q: mp.Queue = mp.Queue()
            process = mp.Process(
                target=_worker,
                args=(code, case["nums"], case["target"], out_q),
            )
            process.start()
            process.join(timeout=TIMEOUT_SECONDS)

            if process.is_alive():
                process.terminate()
                process.join()
                timeout_failed = True
                results.append(
                    TestCaseResult(
                        input={"nums": case["nums"], "target": case["target"]},
                        expected=case["expected"],
                        actual=None,
                        passed=False,
                    )
                )
                continue

            try:
                outcome = out_q.get_nowait()
            except queue.Empty:
                runtime_failed = True
                runtime_message = "No result produced by sandbox."
                results.append(
                    TestCaseResult(
                        input={"nums": case["nums"], "target": case["target"]},
                        expected=case["expected"],
                        actual=None,
                        passed=False,
                    )
                )
                continue

            if outcome["kind"] == "error":
                category = outcome.get("category", "runtime_error")
                if category == "syntax_error":
                    line = outcome.get("line")
                    if isinstance(line, int) and line > 0:
                        highlights.append(
                            MistakeHighlight(line=line, reason="Syntax issue near this line.")
                        )
                    return SubmitResponse(
                        status="error",
                        score=0,
                        category="syntax_error",
                        message=outcome["message"],
                        test_results=[],
                        mistake_highlights=highlights,
                    )
                runtime_failed = True
                runtime_message = outcome["message"]
                line = outcome.get("line")
                if isinstance(line, int) and line > 0:
                    highlights.append(
                        MistakeHighlight(line=line, reason="Runtime error triggered here.")
                    )
                results.append(
                    TestCaseResult(
                        input={"nums": case["nums"], "target": case["target"]},
                        expected=case["expected"],
                        actual=None,
                        passed=False,
                    )
                )
                continue

            actual = outcome.get("actual")
            normalized = _normalize_pair(actual)
            if normalized is None:
                invalid_format = True
                results.append(
                    TestCaseResult(
                        input={"nums": case["nums"], "target": case["target"]},
                        expected=case["expected"],
                        actual=str(actual),
                        passed=False,
                    )
                )
                continue
            passed = normalized == case["expected"]
            if passed:
                passed_count += 1
            results.append(
                TestCaseResult(
                    input={"nums": case["nums"], "target": case["target"]},
                    expected=case["expected"],
                    actual=normalized,
                    passed=passed,
                )
            )

        if timeout_failed:
            return SubmitResponse(
                status="error",
                score=0,
                category="timeout",
                message=f"Execution exceeded {TIMEOUT_SECONDS} seconds.",
                test_results=results,
                mistake_highlights=highlights,
            )

        if runtime_failed:
            return SubmitResponse(
                status="error",
                score=0,
                category="runtime_error",
                message=f"Runtime error while running tests: {runtime_message}",
                test_results=results,
                mistake_highlights=highlights,
            )

        if invalid_format:
            fallback_line = _last_return_line(code) or _solve_definition_line(code)
            if fallback_line:
                highlights.append(
                    MistakeHighlight(
                        line=fallback_line,
                        reason="Return format issue near this line (should return a list of two integers).",
                    )
                )
            return SubmitResponse(
                status="failed",
                score=0,
                category="invalid_return_format",
                message="Return value must be a list of two integers.",
                test_results=results,
                mistake_highlights=highlights,
            )

        total = len(hidden_tests)
        correctness_score = int((passed_count / total) * QUESTION["rubric"]["correctness"])
        baseline = QUESTION["rubric"]["code_quality"] + QUESTION["rubric"]["efficiency_sanity"]
        final_score = correctness_score + (baseline if passed_count == total else 0)

        if passed_count == total:
            return SubmitResponse(
                status="passed",
                score=final_score,
                category="passed",
                message="All hidden tests passed.",
                test_results=results,
                mistake_highlights=[],
            )

        fallback_line = _last_return_line(code) or _solve_definition_line(code)
        if fallback_line:
            highlights.append(
                MistakeHighlight(
                    line=fallback_line,
                    reason="Logic issue likely connected to this part of the solution.",
                )
            )
        return SubmitResponse(
            status="failed",
            score=final_score,
            category="wrong_answer",
            message=f"Passed {passed_count}/{total} hidden tests.",
            test_results=results,
            mistake_highlights=highlights,
        )


def _solve_definition_line(code: str) -> int | None:
    for idx, line in enumerate(code.splitlines(), start=1):
        if line.strip().startswith("def solve"):
            return idx
    return None


def _last_return_line(code: str) -> int | None:
    return_line: int | None = None
    for idx, line in enumerate(code.splitlines(), start=1):
        if line.strip().startswith("return "):
            return_line = idx
    return return_line
