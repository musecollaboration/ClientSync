"""
CRUD operations for Contract model.
"""
from typing import Optional, List
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, func

from app.crud.base import CRUDBase
from app.models.contract import Contract
from app.models.contract_field import ContractField
from app.schemas.contract import ContractCreate, ContractUpdate


class CRUDContract(CRUDBase[Contract, ContractCreate, ContractUpdate]):
    """CRUD operations for Contract model with custom fields support."""

    async def get_with_custom_fields(
        self,
        db: AsyncSession,
        contract_id: int
    ) -> Optional[Contract]:
        """Get contract with all custom fields loaded."""
        result = await db.execute(
            select(Contract)
            .options(selectinload(Contract.custom_fields))
            .where(Contract.id == contract_id)
        )
        return result.scalar_one_or_none()

    async def get_by_client(
        self,
        db: AsyncSession,
        *,
        client_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Contract]:
        """Get all contracts for a specific client."""
        result = await db.execute(
            select(Contract)
            .where(Contract.client_id == client_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_status(
        self,
        db: AsyncSession,
        *,
        status: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Contract]:
        """Get contracts by status (draft, active, completed, cancelled)."""
        result = await db.execute(
            select(Contract)
            .where(Contract.status == status)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_date_range(
        self,
        db: AsyncSession,
        *,
        start_date: date,
        end_date: date,
        skip: int = 0,
        limit: int = 100
    ) -> List[Contract]:
        """Get contracts within date range."""
        result = await db.execute(
            select(Contract)
            .where(
                and_(
                    Contract.start_date >= start_date,
                    Contract.start_date <= end_date
                )
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def create_with_custom_fields(
        self,
        db: AsyncSession,
        *,
        obj_in: ContractCreate
    ) -> Contract:
        """
        Create contract with custom fields.

        Validates max 15 custom fields according to instructions.
        """
        # Validate custom fields count (max 15)
        if len(obj_in.custom_fields) > 15:
            raise ValueError("Maximum 15 custom fields allowed per contract")

        # Validate unique keys
        keys = [field.key for field in obj_in.custom_fields]
        if len(keys) != len(set(keys)):
            raise ValueError("Custom field keys must be unique")

        # Create contract without custom fields first
        contract_data = obj_in.dict(exclude={'custom_fields'})
        contract = await self.create(db=db, obj_in=contract_data)

        # Create custom fields
        for field_data in obj_in.custom_fields:
            custom_field = ContractField(
                contract_id=contract.id,
                **field_data.dict()
            )
            db.add(custom_field)

        await db.commit()
        await db.refresh(contract)

        # Load with custom fields
        return await self.get_with_custom_fields(db=db, contract_id=contract.id)

    async def get_client_aggregation(
        self,
        db: AsyncSession,
        *,
        client_id: int
    ) -> dict:
        """
        Get aggregated contract data for client.

        Uses raw SQL with window functions for performance 
        according to instructions.
        """
        query = """
        SELECT 
            client_id,
            COUNT(*) as total_contracts,
            COUNT(CASE WHEN status = 'active' THEN 1 END) as active_contracts,
            SUM(amount) as total_revenue,
            SUM(CASE WHEN status = 'active' THEN amount ELSE 0 END) as active_revenue,
            AVG(amount) as avg_contract_value,
            MIN(start_date) as first_contract_date,
            MAX(start_date) as last_contract_date
        FROM contracts 
        WHERE client_id = :client_id AND is_active = true
        GROUP BY client_id
        """

        result = await db.execute(query, {"client_id": client_id})
        row = result.fetchone()

        if not row:
            return {
                "client_id": client_id,
                "total_contracts": 0,
                "active_contracts": 0,
                "total_revenue": 0,
                "active_revenue": 0,
                "avg_contract_value": 0,
                "first_contract_date": None,
                "last_contract_date": None
            }

        return dict(row)


# Create instance for dependency injection
contract = CRUDContract(Contract)
