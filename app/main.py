"""
Main FastAPI application factory.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import clients, contracts, webhooks, health
from app.auth.middleware import AuthMiddleware
# from app.db.database import engine, Base  # Commented out for now


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title="ClientSync API",
        description="Продакшн-готовая платформа агрегации клиентских данных",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure properly for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Auth middleware
    app.add_middleware(AuthMiddleware)

    # Include routers
    app.include_router(health.router, tags=["health"])
    app.include_router(clients.router, prefix="/clients", tags=["clients"])
    app.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
    app.include_router(webhooks.router, prefix="/webhook", tags=["webhooks"])

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
