from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate
from . import models
from .schemas import TaskCreate, TaskOut, TaskUpdate, TokenIn, TokenOut

router = Router()


def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[Any]:
    if not authorization:
        return None
    # Expect header: Token <key>
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != 'token':
        return None
    key = parts[1]
    try:
        token = models.APIToken.objects.select_related('user').get(key=key)
        return token.user
    except models.APIToken.DoesNotExist:
        return None


@router.post('/auth/token/', response=TokenOut)
def obtain_token(request: Any, data: TokenIn) -> Any:
    user = authenticate(username=data.username, password=data.password)
    if not user:
        return {'token': ''}
    token, _ = models.APIToken.objects.get_or_create(user=user)
    return {'token': token.key}


@router.post('/tasks/', response=TaskOut)
def create_task(request: Any, data: TaskCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    task = models.Task.objects.create(
        owner=user,
        title=data.title,
        description=data.description or '',
        due_date=data.due_date,
    )
    return TaskOut.from_orm(task)


@router.get('/tasks/', response=List[TaskOut])
def list_tasks(request: Any,
               status: Optional[str] = Query(None),
               sort_by: Optional[str] = Query('created_at'),
               order: Optional[str] = Query('desc'),
               authorization: Optional[str] = Header(None)) -> List[TaskOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Task.objects.filter(owner=user)
    if status:
        qs = qs.filter(status=status)
    if sort_by not in ('created_at', 'due_date'):
        sort_by = 'created_at'
    prefix = '-' if order == 'desc' else ''
    qs = qs.order_by(f'{prefix}{sort_by}')
    return [TaskOut.from_orm(t) for t in qs]


@router.get('/tasks/{task_id}/', response=TaskOut)
def get_task(request: Any, task_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    task = get_object_or_404(models.Task, pk=task_id, owner=user)
    return TaskOut.from_orm(task)


@router.put('/tasks/{task_id}/', response=TaskOut)
def update_task(request: Any, task_id: int, data: TaskUpdate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    task = get_object_or_404(models.Task, pk=task_id, owner=user)
    if data.title is not None:
        task.title = data.title
    if data.description is not None:
        task.description = data.description
    if data.status is not None:
        task.status = data.status
    if data.due_date is not None:
        task.due_date = data.due_date
    task.save()
    return TaskOut.from_orm(task)


@router.delete('/tasks/{task_id}/')
def delete_task(request: Any, task_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    task = get_object_or_404(models.Task, pk=task_id, owner=user)
    task.delete()
    return {'ok': True}
