from rest_framework import permissions


class IsOwnerOrReadOnlyAndAuthenticated(permissions.IsAuthenticatedOrReadOnly):
    """Проверка прав на авторство объекта.
    Запрет на просмотр не аутентицифированным пользователям.
    """

    def has_permission(self, request, view):
        return (request.user.is_authenticated
                or request.method in permissions.SAFE_METHODS)

    def has_object_permission(self, request, view, obj):
        return (obj.author == request.user
                or request.method in permissions.SAFE_METHODS)
