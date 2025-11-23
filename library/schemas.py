from ninja import Schema
from typing import Optional, List
from datetime import datetime


class AuthorOut(Schema):
    id: int
    name: str

    class Config:
        orm_mode = True


class GenreOut(Schema):
    id: int
    name: str

    class Config:
        orm_mode = True


class BookCreate(Schema):
    title: str
    description: Optional[str] = None
    author_ids: Optional[List[int]] = None
    genre_ids: Optional[List[int]] = None
    total_count: int = 1


class BookUpdate(Schema):
    title: Optional[str] = None
    description: Optional[str] = None
    author_ids: Optional[List[int]] = None
    genre_ids: Optional[List[int]] = None
    total_count: Optional[int] = None


class BookOut(Schema):
    id: int
    title: str
    description: Optional[str]
    authors: List[AuthorOut]
    genres: List[GenreOut]
    total_count: int
    available_count: int
    created_at: datetime

    class Config:
        orm_mode = True


class RentalCreate(Schema):
    book_id: int
    days: Optional[int] = 14


class RentalOut(Schema):
    id: int
    user_id: int
    book_id: int
    rented_at: datetime
    due_date: Optional[datetime]
    returned_at: Optional[datetime]
    status: str

    class Config:
        orm_mode = True
