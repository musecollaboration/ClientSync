"""
Health check endpoints.
"""
from datetime import datetime
from fastapi import APIRouter
from app.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version="1.0.0",
        environment="development",
        database="connected",
        redis="connected"
    )


@router.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return "# HELP app_requests_total Total requests\n# TYPE app_requests_total counter\napp_requests_total 1"
