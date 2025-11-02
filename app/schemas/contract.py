"""
Pydantic schemas for Contract and ContractField models.
"""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class ContractFieldCreate(BaseModel):
    """Schema for creating a custom contract field."""
    key: str = Field(..., min_length=1, max_length=100, description="Field key/name")
    value: Optional[str] = Field(None, max_length=10000, description="Field value")
    field_type: str = Field(default="string", regex="^(string|number|date|boolean)$")
    description: Optional[str] = Field(None, max_length=500, description="Field description")
    is_required: bool = Field(default=False, description="Is field required")

    @validator('key')
    def validate_key(cls, v):
        """Validate field key format."""
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Key must contain only alphanumeric characters, underscores, and hyphens')
        return v.lower()


class ContractFieldUpdate(BaseModel):
    """Schema for updating a custom contract field."""
    value: Optional[str] = Field(None, max_length=10000)
    description: Optional[str] = Field(None, max_length=500)
    is_required: Optional[bool] = None


class ContractFieldResponse(BaseModel):
    """Schema for contract field response."""
    id: int
    contract_id: int
    key: str
    value: Optional[str]
    field_type: str
    description: Optional[str]
    is_required: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContractBase(BaseModel):
    """Base contract schema with common fields."""
    title: str = Field(..., min_length=1, max_length=255, description="Contract title")
    description: Optional[str] = Field(None, max_length=1000, description="Contract description")
    amount: Decimal = Field(..., gt=0, description="Contract amount")
    currency: str = Field(default="RUB", regex="^[A-Z]{3}$", description="Currency code")
    start_date: date = Field(..., description="Contract start date")
    end_date: Optional[date] = Field(None, description="Contract end date")
    signed_date: Optional[date] = Field(None, description="Contract signature date")
    status: str = Field(
        default="draft",
        regex="^(draft|active|completed|cancelled)$",
        description="Contract status"
    )

    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Validate that end_date is after start_date."""
        if v and 'start_date' in values and v <= values['start_date']:
            raise ValueError('End date must be after start date')
        return v


class ContractCreate(ContractBase):
    """Schema for creating a new contract."""
    client_id: int = Field(..., gt=0, description="Client ID")
    contract_number: str = Field(..., min_length=1, max_length=100, description="Contract number")

    # Критично: максимум 15 кастомных полей согласно инструкциям
    custom_fields: List[ContractFieldCreate] = Field(
        default=[],
        max_items=15,
        description="Custom fields (max 15)"
    )

    @validator('custom_fields')
    def validate_custom_fields_unique_keys(cls, v):
        """Ensure custom field keys are unique."""
        keys = [field.key for field in v]
        if len(keys) != len(set(keys)):
            raise ValueError('Custom field keys must be unique')
        return v


class ContractUpdate(BaseModel):
    """Schema for updating a contract."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    amount: Optional[Decimal] = Field(None, gt=0)
    currency: Optional[str] = Field(None, regex="^[A-Z]{3}$")
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    signed_date: Optional[date] = None
    status: Optional[str] = Field(None, regex="^(draft|active|completed|cancelled)$")
    is_active: Optional[bool] = None


class ContractResponse(ContractBase):
    """Schema for contract response."""
    id: int
    client_id: int
    contract_number: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    custom_fields: List[ContractFieldResponse] = []

    class Config:
        from_attributes = True


class ContractListResponse(BaseModel):
    """Schema for paginated contract list response."""
    contracts: List[ContractResponse]
    total: int
    skip: int
    limit: int

    class Config:
        from_attributes = True
