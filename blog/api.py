from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from . import models
from .schemas import TagSchema, PostCreate, PostOut, PostUpdate, CommentCreate, CommentOut
from tasks.api import get_current_user

router = Router()


@router.post('/tags/', response=TagSchema)
def create_tag(request: Any, name: str) -> Any:
    tag, _ = models.Tag.objects.get_or_create(name=name)
    return TagSchema.from_orm(tag)


@router.get('/tags/', response=List[TagSchema])
def list_tags(request: Any) -> List[TagSchema]:
    return [TagSchema.from_orm(t) for t in models.Tag.objects.all()]


@router.post('/posts/', response=PostOut)
def create_post(request: Any, data: PostCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    post = models.Post.objects.create(
        author=user, title=data.title, body=data.body)
    if data.tag_ids:
        post.tags.set(models.Tag.objects.filter(id__in=data.tag_ids))
    post.save()
    return PostOut.from_orm(post)


@router.get('/posts/', response=List[PostOut])
def list_posts(request: Any, q: Optional[str] = Query(None), tag: Optional[int] = Query(None)) -> List[PostOut]:
    qs = models.Post.objects.all().prefetch_related('tags')
    if q:
        qs = qs.filter(title__icontains=q) | qs.filter(body__icontains=q)
    if tag:
        qs = qs.filter(tags__id=tag)
    return [PostOut.from_orm(p) for p in qs]


@router.get('/posts/{post_id}/', response=PostOut)
def get_post(request: Any, post_id: int) -> Any:
    p = get_object_or_404(models.Post, pk=post_id)
    return PostOut.from_orm(p)


@router.put('/posts/{post_id}/', response=PostOut)
def update_post(request: Any, post_id: int, data: PostUpdate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    post = get_object_or_404(models.Post, pk=post_id, author=user)
    if data.title is not None:
        post.title = data.title
    if data.body is not None:
        post.body = data.body
    if data.tag_ids is not None:
        post.tags.set(models.Tag.objects.filter(id__in=data.tag_ids))
    post.save()
    return PostOut.from_orm(post)


@router.delete('/posts/{post_id}/')
def delete_post(request: Any, post_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    post = get_object_or_404(models.Post, pk=post_id, author=user)
    post.delete()
    return {'ok': True}


@router.post('/comments/', response=CommentOut)
def add_comment(request: Any, data: CommentCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    post = get_object_or_404(models.Post, pk=data.post_id)
    comment = models.Comment.objects.create(
        post=post, user=user, body=data.body)
    return CommentOut.from_orm(comment)


@router.get('/posts/{post_id}/comments/', response=List[CommentOut])
def list_comments(request: Any, post_id: int) -> List[CommentOut]:
    post = get_object_or_404(models.Post, pk=post_id)
    return [CommentOut.from_orm(c) for c in post.comments.all()]
