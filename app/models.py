# app/models.py
import uuid  #для генерации UUID
from sqlalchemy import Column, Numeric
# Column - создает колонку

# Специальный импорт для PostgreSQL
from sqlalchemy.dialects.postgresql import UUID
from .database import Base
# UUID - специальный тип данных PostgreSQL

class Wallet(Base):
    __tablename__ = "wallets"
    
    # Уникальный идентификатор
    id = Column(
        UUID(as_uuid=True),  # Тип: UUID, работаем как с Python UUID
        primary_key=True,     # Это главный ключ
        default=uuid.uuid4    # Автоматически генерировать новый UUID
    )
    
    # Баланс кошелька  
    balance = Column(
        Numeric(20, 2),      #20 чисел, 2 знака после запятой
        nullable=False,       # Не может быть пустым
        default=0            # По умолчанию 0
    )