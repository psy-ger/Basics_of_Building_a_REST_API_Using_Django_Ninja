from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
from . import models
from .schemas import (
    AuthorOut, GenreOut, BookCreate, BookOut, BookUpdate,
    RentalCreate, RentalOut
)
from tasks.api import get_current_user

router = Router()


@router.post('/authors/', response=AuthorOut)
def create_author(request: Any, name: str) -> Any:
    a, _ = models.Author.objects.get_or_create(name=name)
    return AuthorOut.from_orm(a)


@router.get('/authors/', response=List[AuthorOut])
def list_authors(request: Any) -> List[AuthorOut]:
    return [AuthorOut.from_orm(a) for a in models.Author.objects.all()]


@router.post('/genres/', response=GenreOut)
def create_genre(request: Any, name: str) -> Any:
    g, _ = models.Genre.objects.get_or_create(name=name)
    return GenreOut.from_orm(g)


@router.get('/genres/', response=List[GenreOut])
def list_genres(request: Any) -> List[GenreOut]:
    return [GenreOut.from_orm(g) for g in models.Genre.objects.all()]


@router.post('/books/', response=BookOut)
def create_book(request: Any, data: BookCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    book = models.Book.objects.create(title=data.title, description=data.description or '',
                                      total_count=data.total_count, available_count=data.total_count)
    if data.author_ids:
        book.authors.set(models.Author.objects.filter(id__in=data.author_ids))
    if data.genre_ids:
        book.genres.set(models.Genre.objects.filter(id__in=data.genre_ids))
    book.save()
    return BookOut.from_orm(book)


@router.get('/books/', response=List[BookOut])
def list_books(request: Any,
               q: Optional[str] = Query(None),
               author: Optional[int] = Query(None),
               genre: Optional[int] = Query(None)):
    qs = models.Book.objects.all().prefetch_related('authors', 'genres')
    if q:
        qs = qs.filter(title__icontains=q) | qs.filter(
            description__icontains=q)
    if author:
        qs = qs.filter(authors__id=author)
    if genre:
        qs = qs.filter(genres__id=genre)
    return [BookOut.from_orm(b) for b in qs]


@router.get('/books/{book_id}/', response=BookOut)
def get_book(request: Any, book_id: int) -> Any:
    b = get_object_or_404(models.Book, pk=book_id)
    return BookOut.from_orm(b)


@router.put('/books/{book_id}/', response=BookOut)
def update_book(request: Any, book_id: int, data: BookUpdate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    # allow only staff to modify book inventory
    if not user.is_staff:
        return {'detail': 'Forbidden'}
    book = get_object_or_404(models.Book, pk=book_id)
    if data.title is not None:
        book.title = data.title
    if data.description is not None:
        book.description = data.description
    if data.total_count is not None:
        diff = data.total_count - book.total_count
        book.total_count = data.total_count
        book.available_count = max(0, book.available_count + diff)
    if data.author_ids is not None:
        book.authors.set(models.Author.objects.filter(id__in=data.author_ids))
    if data.genre_ids is not None:
        book.genres.set(models.Genre.objects.filter(id__in=data.genre_ids))
    book.save()
    return BookOut.from_orm(book)


@router.delete('/books/{book_id}/')
def delete_book(request: Any, book_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    if not user.is_staff:
        return {'detail': 'Forbidden'}
    b = get_object_or_404(models.Book, pk=book_id)
    b.delete()
    return {'ok': True}


@router.post('/rentals/', response=RentalOut)
def rent_book(request: Any, data: RentalCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    book = get_object_or_404(models.Book, pk=data.book_id)
    if book.available_count <= 0:
        return {'detail': 'Book not available'}
    due = timezone.now() + timedelta(days=data.days or 14)
    rental = models.Rental.objects.create(user=user, book=book, due_date=due)
    book.available_count -= 1
    book.save()
    return RentalOut.from_orm(rental)


@router.post('/rentals/{rental_id}/return')
def return_book(request: Any, rental_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    rental = get_object_or_404(models.Rental, pk=rental_id)
    if rental.user != user and not user.is_staff:
        return {'detail': 'Forbidden'}
    if rental.status == models.Rental.STATUS_RETURNED:
        return {'detail': 'Already returned'}
    rental.status = models.Rental.STATUS_RETURNED
    rental.returned_at = timezone.now()
    rental.save()
    book = rental.book
    book.available_count = min(book.total_count, book.available_count + 1)
    book.save()
    return {'ok': True}


@router.get('/rentals/', response=List[RentalOut])
def list_rentals(request: Any, authorization: Optional[str] = Header(None)) -> List[RentalOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Rental.objects.filter(user=user).select_related('book')
    return [RentalOut.from_orm(r) for r in qs]
