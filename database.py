# database.py
from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass

# 1. Настройка URL для SQLite (асинхронный драйвер aiosqlite)
DATABASE_URL = "sqlite+aiosqlite:///books.db"

# 2. Создание движка (Engine)
engine = create_async_engine(
    DATABASE_URL,
    echo=True  # полезно для отладки SQL запросов (можно убрать в production)
)

# 3. Фабрика сессий (Session Factory)
new_session = async_sessionmaker(
    engine, 
    expire_on_commit=False  # предотвращает устаревание объектов после коммита
)

# 4. Базовый класс моделей
class Model(MappedAsDataclass, DeclarativeBase):
    """Базовый класс для всех моделей SQLAlchemy"""
    pass

# 5. Зависимость для получения сессии БД
async def get_db():
    """Генератор сессий для FastAPI Depends"""
    async with new_session() as session:
        try:
            yield session
        finally:
            # Сессия автоматически закроется после завершения запроса
            pass

# 6. Тип для зависимости сессии (используется в роутерах)
SessionDep = Annotated[AsyncSession, Depends(get_db)]


# 7. Функция для создания таблиц (вызывать при старте приложения)
async def init_db():
    """Создает все таблицы в базе данных"""
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)


# 8. Функция для удаления всех таблиц (для тестов)
async def drop_db():
    """Удаляет все таблицы из базы данных"""
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.drop_all)