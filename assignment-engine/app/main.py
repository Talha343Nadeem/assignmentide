from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router as api_router


app = FastAPI(title="Assignment Engine", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix="/api/v1")


def _error_body(
    code: str,
    message: str,
    path: str,
    details: list[dict] | str | None = None,
) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "path": path,
            "details": details,
        }
    }


@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    code_map = {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
    }
    message = exc.detail if isinstance(exc.detail, str) else "Request failed."
    body = _error_body(
        code=code_map.get(exc.status_code, "http_error"),
        message=message,
        path=request.url.path,
        details=exc.detail if not isinstance(exc.detail, str) else None,
    )
    return JSONResponse(status_code=exc.status_code, content=body)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    body = _error_body(
        code="validation_error",
        message="Request validation failed.",
        path=request.url.path,
        details=exc.errors(),
    )
    return JSONResponse(status_code=422, content=body)


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, _exc: Exception) -> JSONResponse:
    body = _error_body(
        code="internal_error",
        message="Internal server error.",
        path=request.url.path,
    )
    return JSONResponse(status_code=500, content=body)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
