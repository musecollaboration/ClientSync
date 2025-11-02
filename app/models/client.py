"""
Client model - базовая информация о клиенте.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Index
from sqlalchemy.orm import relationship

from app.models.base import Base


class Client(Base):
    """
    Модель клиента с базовой информацией.

    Поддерживает дедупликацию через external_id - уникальный
    идентификатор из внешних систем (CRM, биллинг, поддержка).
    """
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    company = Column(String(255), nullable=True)
    source = Column(String(50), nullable=False)  # 'crm', 'billing', 'support'
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    contracts = relationship("Contract", back_populates="client", cascade="all, delete-orphan")

    # Индексы для производительности
    __table_args__ = (
        # Индекс для дедупликации по external_id
        Index('idx_clients_external_id', 'external_id'),
        # Индекс для поиска по источнику данных
        Index('idx_clients_source', 'source'),
        # Составной индекс для активных клиентов по источнику
        Index('idx_clients_active_source', 'is_active', 'source'),
        # Индекс для поиска по email
        Index('idx_clients_email', 'email'),
    )

    def __repr__(self) -> str:
        return f"<Client(id={self.id}, external_id='{self.external_id}', name='{self.name}')>"
