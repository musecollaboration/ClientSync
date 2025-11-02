"""
CRUD operations for Client model.
"""
from typing import Optional, List, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_

from app.crud.base import CRUDBase
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate


class CRUDClient(CRUDBase[Client, ClientCreate, ClientUpdate]):
    """CRUD operations for Client model."""

    async def get_by_external_id(
        self,
        db: AsyncSession,
        *,
        external_id: str
    ) -> Optional[Client]:
        """Get client by external_id for deduplication."""
        result = await db.execute(
            select(Client).where(Client.external_id == external_id)
        )
        return result.scalar_one_or_none()

    async def get_by_source(
        self,
        db: AsyncSession,
        *,
        source: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Client]:
        """Get clients by data source (crm, billing, support)."""
        result = await db.execute(
            select(Client)
            .where(Client.source == source)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_active_clients(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[Client]:
        """Get only active clients."""
        result = await db.execute(
            select(Client)
            .where(Client.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def search_by_name_or_email(
        self,
        db: AsyncSession,
        *,
        search_term: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Client]:
        """Search clients by name or email."""
        search_pattern = f"%{search_term}%"
        result = await db.execute(
            select(Client)
            .where(
                and_(
                    Client.is_active == True,
                    (Client.name.ilike(search_pattern) |
                     Client.email.ilike(search_pattern))
                )
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def create_or_update_by_external_id(
        self,
        db: AsyncSession,
        *,
        obj_in: ClientCreate
    ) -> Client:
        """
        Create new client or update existing by external_id.
        Implements deduplication logic according to instructions.
        """
        # Try to find existing client
        existing_client = await self.get_by_external_id(
            db=db,
            external_id=obj_in.external_id
        )

        if existing_client:
            # Update existing client (ON CONFLICT ... DO UPDATE pattern)
            update_data = obj_in.dict(exclude={'external_id'})
            return await self.update(
                db=db,
                db_obj=existing_client,
                obj_in=update_data
            )
        else:
            # Create new client
            return await self.create(db=db, obj_in=obj_in)


# Create instance for dependency injection
client = CRUDClient(Client)
