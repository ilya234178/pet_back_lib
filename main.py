from fastapi import FastAPI
from routers.books import router as task_router
from models.books import BooksModel
from contextlib import asynccontextmanager
from database import engine, Model # Импортируем из database.py

# ... импорты роутеров ...

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- КОД ПРИ СТАРТЕ ---
    # Мы обращаемся к движку и просим создать все таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)
    
    print("База данных готова к работе")
    
    yield  # Разделяет старт и выключение
    
    # --- КОД ПРИ ВЫКЛЮЧЕНИИ ---
    print("Выключение сервера")

# Передаем lifespan в приложение
app = FastAPI(lifespan=lifespan)
app.include_router(task_router)
