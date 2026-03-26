from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import logging
from random import random
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from opentelemetry.trace import Status, StatusCode
from prometheus_client import Counter, Gauge, Histogram
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

from logging_config import configure_logging
from settings import Settings
from telemetry import configure_tracing, get_tracer, shutdown_tracing


settings = Settings.from_env()
configure_logging(settings)
configure_tracing(settings)

logger = logging.getLogger("sre-demo-storefront")
tracer = get_tracer()

ORDER_REQUESTS = Counter(
    "checkout_requests_total",
    "Count of checkout requests processed by the storefront service.",
    labelnames=("tenant", "outcome"),
)
ORDER_DURATION = Histogram(
    "checkout_duration_seconds",
    "Checkout request duration.",
    labelnames=("tenant", "outcome"),
    buckets=(0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 2.0, 5.0),
)
INJECTED_LATENCY_MS = Gauge(
    "injected_latency_ms",
    "Current latency injected into the application for failure drills.",
)
INJECTED_ERROR_RATE = Gauge(
    "injected_error_rate",
    "Current application error rate used for failure drills.",
)
READINESS_OVERRIDE = Gauge(
    "readiness_override_active",
    "Whether readiness has been disabled through the admin fault endpoint.",
)


class FaultConfig(BaseModel):
    latency_ms: int = Field(default=0, ge=0, le=5000)
    error_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    force_unready: bool = False


class FaultConfigResponse(FaultConfig):
    applied: bool = True


def _apply_fault_gauges(config: FaultConfig) -> None:
    INJECTED_LATENCY_MS.set(config.latency_ms)
    INJECTED_ERROR_RATE.set(config.error_rate)
    READINESS_OVERRIDE.set(1 if config.force_unready else 0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.ready = False
    app.state.faults = FaultConfig()
    _apply_fault_gauges(app.state.faults)
    app.state.ready = True
    yield
    shutdown_tracing()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

Instrumentator(excluded_handlers=["/metrics"]).instrument(app).expose(
    app,
    include_in_schema=False,
)


@app.middleware("http")
async def add_request_observability(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid4()))
    start_time = time.perf_counter()

    with tracer.start_as_current_span(f"{request.method} {request.url.path}") as span:
        span.set_attribute("http.request.method", request.method)
        span.set_attribute("url.path", request.url.path)
        span.set_attribute("request.id", request_id)

        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            span.record_exception(exc)
            span.set_status(Status(StatusCode.ERROR))
            logger.exception(
                "request failed",
                extra={
                    "request_id": request_id,
                    "path": request.url.path,
                    "method": request.method,
                    "duration_ms": duration_ms,
                },
            )
            raise

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        span.set_attribute("http.response.status_code", response.status_code)
        response.headers["x-request-id"] = request_id

        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "method": request.method,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        return response


@app.get("/")
async def root():
    return {
        "app": settings.app_name,
        "environment": settings.app_env,
        "version": settings.app_version,
        "commit_sha": settings.app_commit_sha,
        "message": "observability SRE lab service",
    }


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/readyz")
async def readyz(request: Request):
    if not request.app.state.ready or request.app.state.faults.force_unready:
        return JSONResponse(
            status_code=503,
            content={"status": "not-ready", "environment": settings.app_env},
        )

    return {"status": "ready", "environment": settings.app_env}


@app.get("/version")
async def version():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "commit_sha": settings.app_commit_sha,
    }


@app.get("/api/orders")
async def process_order(
    request: Request,
    tenant: str = Query(default="retail", pattern="^(retail|ops|finance)$"),
    mode: str = Query(default="normal", pattern="^(normal|slow|error)$"),
):
    faults: FaultConfig = request.app.state.faults
    request_started = time.perf_counter()
    outcome = "success"

    try:
        with tracer.start_as_current_span("checkout") as span:
            span.set_attribute("tenant", tenant)
            span.set_attribute("mode", mode)
            span.set_attribute("fault.latency_ms", faults.latency_ms)
            span.set_attribute("fault.error_rate", faults.error_rate)

            with tracer.start_as_current_span("inventory-check"):
                await asyncio.sleep(0.03)

            with tracer.start_as_current_span("payment-authorization"):
                await asyncio.sleep(0.05)

            with tracer.start_as_current_span("fulfillment-estimate"):
                await asyncio.sleep(0.02)

            if mode == "slow":
                await asyncio.sleep(0.9)

            if faults.latency_ms:
                await asyncio.sleep(faults.latency_ms / 1000)

            if mode == "error" or (faults.error_rate and random() < faults.error_rate):
                outcome = "error"
                ORDER_REQUESTS.labels(tenant=tenant, outcome="error").inc()
                logger.warning(
                    "checkout request failed",
                    extra={
                        "tenant": tenant,
                        "mode": mode,
                        "fault_error_rate": faults.error_rate,
                    },
                )
                span.set_status(Status(StatusCode.ERROR))
                raise HTTPException(status_code=503, detail="simulated checkout failure")

            ORDER_REQUESTS.labels(tenant=tenant, outcome="success").inc()

            logger.info(
                "checkout request succeeded",
                extra={
                    "tenant": tenant,
                    "mode": mode,
                    "order_id": str(uuid4()),
                    "latency_ms": round((time.perf_counter() - request_started) * 1000, 2),
                },
            )
            return {
                "status": "processed",
                "tenant": tenant,
                "mode": mode,
                "commit_sha": settings.app_commit_sha,
            }
    finally:
        ORDER_DURATION.labels(tenant=tenant, outcome=outcome).observe(
            time.perf_counter() - request_started
        )


@app.get("/admin/faults")
async def get_faults(request: Request):
    return request.app.state.faults


@app.put("/admin/faults", response_model=FaultConfigResponse)
async def update_faults(config: FaultConfig, request: Request):
    request.app.state.faults = config
    _apply_fault_gauges(config)
    logger.warning(
        "fault configuration updated",
        extra={
            "latency_ms": config.latency_ms,
            "error_rate": config.error_rate,
            "force_unready": config.force_unready,
        },
    )
    return FaultConfigResponse(**config.model_dump())


@app.post("/admin/faults/reset", response_model=FaultConfigResponse)
async def reset_faults(request: Request):
    config = FaultConfig()
    request.app.state.faults = config
    _apply_fault_gauges(config)
    logger.info("fault configuration reset")
    return FaultConfigResponse(**config.model_dump())
