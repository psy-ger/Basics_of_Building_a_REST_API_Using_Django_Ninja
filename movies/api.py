from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from . import models
from .schemas import (
    GenreSchema, MovieCreate, MovieOut, MovieUpdate,
    ReviewCreate, ReviewOut
)
from tasks.api import get_current_user

router = Router()


@router.post('/genres/', response=GenreSchema)
def create_genre(request: Any, name: str) -> Any:
    g, _ = models.Genre.objects.get_or_create(name=name)
    return GenreSchema.from_orm(g)


@router.get('/genres/', response=List[GenreSchema])
def list_genres(request: Any) -> List[GenreSchema]:
    return [GenreSchema.from_orm(g) for g in models.Genre.objects.all()]


@router.post('/movies/', response=MovieOut)
def create_movie(request: Any, data: MovieCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    movie = models.Movie.objects.create(
        owner=user,
        title=data.title,
        description=data.description or '',
        release_date=data.release_date,
    )
    if data.genre_ids:
        movie.genres.set(models.Genre.objects.filter(id__in=data.genre_ids))
    movie.save()
    return MovieOut.from_orm(movie)


@router.get('/movies/', response=List[MovieOut])
def list_movies(request: Any,
                q: Optional[str] = Query(None),
                genre: Optional[int] = Query(None),
                min_rating: Optional[float] = Query(None),
                from_date: Optional[str] = Query(None),
                to_date: Optional[str] = Query(None)):
    qs = models.Movie.objects.all().prefetch_related('genres')
    if q:
        qs = qs.filter(title__icontains=q)
    if genre:
        qs = qs.filter(genres__id=genre)
    if min_rating is not None:
        qs = qs.filter(rating__gte=min_rating)
    if from_date:
        qs = qs.filter(release_date__gte=from_date)
    if to_date:
        qs = qs.filter(release_date__lte=to_date)
    return [MovieOut.from_orm(m) for m in qs]


@router.get('/movies/{movie_id}/', response=MovieOut)
def get_movie(request: Any, movie_id: int) -> Any:
    m = get_object_or_404(models.Movie, pk=movie_id)
    return MovieOut.from_orm(m)


@router.put('/movies/{movie_id}/', response=MovieOut)
def update_movie(request: Any, movie_id: int, data: MovieUpdate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    movie = get_object_or_404(models.Movie, pk=movie_id, owner=user)
    if data.title is not None:
        movie.title = data.title
    if data.description is not None:
        movie.description = data.description
    if data.release_date is not None:
        movie.release_date = data.release_date
    if data.rating is not None:
        movie.rating = data.rating
    if data.genre_ids is not None:
        movie.genres.set(models.Genre.objects.filter(id__in=data.genre_ids))
    movie.save()
    return MovieOut.from_orm(movie)


@router.delete('/movies/{movie_id}/')
def delete_movie(request: Any, movie_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    movie = get_object_or_404(models.Movie, pk=movie_id, owner=user)
    movie.delete()
    return {'ok': True}


@router.post('/reviews/', response=ReviewOut)
def add_review(request: Any, data: ReviewCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    movie = get_object_or_404(models.Movie, pk=data.movie_id)
    review = models.Review.objects.create(
        movie=movie, user=user, score=data.score, comment=data.comment or '')
    # update movie rating (simple average)
    avg = movie.reviews.aggregate(models_avg=models.models.Avg('score'))
    try:
        movie.rating = float(avg['models_avg'] or 0)
        movie.save()
    except Exception:
        pass
    return ReviewOut.from_orm(review)
