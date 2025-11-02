"""
Schemas for webhook data ingestion.
"""
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class WebhookDataIngest(BaseModel):
    """Schema for webhook data ingestion."""
    source: str = Field(..., regex="^(crm|billing|support)$", description="Data source")
    data: Dict[str, Any] = Field(..., description="Raw data payload")
    idempotency_key: Optional[str] = Field(None, description="Idempotency key for duplicate prevention")

    class Config:
        schema_extra = {
            "example": {
                "source": "crm",
                "data": {
                    "client": {
                        "external_id": "CRM-12345",
                        "name": "Example Corp",
                        "email": "contact@example.com",
                        "phone": "+1234567890"
                    },
                    "contracts": [
                        {
                            "contract_number": "CNT-2024-001",
                            "title": "Service Agreement",
                            "amount": 100000.00,
                            "start_date": "2024-01-01",
                            "custom_fields": [
                                {"key": "priority", "value": "high"},
                                {"key": "manager", "value": "John Doe"}
                            ]
                        }
                    ]
                },
                "idempotency_key": "uuid-12345-67890"
            }
        }


class WebhookResponse(BaseModel):
    """Response schema for webhook ingestion."""
    success: bool
    message: str
    processed_clients: int = 0
    processed_contracts: int = 0
    errors: list[str] = []
