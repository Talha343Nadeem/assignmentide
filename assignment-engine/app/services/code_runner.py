from __future__ import annotations

import io
import multiprocessing as mp
import queue
import traceback
from contextlib import redirect_stdout
from typing import Any

from app.models.schemas import RunResponse

RUN_TIMEOUT_SECONDS = 2.0


def _restricted_import(*_args: Any, **_kwargs: Any) -> Any:
    raise ImportError("Imports are disabled in runtime sandbox.")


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
        "print": print,
        "__import__": _restricted_import,
    }
    safe_globals: dict[str, Any] = {"__builtins__": safe_builtins}
    safe_locals: dict[str, Any] = {}
    stdout_buffer = io.StringIO()

    try:
        compiled = compile(code, "<run_code>", "exec")
        with redirect_stdout(stdout_buffer):
            exec(compiled, safe_globals, safe_locals)
            solve_fn = safe_locals.get("solve")
            if not callable(solve_fn):
                out_queue.put(
                    {
                        "status": "error",
                        "message": "Function solve(nums, target) is missing.",
                        "returned": None,
                        "stdout": stdout_buffer.getvalue(),
                        "error": "Missing solve function",
                    }
                )
                return
            returned = solve_fn(nums, target)
        out_queue.put(
            {
                "status": "ok",
                "message": "Code executed successfully.",
                "returned": returned,
                "stdout": stdout_buffer.getvalue(),
                "error": None,
            }
        )
    except Exception as exc:  # noqa: BLE001
        out_queue.put(
            {
                "status": "error",
                "message": "Execution failed.",
                "returned": None,
                "stdout": stdout_buffer.getvalue(),
                "error": f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}",
            }
        )


class CodeRunner:
    def run(self, code: str, nums: list[int], target: int) -> RunResponse:
        out_q: mp.Queue = mp.Queue()
        process = mp.Process(target=_worker, args=(code, nums, target, out_q))
        process.start()
        process.join(timeout=RUN_TIMEOUT_SECONDS)

        if process.is_alive():
            process.terminate()
            process.join()
            return RunResponse(
                status="timeout",
                message=f"Execution exceeded {RUN_TIMEOUT_SECONDS} seconds.",
                returned=None,
                stdout="",
                error="TimeoutError: Your code took too long to complete.",
            )

        try:
            outcome = out_q.get_nowait()
        except queue.Empty:
            return RunResponse(
                status="error",
                message="Sandbox did not return a result.",
                returned=None,
                stdout="",
                error="No output returned from subprocess.",
            )

        return RunResponse(
            status=outcome["status"],
            message=outcome["message"],
            returned=outcome["returned"],
            stdout=outcome["stdout"],
            error=outcome["error"],
        )
