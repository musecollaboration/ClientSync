"""
Contract model - контракты с поддержкой кастомных полей.
"""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Column, Integer, String, DateTime, Date, Numeric, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.models.base import Base


class Contract(Base):
    """
    Модель контракта с поддержкой до 15 кастомных полей.

    Основные поля хранятся в этой таблице, динамические поля -
    в отдельной таблице ContractField через EAV архитектуру.
    """
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)

    # Основные поля контракта
    contract_number = Column(String(100), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
    amount = Column(Numeric(15, 2), nullable=False)  # Сумма контракта
    currency = Column(String(3), default="RUB", nullable=False)

    # Даты контракта
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    signed_date = Column(Date, nullable=True)

    # Статус и метаданные
    status = Column(String(50), default="draft", nullable=False)  # draft, active, completed, cancelled
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    client = relationship("Client", back_populates="contracts")
    custom_fields = relationship("ContractField", back_populates="contract", cascade="all, delete-orphan")

    # Индексы для производительности согласно инструкциям
    __table_args__ = (
        # Индекс для поиска контрактов клиента
        Index('idx_contracts_client_id', 'client_id'),
        # Составной индекс для временных запросов - критично для агрегации
        Index('idx_contracts_client_start', 'client_id', 'start_date'),
        # Индекс для поиска по статусу
        Index('idx_contracts_status', 'status'),
        # Индекс для активных контрактов
        Index('idx_contracts_active', 'is_active'),
        # Индекс для поиска по номеру контракта
        Index('idx_contracts_number', 'contract_number'),
        # Составной индекс для агрегации по периодам
        Index('idx_contracts_period', 'start_date', 'end_date', 'status'),
    )

    def __repr__(self) -> str:
        return f"<Contract(id={self.id}, number='{self.contract_number}', client_id={self.client_id})>"
