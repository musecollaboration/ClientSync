"""
Webhook API endpoints.
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/data-ingest")
async def webhook_data_ingest():
    """Webhook for data ingestion."""
    return {"message": "Webhook data ingest - coming soon"}
