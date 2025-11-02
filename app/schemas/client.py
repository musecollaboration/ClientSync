"""
Pydantic schemas for Client model.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class ClientBase(BaseModel):
    """Base client schema with common fields."""
    name: str = Field(..., min_length=1, max_length=255, description="Client name")
    email: Optional[EmailStr] = Field(None, description="Client email")
    phone: Optional[str] = Field(None, max_length=50, description="Client phone")
    company: Optional[str] = Field(None, max_length=255, description="Client company")
    source: str = Field(..., regex="^(crm|billing|support)$", description="Data source")


class ClientCreate(ClientBase):
    """Schema for creating a new client."""
    external_id: str = Field(..., min_length=1, max_length=255, description="External system ID")


class ClientUpdate(BaseModel):
    """Schema for updating a client."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    company: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None


class ClientResponse(ClientBase):
    """Schema for client response."""
    id: int
    external_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ClientSummary(BaseModel):
    """Schema for client aggregated summary."""
    client_id: int
    client_name: str
    total_contracts: int
    active_contracts: int
    total_revenue: float
    active_revenue: float
    avg_contract_value: float
    first_contract_date: Optional[datetime]
    last_contract_date: Optional[datetime]
    contract_statuses: dict[str, int]  # status -> count

    class Config:
        from_attributes = True
