from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from django.db.models import Avg, F, FloatField
from . import models
from .schemas import (
    StudentCreate, StudentOut, CourseCreate, CourseOut,
    EnrollmentCreate, EnrollmentOut, GradeCreate, GradeOut, CourseAverageOut
)
from tasks.api import get_current_user

router = Router()


@router.post('/students/', response=StudentOut)
def create_student(request: Any, data: StudentCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = models.Student.objects.create(
        user=user, full_name=data.full_name, email=data.email)
    return StudentOut.from_orm(s)


@router.get('/students/', response=List[StudentOut])
def list_students(request: Any, authorization: Optional[str] = Header(None)) -> List[StudentOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Student.objects.all()
    return [StudentOut.from_orm(s) for s in qs]


@router.get('/students/{student_id}/', response=StudentOut)
def get_student(request: Any, student_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Student, pk=student_id)
    return StudentOut.from_orm(s)


@router.put('/students/{student_id}/', response=StudentOut)
def update_student(request: Any, student_id: int, data: StudentCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Student, pk=student_id)
    s.full_name = data.full_name
    s.email = data.email
    s.save()
    return StudentOut.from_orm(s)


@router.delete('/students/{student_id}/')
def delete_student(request: Any, student_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Student, pk=student_id)
    s.delete()
    return {'ok': True}


@router.post('/courses/', response=CourseOut)
def create_course(request: Any, data: CourseCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    # anyone authenticated can create course here; can restrict to staff if desired
    c = models.Course.objects.create(
        title=data.title, description=data.description or '', credits=data.credits)
    return CourseOut.from_orm(c)


@router.get('/courses/', response=List[CourseOut])
def list_courses(request: Any, authorization: Optional[str] = Header(None)) -> List[CourseOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Course.objects.all()
    return [CourseOut.from_orm(c) for c in qs]


@router.get('/courses/{course_id}/', response=CourseOut)
def get_course(request: Any, course_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    c = get_object_or_404(models.Course, pk=course_id)
    return CourseOut.from_orm(c)


@router.put('/courses/{course_id}/', response=CourseOut)
def update_course(request: Any, course_id: int, data: CourseCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    c = get_object_or_404(models.Course, pk=course_id)
    c.title = data.title
    c.description = data.description or ''
    c.credits = data.credits
    c.save()
    return CourseOut.from_orm(c)


@router.delete('/courses/{course_id}/')
def delete_course(request: Any, course_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    c = get_object_or_404(models.Course, pk=course_id)
    c.delete()
    return {'ok': True}


@router.post('/enroll/', response=EnrollmentOut)
def enroll_student(request: Any, data: EnrollmentCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    student = get_object_or_404(models.Student, pk=data.student_id)
    course = get_object_or_404(models.Course, pk=data.course_id)
    enrollment, created = models.Enrollment.objects.get_or_create(
        student=student, course=course)
    return EnrollmentOut.from_orm(enrollment)


@router.post('/grades/', response=GradeOut)
def add_grade(request: Any, data: GradeCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    enrollment = get_object_or_404(models.Enrollment, pk=data.enrollment_id)
    grade = models.Grade.objects.create(
        enrollment=enrollment, name=data.name, score=data.score, max_score=data.max_score)
    return GradeOut.from_orm(grade)


@router.get('/courses/{course_id}/average/', response=CourseAverageOut)
def course_average(request: Any, course_id: int, authorization: Optional[str] = Header(None)) -> CourseAverageOut:
    user = get_current_user(authorization)
    if not user:
        return {'course_id': course_id, 'average': None}
    # compute average: for each grade, normalize score/max_score then average
    grades = models.Grade.objects.filter(enrollment__course_id=course_id)
    if not grades.exists():
        return CourseAverageOut(course_id=course_id, average=None)
    # compute average percentage
    avg = grades.aggregate(avg_percent=Avg(
        F('score') / F('max_score'), output_field=FloatField()))
    val = avg.get('avg_percent')
    # convert to 0-100 percentage
    if val is None:
        return CourseAverageOut(course_id=course_id, average=None)
    return CourseAverageOut(course_id=course_id, average=float(val * 100.0))
