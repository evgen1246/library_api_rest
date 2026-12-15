from rest_framework import generics, permissions, viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from yaml import serialize

from .models import User, Author
from .serializers import RegisterSerializer, UserSerializer, AuthorSerializer
from .permissions import IsLibraryOrReadOnly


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
