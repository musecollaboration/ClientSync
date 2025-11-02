"""
Common response schemas.
"""
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str
    timestamp: str
    version: str
    environment: str
    database: str
    redis: str


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str


class SuccessResponse(BaseModel):
    """Standard success response schema."""
    success: bool = Field(True, description="Operation success status")
    message: str = Field(..., description="Success message")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class PaginationParams(BaseModel):
    """Pagination parameters schema."""
    skip: int = Field(0, ge=0, description="Number of records to skip")
    limit: int = Field(100, ge=1, le=1000, description="Maximum number of records to return")


class PaginatedResponse(BaseModel):
    """Paginated response wrapper."""
    total: int = Field(..., description="Total number of records")
    count: int = Field(..., description="Number of records in current page")
    skip: int = Field(..., description="Number of records skipped")
    limit: int = Field(..., description="Maximum records per page")
    message: str
    details: Optional[dict[str, Any]] = None


class SuccessResponse(BaseModel):
    """Generic success response schema."""
    success: bool = True
    message: str
    data: Optional[dict[str, Any]] = None
