"""
Contract API endpoints.
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_contracts():
    """List all contracts."""
    return {"message": "Contracts endpoint - coming soon"}


@router.post("/")
async def create_contract():
    """Create a new contract."""
    return {"message": "Create contract - coming soon"}
