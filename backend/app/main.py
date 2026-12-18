"""FastAPI application entrypoint with health checks, structured logging, rate limiting, and security headers."""

import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from backend.app.api.v1.routes import router as v1_router
from backend.app.core.config import settings
from backend.app.core.logging import format_structured_log, get_app_logger
from backend.app.core.security import ProcessLocalRateLimiter, resolve_client_ip
from backend.app.corpus.loader import verify_corpus_against_manifest
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import SessionLocal, engine, get_db

logger = get_app_logger(settings.log_level)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    with SessionLocal() as db:
        init_db_and_seed(engine, db)
    yield


def create_app(*, rate_limit_rpm: int | None = None, trusted_proxy_hosts: list[str] | None = None) -> FastAPI:
    app = FastAPI(title="REGULENS API", version="1.0.0", lifespan=lifespan)
    limiter = ProcessLocalRateLimiter(rpm=rate_limit_rpm if rate_limit_rpm is not None else settings.rate_limit_rpm)
    proxy_hosts = trusted_proxy_hosts if trusted_proxy_hosts is not None else settings.trusted_proxy_hosts

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "X-Session-ID", "X-Request-ID"],
    )

    @app.middleware("http")
    async def security_rate_limit_and_logging(request: Request, call_next):
        corr_id = request.headers.get("X-Request-ID") or str(uuid4())
        start = time.perf_counter()

        remote_host = request.client.host if request.client else "127.0.0.1"
        client_ip, _spoofed = resolve_client_ip(
            remote_host,
            request.headers.get("X-Forwarded-For"),
            proxy_hosts,
        )

        # Enforce process-local rate limit on /api/v1/* endpoints
        if request.url.path.startswith("/api/v1/"):
            allowed, retry_after = limiter.check(client_ip)
            if not allowed:
                duration = (time.perf_counter() - start) * 1000
                logger.warning(
                    format_structured_log(
                        severity="WARNING",
                        correlation_id=corr_id,
                        route=request.url.path,
                        query_string=request.url.query,
                        method=request.method,
                        status_code=429,
                        duration_ms=duration,
                        message="rate_limit_exceeded",
                    )
                )
                return JSONResponse(
                    status_code=429,
                    headers={"Retry-After": str(retry_after), "X-Request-ID": corr_id},
                    content={"error_code": "RATE_LIMIT_EXCEEDED", "message": "Too many requests.", "details": {"retry_after": retry_after}},
                )

        try:
            response = await call_next(request)
        except Exception as exc:
            duration = (time.perf_counter() - start) * 1000
            logger.error(
                format_structured_log(
                    severity="ERROR",
                    correlation_id=corr_id,
                    route=request.url.path,
                    query_string=request.url.query,
                    method=request.method,
                    status_code=500,
                    duration_ms=duration,
                    message=f"Unhandled exception: {type(exc).__name__}",
                )
            )
            raise

        duration = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = corr_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        logger.info(
            format_structured_log(
                severity="INFO",
                correlation_id=corr_id,
                route=request.url.path,
                query_string=request.url.query,
                method=request.method,
                status_code=response.status_code,
                duration_ms=duration,
                message="request_completed",
            )
        )
        return response

    @app.get("/health/live", tags=["health"])
    def health_live() -> dict[str, str]:
        """Process liveness check (no external dependencies)."""
        return {"status": "alive"}

    @app.get("/health/ready", tags=["health"])
    def health_ready(db: Session = Depends(get_db)) -> JSONResponse:
        """Readiness check verifying DB connectivity, schema, and trusted corpus manifest."""
        checks: dict[str, str] = {}
        try:
            db.execute(text("SELECT 1"))
            tables = inspect(db.get_bind()).get_table_names()
            checks["database"] = "ok" if len(tables) >= 18 else "unavailable"
        except Exception:
            checks["database"] = "unavailable"

        corpus_status, _ = verify_corpus_against_manifest()
        checks["corpus"] = corpus_status

        if checks["database"] == "ok" and checks["corpus"] == "CORPUS_OK":
            return JSONResponse(status_code=200, content={"status": "ready", "checks": checks})
        return JSONResponse(status_code=503, content={"status": "not_ready", "checks": checks})

    app.include_router(v1_router)

    @app.exception_handler(HTTPException)
    async def http_exc_handler(_req: Request, exc: HTTPException) -> JSONResponse:
        if isinstance(exc.detail, dict) and "error_code" in exc.detail:
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"error_code": "HTTP_ERROR", "message": str(exc.detail), "details": {}})

    @app.exception_handler(RequestValidationError)
    async def validation_exc_handler(_req: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error_code": "VALIDATION_ERROR", "message": "Request validation failed.", "details": {"errors": exc.errors()}},
        )

    return app


app = create_app()
