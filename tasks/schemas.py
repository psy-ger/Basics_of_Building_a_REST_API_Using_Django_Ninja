from ninja import Schema
from typing import Optional
from datetime import datetime


class TaskCreate(Schema):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskUpdate(Schema):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskOut(Schema):
    id: int
    owner_id: int
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    due_date: Optional[datetime]

    class Config:
        orm_mode = True


class TokenIn(Schema):
    username: str
    password: str


class TokenOut(Schema):
    token: str
