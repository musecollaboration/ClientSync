"""
Authentication middleware - placeholder.
"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class AuthMiddleware(BaseHTTPMiddleware):
    """Basic auth middleware placeholder."""

    async def dispatch(self, request: Request, call_next):
        """Process request through auth middleware."""
        response = await call_next(request)
        return response
