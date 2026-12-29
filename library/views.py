from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import filters, generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .filters import BookFilter
from .models import Author, Book, BookIssue, User
from .permissions import IsLibraryOrReadOnly
from .serializers import (
    AuthorSerializer,
    BookIssueSerializer,
    BookSerializer,
    RegisterSerializer,
    UserSerializer,
)


# Регистрация
class RegisterView(generics.CreateAPIView):
    """Для создания объекта (POST)"""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]  # публичный эндпоинт


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """Только чтение пользователей"""

    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="me")  # кастом
    def me(self, request):
        """Инф. о текущем пользователе"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class AuthorViewSet(viewsets.ModelViewSet):
    """
    GET  api/authors/ -список авторов
    POST api/authors/ -создать автора
    GET api/authors/{id}/ -получить автора
    PUT api/authors/{id}/ -полностью обновить автора
    PATCH api/authors/{id}/ -частично обновить автора
    DELETE api/authors/{id}/ -удалить автора
    """

    queryset = Author.objects.all().order_by("last_name", "first_name")
    serializer_class = AuthorSerializer
    permission_classes = [permissions.IsAuthenticated, IsLibraryOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["last_name", "first_name"]


@extend_schema_view(
    list=extend_schema(
        summary="Список книг",
        description="Поиск: ?search=..., фильтры: ?genre=, ?year_min=, ?year_max=, ?author=",
    ),
    create=extend_schema(summary="Создать книгу(библиотекарь)"),
    retrieve=extend_schema(summary="Получить книгу"),
    update=extend_schema(summary="Обновить книгу(библиотекарь)"),
    partial_update=extend_schema(summary="Частично обновить книгу(библиотекарь)"),
    destroy=extend_schema(summary="Удалить книгу(библиотекарь)"),
)
class BookViewSet(viewsets.ModelViewSet):
    """
    GET  api/books/ -список книг
    POST api/books/ -создать книгу(библиотекарь)
    GET api/books/{id}/ -одна книгу
    PUT api/books/{id}/ -полностью обновить книгу(библиотекарь)
    PATCH api/books/{id}/ -частично обновить книгу(библиотекарь)
    DELETE api/books/{id}/ -удалить книгу(библиотекарь)
    """

    queryset = Book.objects.all().order_by("title")
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated, IsLibraryOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = [
        "title",
        "isbn",
        "authors__last_name",
        "authors__first_name",
        "genre__name",
    ]


class BookIssueViewSet(viewsets.ModelViewSet):
    """
    GET  api/issue/ -список выдач
    POST api/issue/ -выдать книгу(библиотекарь)
    GET api/issue/{id}/ -одна выдача
    PUT api/issue/{id}/ -полностью обновить выдачу(библиотекарь)
    PATCH api/issue/{id}/ - частично обновить выдачу(библиотекарь)
    DELETE api/issue/{id}/ -удалить выдачу(библиотекарь)

    POST api/issue/{id}/return/ - вернуть книгу (библиотекарь)
    GET api/issue/my/ - мои выдачи (текущий пользователь)
    """

    queryset = BookIssue.objects.all().order_by("-issued_at")
    serializer_class = BookIssueSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["book", "user", "returned_at"]
    search_fields = ["book__title", "user__username"]

    def get_queryset(self):
        """Читатель видит свои, библиотекарь - все."""
        qs = super().get_queryset()
        user = self.request.user

        if user.is_staff or getattr(user, "role", None) == "librarian":
            return qs
        return qs.filter(user=user)

    def perform_create(self, serializer):
        """Выдача только библиотекарем"""

        user = self.request.user
        if not (user.is_staff or getattr(user, "role", None) == "librarian"):
            raise PermissionDenied("Только библиотекарь может выдавать книги.")
        serializer.save()

    def _is_librarian(self):
        user = self.request.user
        return user.is_staff or getattr(user, "role", None) == "librarian"

    @extend_schema(
        summary="Вернуть книгу",
        description="Устанавливает дату возврата(returned_at = now).Только библиотекарь.",
        request=None,
        responses={200: BookIssueSerializer},
    )
    @action(detail=True, methods=["post"], url_path="return")
    def return_book(self, request, pk=None):
        """Возврат книги(библиотекарь). Если возвращена = ошибка."""
        if not self._is_librarian():
            raise PermissionDenied("Только библиотекарь может фиксировать возврат.")
        issue = self.get_object()
        if issue.returned_at is not None:
            raise ValidationError({"detail": "Эта книга уже возвращена."})
        issue.returned_at = timezone.now()
        issue.save()
        serializer = self.get_serializer(issue)
        return Response(serializer.data)

    @extend_schema(
        summary="Вернуть книгу.",
        description="Устанавливает дату возврата(returned_at = now). Только библиотекарь.",
        responses={200: BookIssueSerializer(many=True)},
    )
    @action(detail=False, methods=["get"], url_path="my")
    def my(self, request):
        """Работает для любого авторизированного(читатель видит свои книги)."""
        qs = self.queryset.filter(user=request.user)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)
