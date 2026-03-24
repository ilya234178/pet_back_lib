from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from models.books import BooksModel
from schemas.books import SBookAdd, SBook
from repository.base import BaseRepository

class BookRepository(BaseRepository[BooksModel, SBookAdd, SBook]):
    """Репозиторий для работы с задачами"""

    def __init__(self, session: AsyncSession):
        super().__init__(session, BooksModel)

    #специфичные для задач методы
    async def find_by_author_title_year(
        self,
        author: Optional[str] = None,
        title: Optional[str] = None,
        year: Optional[int] = None,
        #is_read: Optional[bool] = False
    ) -> List[BooksModel]:
        """Найти книги по автору, названию и году"""
        conditions = []
        
        if author is not None:
            conditions.append(self.model.author == author)
        if title is not None:
            conditions.append(self.model.title == title)
        if year is not None:
            conditions.append(self.model.year == year)
        
        query = select(self.model)
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def update_complete(self, book_id: int, book_data: SBookAdd) -> Optional[BooksModel]:
        """Полностью заменить книгу(все поля)"""
        try:
            book = await self.find_by_id(book_id)
            if not book:
                return None
            
            update_data = book_data.model_dump()
            for key, value in update_data.items():
                setattr(book, key, value)

            await self.session.commit()
            await self.session.refresh(book)
            return book
        except Exception as e:
            await self.session.rollback()
            return e