# app/main.py

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from decimal import Decimal
from sqlalchemy.orm import Session
from typing import Literal
from uuid import UUID

from .database import engine, get_db
from .models import Base, Wallet

# Создаём таблицы
Base.metadata.create_all(bind=engine)

# === СХЕМЫ ДАННЫХ (контракты) ===
class OperationRequest(BaseModel):
    operation_type: Literal["DEPOSIT", "WITHDRAW"]  # Только эти 2 значения!
    amount: Decimal = Field(gt=0)       # Больше 0, меньше миллиона

class WalletResponse(BaseModel):
    id: UUID
    balance: Decimal
    class Config:
        from_attributes = True  # Для конвертации из SQLAlchemy

# === ПРИЛОЖЕНИЕ ===
app = FastAPI()

# Создать кошелек
@app.post("/api/v1/wallets", response_model=WalletResponse)
def create_wallet(db: Session = Depends(get_db)):
    wallet = Wallet()
    db.add(wallet)
    db.commit()
    db.refresh(wallet)
    return wallet

# Получить баланс
@app.get("/api/v1/wallets/{wallet_id}", response_model=WalletResponse)
def get_balance(wallet_id: UUID, db: Session = Depends(get_db)):
    wallet = db.query(Wallet).filter(Wallet.id == wallet_id).first()
    if not wallet:
        raise HTTPException(404, "Wallet not found")
    return wallet

# Операция с кошельком
@app.post("/api/v1/wallets/{wallet_id}/operation", response_model=WalletResponse)
def operation(wallet_id: UUID, req: OperationRequest, db: Session = Depends(get_db)):
    # Блокируем строку
    wallet = db.query(Wallet).filter(
        Wallet.id == wallet_id
    ).with_for_update().first()
    
    if not wallet:
        wallet = Wallet(id=wallet_id, balance=0)
        db.add(wallet)
        db.flush()
    
    if req.operation_type == "WITHDRAW":
        if wallet.balance < req.amount:
            db.rollback()
            raise HTTPException(400, "Недостаточно средств")
        wallet.balance -= req.amount
    if req.operation_type == "DEPOSIT":
        wallet.balance += req.amount
    
    db.commit()
    db.refresh(wallet)
    return wallet