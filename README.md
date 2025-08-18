# 💳 Wallet API

Высокопроизводительный REST API для управления электронными кошельками с защитой от race conditions.

❗❗❗

Обратите внимание, что .env не находится в .gitignore для облегчения демонстрации работы сервиса.
В любом другом случае пароли хранятся в защищенной среде .env.

❗❗❗

## 🚀 Быстрый старт

```bash
# Клонируйте репозиторий
git clone https://github.com/Diglander/WALLET_EXAM.git && cd WALLET_EXAM

# Запустите через Docker Compose
docker-compose up -d

# Теперь API доступен на http://localhost:8000

## 🛑 Остановка сервиса
docker-compose down        # Остановить
docker-compose down -v     # Остановить и удалить данные
```

## 🛠 Технологический стек

- **FastAPI** - веб-фреймворк
- **PostgreSQL** - SQL-БД
- **SQLAlchemy** - ORM с поддержкой транзакций
- **Alembic** - миграции базы данных
- **Docker** - контейнеризация
- **Pytest** - тестирование

## 📋 API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| `POST` | `/api/v1/wallets` | Создать новый кошелёк |
| `GET` | `/api/v1/wallets/{id}` | Получить баланс |
| `POST` | `/api/v1/wallets/{id}/operation` | Пополнение/снятие |

## 🎯 Примеры использования

### 🌐 Вариант 1: Swagger UI (Рекомендуется)

1. Откройте в браузере: http://localhost:8000/docs
2. Используйте интерактивный интерфейс для тестирования API

<img width="984" height="570" alt="image" src="https://github.com/user-attachments/assets/dd51439a-221f-45e9-b3b7-e41703a3eb2a" />


### 💻 Вариант 2: cURL (Консоль)

```bash
# 1. Создать новый кошелёк
curl -X POST http://localhost:8000/api/v1/wallets
# Ответ: {"id":"3fa85f64-5717-4562-b3fc-2c963f66afa6","balance":"0.00"}

# 2. Пополнить кошелёк на 100.50
curl -X POST http://localhost:8000/api/v1/wallets/3fa85f64-5717-4562-b3fc-2c963f66afa6/operation \
  -H "Content-Type: application/json" \
  -d '{"operation_type": "DEPOSIT", "amount": "100.50"}'
# Ответ: {"id":"3fa85f64-5717-4562-b3fc-2c963f66afa6","balance":"100.50"}

# 3. Снять 30.00
curl -X POST http://localhost:8000/api/v1/wallets/3fa85f64-5717-4562-b3fc-2c963f66afa6/operation \
  -H "Content-Type: application/json" \
  -d '{"operation_type": "WITHDRAW", "amount": "30.00"}'
# Ответ: {"id":"3fa85f64-5717-4562-b3fc-2c963f66afa6","balance":"70.50"}

# 4. Проверить баланс
curl http://localhost:8000/api/v1/wallets/3fa85f64-5717-4562-b3fc-2c963f66afa6
# Ответ: {"id":"3fa85f64-5717-4562-b3fc-2c963f66afa6","balance":"70.50"}
```

### 🔧 Вариант 3: Postman

1. Импортируйте OpenAPI схему (генерируется FastAPI автоматически): http://localhost:8000/openapi.json
2. Используйте готовую коллекцию для тестирования


## 🔧 Локальная разработка

```bash
# Установите зависимости
pip install -r requirements.txt

# Запустите PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:13

# Примените миграции
alembic upgrade head

# Запустите сервер
uvicorn app.main:app --reload
```

## 🧪 Тестирование

```bash
# Запустите все тесты
pytest test_endpoints.py -v

```

## 📦 Структура проекта

```
wallet-api/
├── app/
│   ├── main.py          # FastAPI приложение
│   ├── models.py         # SQLAlchemy модели
│   └── database.py       # Подключение к БД
├── alembic/              # Миграции
├── test_endpoints.py     # Тесты
├── docker-compose.yml    # Оркестрация контейнеров
├── Dockerfile           # Образ приложения
└── requirements.txt     # Зависимости
```
