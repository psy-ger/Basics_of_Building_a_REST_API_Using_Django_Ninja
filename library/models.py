from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Author(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    authors = models.ManyToManyField(Author, related_name='books', blank=True)
    genres = models.ManyToManyField(Genre, related_name='books', blank=True)
    total_count = models.PositiveIntegerField(default=1)
    available_count = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class Rental(models.Model):
    STATUS_RENTED = 'rented'
    STATUS_RETURNED = 'returned'
    STATUS_CHOICES = [
        (STATUS_RENTED, 'Rented'),
        (STATUS_RETURNED, 'Returned'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='rentals')
    book = models.ForeignKey(
        Book, on_delete=models.CASCADE, related_name='rentals')
    rented_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_RENTED)

    class Meta:
        ordering = ['-rented_at']

    def __str__(self):
        return f"{self.user.username} rented {self.book.title}"
