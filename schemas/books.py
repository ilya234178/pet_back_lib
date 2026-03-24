from pydantic import BaseModel, ConfigDict, Field

class SBookAdd(BaseModel):
    title: str
    author: str
    year: int
    pages: int = Field(ge=10)
    is_read: bool = False

class SBook(SBookAdd):
    id: int

class SBookUpdate(BaseModel):
    """Схема для обновления задачи (все поля необязательные)"""
    title: str | None = None
    author: str | None = None
    year: int | None = None
    pages: int | None = None

model_config = ConfigDict(from_attributes=True)