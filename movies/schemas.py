from ninja import Schema
from typing import Optional, List
from datetime import date, datetime


class GenreSchema(Schema):
    id: int
    name: str

    class Config:
        orm_mode = True


class MovieCreate(Schema):
    title: str
    description: Optional[str] = None
    release_date: Optional[date] = None
    genre_ids: Optional[List[int]] = None


class MovieUpdate(Schema):
    title: Optional[str] = None
    description: Optional[str] = None
    release_date: Optional[date] = None
    genre_ids: Optional[List[int]] = None
    rating: Optional[float] = None


class MovieOut(Schema):
    id: int
    owner_id: int
    title: str
    description: Optional[str]
    release_date: Optional[date]
    genres: List[GenreSchema]
    rating: float
    created_at: datetime

    class Config:
        orm_mode = True


class ReviewCreate(Schema):
    movie_id: int
    score: int
    comment: Optional[str] = None


class ReviewOut(Schema):
    id: int
    movie_id: int
    user_id: int
    score: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
