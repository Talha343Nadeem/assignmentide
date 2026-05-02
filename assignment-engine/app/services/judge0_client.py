import asyncio
import os
from typing import Any

import httpx


class Judge0Client:
    def __init__(self) -> None:
        self.base_url = os.getenv("JUDGE0_BASE_URL", "").rstrip("/")
        self.api_key = os.getenv("JUDGE0_API_KEY", "")
        self.enabled = bool(self.base_url)

    async def run_python(self, source_code: str, stdin: str = "") -> dict[str, Any]:
        if not self.enabled:
            return {"enabled": False, "message": "Judge0 not configured"}

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-Auth-Token"] = self.api_key

        payload = {"language_id": 71, "source_code": source_code, "stdin": stdin}
        async with httpx.AsyncClient(timeout=20.0) as client:
            create = await client.post(
                f"{self.base_url}/submissions?base64_encoded=false&wait=false",
                headers=headers,
                json=payload,
            )
            create.raise_for_status()
            token = create.json()["token"]

            for _ in range(10):
                check = await client.get(
                    f"{self.base_url}/submissions/{token}?base64_encoded=false",
                    headers=headers,
                )
                check.raise_for_status()
                result = check.json()
                status_id = result.get("status", {}).get("id", 0)
                if status_id not in (1, 2):
                    return {"enabled": True, "result": result}
                await asyncio.sleep(0.5)

        return {"enabled": True, "result": {"status": {"description": "Timed out"}}}
