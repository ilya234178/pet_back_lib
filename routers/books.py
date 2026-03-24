from fastapi import APIRouter, HTTPException, status
from database import SessionDep
from repository.books import BookRepository
from schemas.books import SBookAdd, SBook, SBookUpdate

router = APIRouter(prefix="/books", tags=["Книги"])

@router.get("", response_model=list[SBook])
async def get_books(session: SessionDep):
    """Возвращает все книги"""
    repo = BookRepository(session)
    books = await repo.find_all()
    return books

@router.get("/{book_id}", response_model=SBook)
async def get_one_book(book_id: int, session:SessionDep):
    """Возвращает книгу по id"""
    repo = BookRepository(session)
    book = await repo.find_by_id(book_id)

    if not book:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail=f"Book with {book_id} not found"
        )
    return book

@router.post("", response_model=SBook, status_code=status.HTTP_201_CREATED)
async def create_book(book:SBookAdd, session: SessionDep):
    """Создаем новую книгу в базе"""
    repo = BookRepository(session)

    try:
        new_book = await repo.add_one(book)
        return new_book
    except Exception as e:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create book: {str(e)}"
        )
    
@router.put("/{book_id}", response_model=SBook)
async def update_book_complete(book_id: int, update_book:SBookAdd, session:SessionDep):
    """Полностью заменяет задачу с указанным id"""
    repo = BookRepository(session)

    exists = await repo.exists(book_id)
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with {book_id} not found"
        )
    book = await repo.update_complete(book_id, update_book)
    return book

@router.patch("/{book_id}", response_model=SBook)
async def update_book_partial(book_id: int, update_book: SBookUpdate, session:SessionDep):
    """Частично обновзяет книгу, только переданные поля"""
    repo = BookRepository(session)

    update_data = update_book.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    book = await repo.update_one(book_id, update_book)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    return book

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, session:SessionDep):
    """Удаляет задачу по id"""
    repo = BookRepository(session)
    deleted = await repo.delete_one(book_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    return None