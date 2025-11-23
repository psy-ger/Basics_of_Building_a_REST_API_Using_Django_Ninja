from ninja import Schema
from typing import Optional, List
from datetime import datetime


class StudentCreate(Schema):
    full_name: str
    email: str


class StudentOut(Schema):
    id: int
    user_id: Optional[int]
    full_name: str
    email: str
    created_at: datetime

    class Config:
        orm_mode = True


class CourseCreate(Schema):
    title: str
    description: Optional[str] = None
    credits: Optional[int] = 3


class CourseOut(Schema):
    id: int
    title: str
    description: Optional[str]
    credits: int
    created_at: datetime

    class Config:
        orm_mode = True


class EnrollmentCreate(Schema):
    student_id: int
    course_id: int


class EnrollmentOut(Schema):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime

    class Config:
        orm_mode = True


class GradeCreate(Schema):
    enrollment_id: int
    name: str
    score: float
    max_score: Optional[float] = 100.0


class GradeOut(Schema):
    id: int
    enrollment_id: int
    name: str
    score: float
    max_score: float
    created_at: datetime

    class Config:
        orm_mode = True


class CourseAverageOut(Schema):
    course_id: int
    average: Optional[float]
