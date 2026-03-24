from typing import Generic, TypeVar, Type, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from pydantic import BaseModel

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Базовый репозиторий с CRUD операциями"""
    def __init__(self, session: AsyncSession, model: Type[ModelType]):
        self.session = session
        self.model = model  
    
    async def find_all(self) -> List[ModelType]:
        """Найти все книги"""
        try:
            query = select(self.model)
            result = await self.session.execute(query)
            return result.scalars().all()
        except SQLAlchemyError as e:
            raise e
        
    async def find_by_id(self, id:int) -> Optional[ModelType]:
        """Найти книгу по id"""
        try:
            return await self.session.get(self.model, id)
        except SQLAlchemyError as e:
            return e
        
    async def add_one(self, data: CreateSchemaType) -> ModelType:
        """Добавить одну книгу"""
        try:
            instance = self.model(**data.model_dump())
            self.session.add(instance)
            await self.session.commit()
            await self.session.refresh(instance)
            return instance
        except SQLAlchemyError as e:
            await self.session.rollback()
            return e
        
    async def update_one(self, id: int, data: UpdateSchemaType) -> Optional[ModelType]:
        """Обновить запись"""
        try:
            instance = await self.find_by_id(id)
            if not instance:
                return None
            
            update_data = data.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(instance, key, value)
            
            await self.session.commit()
            await self.session.refresh(instance)
            return instance
        except SQLAlchemyError as e:
            await self.session.rollback()
            return e
        
    async def delete_one(self, id: int) ->bool:
        """Удалить книгу"""
        try:
            instance = await self.find_by_id(id)
            if not instance:
                return False
            await self.session.delete(instance)
            await self.session.commit()
            return True
        except SQLAlchemyError as e:
            await self.session.rollback()
            return e
        
    async def exists(self, id: int) -> bool:
        instance = await self.find_by_id(id)
        return instance is not None
