from rest_framework import permissions

class AuthPermissionMixin:
    """
    Миксин для проверки авторизации.
    Используется для выполнения требования ЛР (глобальные миксины).
    """
    permission_classes = [permissions.IsAuthenticated]