from ninja import Schema
from typing import Optional, List
from datetime import datetime


class ServerCreate(Schema):
    name: str
    host: str


class ServerOut(Schema):
    id: int
    owner_id: int
    name: str
    host: str
    is_online: bool
    created_at: datetime

    class Config:
        orm_mode = True


class MetricCreate(Schema):
    name: str
    value: float


class MetricOut(Schema):
    id: int
    server_id: int
    name: str
    value: float
    created_at: datetime

    class Config:
        orm_mode = True


class AlertOut(Schema):
    id: int
    server_id: int
    metric_name: str
    value: float
    threshold: float
    acknowledged: bool
    created_at: datetime

    class Config:
        orm_mode = True
