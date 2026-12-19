from xmlrpc.client import Fault

from django.template.context_processors import request
from rest_framework import generics, permissions, viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from yaml import serialize
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.utils import timezone

from .models import User, Author, Book, BookIssue
from .serializers import RegisterSerializer, UserSerializer, AuthorSerializer, BookSerializer, BookIssueSerializer
from .permissions import IsLibraryOrReadOnly
from .filters import BookFilter

#Регистрация
class RegisterView(generics.CreateAPIView):
    """Для создания объекта (POST)"""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]# публичный эндпоинт

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """Только чтение пользователей"""
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'],url_path='me')#кастом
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
    queryset = Author.objects.all().order_by('last_name', 'first_name')
    serializer_class = AuthorSerializer
    permission_classes = [permissions.IsAuthenticated, IsLibraryOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['last_name', 'first_name']


class BookViewSet(viewsets.ModelViewSet):
    """
    GET  api/books/ -список книг
    POST api/books/ -создать книгу(библиотекарь)
    GET api/books/{id}/ -одна книгу
    PUT api/books/{id}/ -полностью обновить книгу(библиотекарь)
    PATCH api/books/{id}/ -частично обновить книгу(библиотекарь)
    DELETE api/books/{id}/ -удалить книгу(библиотекарь)
    """
    queryset = Book.objects.all().order_by('title')
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated, IsLibraryOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = ['title', 'isbn', 'authors__last_name', 'authors__first_name', 'genre__name']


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
    queryset = BookIssue.objects.all().order_by('-issued_at')
    serializer_class = BookIssueSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['book','user', 'returned_at']
    search_fields = ['book__title', 'user__username']


    def get_queryset(self):
        """Читатель видит свои, библиотекарь - все."""
        qs = super().get_queryset()
        user = self.request.user

        if user.is_staff or getattr(user, 'role', None) == 'librarian':
            return qs
        return qs.filter(user=user)

    def perform_create(self, serializer):
        """Выдача только библиотекарем"""

        user = self.request.user
        if not (user.is_staff or getattr(user, 'role', None) == 'librarian'):
            raise PermissionDenied('Только библиотекарь может выдавать книги.')
        serializer.save()

    def _is_librarian(self):
        user = self.request.user
        return user.is_staff or getattr(user, 'role', None) == 'librarian'


    @action(detail=True, methods=['post'],url_path='return')
    def return_book(self, request, pk=None):
        """Возврат книги(библиотекарь). Если возвращена = ошибка."""
        if not self._is_librarian():
            raise PermissionDenied('Только библиотекарь может фиксировать возврат.')
        issue = self.get_object()
        if issue.returned_at is not None:
            raise ValidationError({'detail':'Эта книга уже возвращена.'})
        issue.returned_at = timezone.now()
        issue.save()
        serializer = self.get_serializer(issue)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='my')
    def my(self,request):
        """Работает для любого авторизированного(читатель видит свои книги)."""
        qs = self.queryset.filter(user=request.user)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)









