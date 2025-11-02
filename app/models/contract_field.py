"""
ContractField model - EAV модель для кастомных полей контрактов.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base


class ContractField(Base):
    """
    EAV модель для хранения кастомных полей контрактов.

    Каждый контракт может иметь до 15 динамических полей.
    Валидация количества полей происходит на уровне API.
    """
    __tablename__ = "contract_fields"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)

    # EAV структура
    key = Column(String(100), nullable=False)  # Название поля
    value = Column(Text, nullable=True)        # Значение (всегда текст, приведение типов в API)
    field_type = Column(String(50), default="string", nullable=False)  # string, number, date, boolean

    # Метаданные
    description = Column(String(500), nullable=True)  # Описание поля
    is_required = Column(String(10), default="false", nullable=False)  # "true"/"false" as string

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    contract = relationship("Contract", back_populates="custom_fields")

    # Ограничения и индексы
    __table_args__ = (
        # Уникальность пары (contract_id, key) - один ключ на контракт
        UniqueConstraint('contract_id', 'key', name='uq_contract_field_key'),

        # Критичный индекс для поиска кастомных полей - согласно инструкциям
        Index('idx_contract_fields_contract_key', 'contract_id', 'key'),

        # Индекс для поиска по типу поля
        Index('idx_contract_fields_type', 'field_type'),

        # Индекс для полнотекстового поиска по значению
        Index('idx_contract_fields_value', 'value'),
    )

    def __repr__(self) -> str:
        return f"<ContractField(contract_id={self.contract_id}, key='{self.key}', value='{self.value}')>"
