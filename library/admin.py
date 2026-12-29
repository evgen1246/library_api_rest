from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Author, Book, BookIssue, Genre, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Стандартное наследование с добавлением role"""

    # Поля показываемые в списке
    list_display = ("username", "email", "role", "is_staff", "is_active")
    # фильтр
    list_filter = ("username", "email", "role", "is_active")

    # форма редактирования
    fieldsets = UserAdmin.fieldsets + (("Библиотека", {"fields": ("role",)}),)
    # форма добавления/создания
    add_fieldsets = UserAdmin.add_fieldsets + (("Библиотека", {"fields": ("role",)}),)


# Автор===========================
@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "birth_date")
    filter_display = ("last_name", "first_name")


# Жанр ================================
@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    filter_display = ("name",)


# Книги================================
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "genre",
        "authors_list",
        "is_available",
        "publication_year",
        "total_copies",
    )
    list_filter = ("genre", "publication_year")
    search_fields = ("title", "isbn", "authors__last_name")
    filter_horizontal = ("authors",)

    @admin.display(description="Авторы")  # для заголовков
    def authors_list(self, obj):
        return ", ".join(str(a) for a in obj.authors.all()) or "-"


# Выдача книг================
@admin.register(BookIssue)
class BookIssueAdmin(admin.ModelAdmin):
    list_display = ("book", "user", "issued_at", "returned_at", "is_overdue")
    search_fields = ("book__title", "user__username")
