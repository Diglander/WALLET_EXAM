# test_endpoints.py

import pytest
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from decimal import Decimal
import uuid
import threading
from concurrent.futures import ThreadPoolExecutor

from app.main import app
from app.database import Base, get_db
from app.models import Wallet

# === НАСТРОЙКА POSTGRESQL ДЛЯ ТЕСТОВ ===
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL"
)

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def client():
    """Создаёт чистую БД для каждого теста"""
    Base.metadata.drop_all(bind=engine)  # Удаляем все таблицы
    Base.metadata.create_all(bind=engine)  # Создаём заново
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)  # Очищаем после теста


# === ТЕСТ 1: СОЗДАНИЕ КОШЕЛЬКА ===
def test_create_wallet(client):
    """Проверка POST /api/v1/wallets"""
    
    response = client.post("/api/v1/wallets")
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "balance" in data
    assert Decimal(data["balance"]) == 0
    print(f"Создан кошелек: {data['id']}")


# === ТЕСТ 2: ПОЛУЧЕНИЕ БАЛАНСА ===
def test_get_balance(client):
    """Проверка GET /api/v1/wallets/{id}"""
    
    # Создаём кошелек
    create_response = client.post("/api/v1/wallets")
    wallet_id = create_response.json()["id"]
    
    # Получаем баланс
    response = client.get(f"/api/v1/wallets/{wallet_id}")
    
    assert response.status_code == 200
    assert response.json()["id"] == wallet_id
    assert Decimal(response.json()["balance"]) == 0
    print(f"✅ Получен баланс кошелька {wallet_id}: 0")


# === ТЕСТ 3: ПОПОЛНЕНИЕ (DEPOSIT) ===
def test_deposit(client):
    """Проверка операции DEPOSIT"""
    
    # Создаём кошелек
    create_response = client.post("/api/v1/wallets")
    wallet_id = create_response.json()["id"]
    
    # Пополняем на 100.50
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100.50"}
    )
    
    assert response.status_code == 200
    assert Decimal(response.json()["balance"]) == Decimal("100.50")
    print(f"✅ Пополнение на 100.50 успешно")


# === ТЕСТ 4: СНЯТИЕ (WITHDRAW) ===
def test_withdraw(client):
    """Проверка операции WITHDRAW"""
    
    # Создаём кошелек и пополняем
    create_response = client.post("/api/v1/wallets")
    wallet_id = create_response.json()["id"]
    
    client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100"}
    )
    
    # Снимаем 30
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": "30"}
    )
    
    assert response.status_code == 200
    assert Decimal(response.json()["balance"]) == Decimal("70")
    
    # Проверяем случай недостатка средств
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": "100"}
    )
    assert response.status_code == 400  # Недостаточно средств
    print(f"✅ Снятие работает, защита от овердрафта активна")


# === ТЕСТ 5: КОНКУРЕНТНЫЕ ПОПОЛНЕНИЯ ===
def test_concurrent_deposits(client):
    """Проверка параллельных пополнений"""
    
    # Создаём кошелек
    create_response = client.post("/api/v1/wallets")
    wallet_id = create_response.json()["id"]
    
    # Функция для потока
    def deposit():
        return client.post(
            f"/api/v1/wallets/{wallet_id}/operation",
            json={"operation_type": "DEPOSIT", "amount": "10"}
        )
    
    # Запускаем 10 параллельных пополнений по 10
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(deposit) for _ in range(10)]
        results = [f.result() for f in futures]
    
    # Все должны быть успешными
    assert all(r.status_code == 200 for r in results)
    
    # Проверяем итоговый баланс (должно быть 100)
    final_response = client.get(f"/api/v1/wallets/{wallet_id}")
    assert Decimal(final_response.json()["balance"]) == Decimal("100")
    print(f"✅ 10 параллельных пополнений = баланс 100")


# === ТЕСТ 6: КОНКУРЕНТНЫЕ СНЯТИЯ ===
def test_concurrent_withdrawals(client):
    """Проверка параллельных снятий с защитой от гонки"""
    
    # Создаём кошелек с балансом 100
    create_response = client.post("/api/v1/wallets")
    wallet_id = create_response.json()["id"]
    
    client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": "100"}
    )
    
    # Функция для потока
    def withdraw():
        return client.post(
            f"/api/v1/wallets/{wallet_id}/operation",
            json={"operation_type": "WITHDRAW", "amount": "30"}
        )
    
    # Запускаем 5 параллельных снятий по 30 (всего 150, но есть только 100)
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(withdraw) for _ in range(5)]
        results = [f.result() for f in futures]
    
    # Подсчитываем успешные и неуспешные
    successful = sum(1 for r in results if r.status_code == 200)
    failed = sum(1 for r in results if r.status_code == 400)
    
    # Должно быть ровно 3 успешных (90) и 2 неуспешных
    assert successful == 3  # 3 * 30 = 90 (меньше 100)
    assert failed == 2      # не хватило денег
    
    # Проверяем остаток (100 - 90 = 10)
    final_response = client.get(f"/api/v1/wallets/{wallet_id}")
    assert Decimal(final_response.json()["balance"]) == Decimal("10")

    print(f"✅ Из 5 попыток снять по 30: 3 успешно, 2 отклонено, остаток 10")
