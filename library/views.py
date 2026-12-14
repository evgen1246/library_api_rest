from rest_framework import generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from yaml import serialize

from .models import User
from .serializers import RegisterSerializer, UserSerializer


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




