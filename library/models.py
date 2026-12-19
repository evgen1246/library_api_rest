# Здесь будут описаны все сущности библиотеки: пользователи, авторы, жанры, книги, и факты выдачи книг.
from django.contrib.auth.models import AbstractUser
from django.db import models


# Кастомная модель пользователя.

class User(AbstractUser):
    """Кастомный пользователь библиотеки."""
    ROLE_CHOICES = (
        ('librarian', 'Библиотекарь'),
        ('reader', 'Читатель'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='reader',
        verbose_name='Роль',
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['username']

    def __str__(self):
        return f'{self.username}({self.role})'

    @property
    def is_librarian(self):
        """True, если пользователь - библиотекарь."""
        return self.role == 'librarian'

    @property
    def is_reader(self):
        """True, если пользователь - читатель. """
        return self.role == 'reader'


class Author(models.Model):
    """Автор книги. Связь многие ко многим."""
    first_name = models.CharField(
        max_length=100,
        verbose_name='Имя'
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name='Фамилия'
    )
    bio = models.TextField(
        null=True,
        blank=True,
        verbose_name='Биография'
    )
    birth_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата рождения'
    )

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Genre(models.Model):
    """Жанр книги (роман, фантастика, детектив и т.п.)"""

    name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Жанр'
    )

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    """
    Книга библиотеки.
    Связи:
    -authors: у книги может быть несколько авторов;
    -genre: у книги один жанр.
    """

    title = models.CharField(
        max_length=200,
        verbose_name='Название'
    )
    authors = models.ManyToManyField(
        Author,
        related_name='books',
        verbose_name='Авторы'
    )
    genre = models.ForeignKey(
        Genre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='books',
        verbose_name='Жанр'
    )
    isbn = models.CharField(
        max_length=13,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ISBN'
    )
    publication_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Год издания'
    )
    description = models.TextField(
        null=True,
        blank=True,
        verbose_name='Описание'
    )
    total_copies = models.PositiveIntegerField(
        default=1,
        verbose_name='Всего экземпляров'
    )

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['title']

    def __str__(self):
        return self.title

    @property
    def issued_count(self):
        """Сколько экземпляров на руках"""
        return self.issues.filter(returned_at__isnull=True).count()

    @property
    def is_available(self):
        """True, если есть хотя бы 1 свободный экземпляр"""
        return (self.total_copies - self.issued_count) > 0


class BookIssue(models.Model):
    """Факт выдачи книг"""

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='issues',
        verbose_name='Книга'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='issues',
        verbose_name='Пользователь'
    )
    issued_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата выдачи'
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Срок возврата'
    )
    returned_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Дата возврата'
    )

    class Meta:
        verbose_name = 'Выдача книги'
        verbose_name_plural = 'Выдача книг'
        ordering = ['-issued_at']

    def __str__(self):
        return f'{self.book.title} → {self.user.username}'

    @property
    def is_returned(self):
        """True, если книгу вернули."""
        return self.returned_at is not None

    @property
    def is_overdue(self):
        """True, если книга не возвращена и срок возврата уже прошёл."""
        from django.utils import timezone
        if self.returned_at is not None:
            return False
        if self.due_data is not None:
            return False
        return timezone.now().date() > self.due_data
