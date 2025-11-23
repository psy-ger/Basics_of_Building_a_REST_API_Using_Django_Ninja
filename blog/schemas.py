from ninja import Schema
from typing import Optional, List
from datetime import datetime


class TagSchema(Schema):
    id: int
    name: str

    class Config:
        orm_mode = True


class PostCreate(Schema):
    title: str
    body: str
    tag_ids: Optional[List[int]] = None


class PostUpdate(Schema):
    title: Optional[str] = None
    body: Optional[str] = None
    tag_ids: Optional[List[int]] = None


class PostOut(Schema):
    id: int
    author_id: int
    title: str
    body: str
    tags: List[TagSchema]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class CommentCreate(Schema):
    post_id: int
    body: str


class CommentOut(Schema):
    id: int
    post_id: int
    user_id: int
    body: str
    created_at: datetime

    class Config:
        orm_mode = True
