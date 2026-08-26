from rest_framework.permissions import BasePermission


class RolePermission(BasePermission):
    def __init__(self, *roles):
        self.roles = set(roles)

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_superuser or getattr(getattr(request.user, "profile", None), "role", None) in self.roles
        )
