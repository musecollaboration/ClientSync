"""
Client API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.crud import client as crud_client
from app.schemas.client import ClientResponse, ClientCreate, ClientUpdate, ClientSummary
from app.schemas.common import SuccessResponse

router = APIRouter()


@router.get("/", response_model=List[ClientResponse])
async def list_clients(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    source: Optional[str] = Query(None, regex="^(crm|billing|support)$", description="Filter by data source"),
    active_only: bool = Query(True, description="Show only active clients"),
    search: Optional[str] = Query(None, min_length=3, description="Search by name or email"),
    db: AsyncSession = Depends(get_db)
):
    """
    List clients with filtering and pagination.

    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return  
    - **source**: Filter by data source (crm, billing, support)
    - **active_only**: Show only active clients
    - **search**: Search by name or email (minimum 3 characters)
    """
    try:
        if search:
            # Search by name or email
            clients = await crud_client.search_by_name_or_email(
                db=db, search_term=search, skip=skip, limit=limit
            )
        elif source:
            # Filter by source
            clients = await crud_client.get_by_source(
                db=db, source=source, skip=skip, limit=limit
            )
        elif active_only:
            # Active clients only
            clients = await crud_client.get_active_clients(
                db=db, skip=skip, limit=limit
            )
        else:
            # All clients
            clients = await crud_client.get_multi(
                db=db, skip=skip, limit=limit
            )

        return clients

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving clients: {str(e)}")


@router.post("/", response_model=ClientResponse, status_code=201)
async def create_client(
    client_data: ClientCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new client with deduplication by external_id.

    If a client with the same external_id exists, it will be updated instead.
    This implements the "ON CONFLICT DO UPDATE" pattern from the instructions.
    """
    try:
        client = await crud_client.create_or_update_by_external_id(
            db=db, obj_in=client_data
        )
        return client

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating client: {str(e)}")


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific client by ID."""
    client = await crud_client.get(db=db, id=client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@router.put("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an existing client."""
    client = await crud_client.get(db=db, id=client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    try:
        updated_client = await crud_client.update(
            db=db, db_obj=client, obj_in=client_data
        )
        return updated_client

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error updating client: {str(e)}")


@router.delete("/{client_id}", response_model=SuccessResponse)
async def delete_client(
    client_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a client (soft delete by setting is_active=False)."""
    client = await crud_client.get(db=db, id=client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    try:
        # Soft delete - set is_active to False
        await crud_client.update(
            db=db,
            db_obj=client,
            obj_in={"is_active": False}
        )

        return SuccessResponse(
            message=f"Client {client_id} has been deactivated successfully"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error deleting client: {str(e)}")


@router.get("/{client_id}/summary", response_model=ClientSummary)
async def get_client_summary(
    client_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get aggregated summary for a client.

    Returns comprehensive analytics including:
    - Total and active contracts count
    - Revenue metrics (total, active, average)
    - Contract date ranges
    - Status distribution

    Uses optimized SQL with window functions for performance.
    """
    # First check if client exists
    client = await crud_client.get(db=db, id=client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    try:
        # Import here to avoid circular imports
        from app.crud.contract import contract as crud_contract

        # Get aggregated data using optimized SQL
        aggregation_data = await crud_contract.get_client_aggregation(
            db=db, client_id=client_id
        )

        # Enhance with client info
        summary = ClientSummary(
            client_id=client.id,
            client_name=client.name,
            total_contracts=aggregation_data.get("total_contracts", 0),
            active_contracts=aggregation_data.get("active_contracts", 0),
            total_revenue=float(aggregation_data.get("total_revenue", 0)),
            active_revenue=float(aggregation_data.get("active_revenue", 0)),
            avg_contract_value=float(aggregation_data.get("avg_contract_value", 0)),
            first_contract_date=aggregation_data.get("first_contract_date"),
            last_contract_date=aggregation_data.get("last_contract_date"),
            contract_statuses={}  # TODO: Implement status distribution
        )

        return summary

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")
