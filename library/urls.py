from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisterView, UserViewSet, AuthorViewSet, BookViewSet, BookIssueViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'authors', AuthorViewSet, basename='author')
router.register(r'books', BookViewSet, basename='book')
router.register(r'issues', BookIssueViewSet, basename='issue')


urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('', include(router.urls)),

]