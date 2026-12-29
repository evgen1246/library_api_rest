from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Author, Book, BookIssue, Genre, User


class AuthorSerializer(serializers.ModelSerializer):
    """Сериализатор автора, все поля."""

    class Meta:
        model = Author
        fields = "__all__"


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор жанра. id + name"""

    class Meta:
        model = Genre
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор пользователя для чтения и просмотра."""

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_staff",
            "is_active",
            "date_joined",
        ]


class BookSerializer(serializers.ModelSerializer):
    """Сериализатор книги."""

    authors = AuthorSerializer(many=True, read_only=True)
    authors_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Author.objects.all(),
        source="authors",
        write_only=True,
        required=False,
    )
    genre_name = serializers.CharField(source="genre.name", read_only=True)
    is_available = serializers.BooleanField(read_only=True)
    issued_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "authors",
            "authors_ids",
            "genre",
            "genre_name",
            "isbn",
            "publication_year",
            "description",
            "total_copies",
            "issued_count",
            "is_available",
        ]

    def validate_total_copies(self, value):
        """Валидация на уровне поля."""
        if value < 1:
            raise serializers.ValidationError(
                "Всего экземпляров должно быть не меньше 1."
            )
        return value


class BookIssueSerializer(serializers.ModelSerializer):
    """Сериализатор выдачи."""

    book = BookSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), source="book", write_only=True
    )
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="user", write_only=True
    )

    is_returned = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = BookIssue
        fields = [
            "id",
            "book",
            "book_id",
            "user",
            "user_id",
            "issued_at",
            "due_date",
            "returned_at",
            "is_returned",
            "is_overdue",
        ]

    def validate(self, attrs):
        """Общая валидация"""
        if self.instance is None:
            book = attrs.get("book")
            user = attrs.get("user")

            if book and not book.is_available:
                raise serializers.ValidationError(
                    {"book_id": "Нет свободных экземпяров этой книги."}
                )
            if book and user:
                already = (
                    BookIssue.objects.all()
                    .filter(book=book, user=user, returned_at__isnull=True)
                    .exists()
                )
                if already:
                    raise serializers.ValidationError(
                        {
                            "book_if": "У этого пользователя уже есть активная выдача книги."
                        }
                    )

            return attrs

    def create(self, validated_data):
        """При создании выдачи если due_date не передан - ставим issued_at +14 дней"""

        if not validated_data.get("due_date"):
            validated_data["due_date"] = timezone.now().date() + timedelta(days=14)
            return super().create(validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    """Сериалайзер регистрации пользователя."""

    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = [
            "password",
            "password2",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
        ]

    def validate(self, attrs):
        """Проверка совпадения паролей."""
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Пароли не совпадают!"})
        return attrs

    def create(self, validated_data):
        """Создание пользователя с хэшированием пароля."""
        validated_data.pop("password2")
        user = User.objects.create_user(**validated_data)
        return user
