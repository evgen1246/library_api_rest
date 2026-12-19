from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsLibraryOrReadOnly(BasePermission):
    """Права доступа на чтение и запись."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Безопасные методы (GET/HEAD/OPTIONS) разрешены всем аутентифицированным
        if request.method in SAFE_METHODS:
            return True

        return (
            request.user.is_staff or getattr(request.user, "role", None) == "librarian"
        )
