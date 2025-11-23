from django.contrib import admin
from .models import Author, Genre, Book, Rental


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'total_count', 'available_count')
    search_fields = ('title', 'description')
    filter_horizontal = ('authors', 'genres')


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'book', 'status',
                    'rented_at', 'due_date', 'returned_at')
    list_filter = ('status',)
