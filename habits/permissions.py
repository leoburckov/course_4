from rest_framework import permissions


class IsOwnerOrPublicReadOnly(permissions.BasePermission):
    """
    Разрешение, позволяющее редактировать объект только владельцу,
    а просматривать публичные объекты - всем.
    """

    def has_object_permission(self, request, view, obj):
        # Разрешаем GET, HEAD, OPTIONS для публичных привычек или владельцу
        if request.method in permissions.SAFE_METHODS:
            return obj.is_public or obj.user == request.user

        # Для остальных методов проверяем, что пользователь - владелец
        return obj.user == request.user
