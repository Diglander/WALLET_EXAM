# app/database.py

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# 1. Загружаем секреты из файла .env
load_dotenv()

# 2. Читаем адрес нашей базы данных
DATABASE_URL = os.getenv("DATABASE_URL")

# 3. Создаём "двигатель" для подключения к базе
engine = create_engine(DATABASE_URL)

# 4. Создаём "фабрику" сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 5. Создаём базовый класс для наших моделей
Base = declarative_base()

# 6. Функция-помощник для раздачи сессий
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()