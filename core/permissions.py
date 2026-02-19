from rest_framework import permissions

from .models import AccessRoleRule


class IsAdminRole(permissions.BasePermission):
    """
    Allows access only to users with 'admin' role.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role and
            request.user.role.name == 'admin'
        )


class RoleBasedPermission(permissions.BasePermission):
    """
    Custom permission to check AccessRoleRule for the user's role and
    the view's resource.
    View must define `resource_key`.
    """

    def has_permission(self, request, view):
        # 1. Access resource_key from view
        # We assume the view class has a 'resource_key' attribute
        resource_key = getattr(view, 'resource_key', None)

        if not resource_key:
            # If no resource is defined, we might allow (e.g. profile)
            # or deny. Here let's assume if it's not a protected resource,
            # fall back to IsAuthenticated or similar, but this class is
            # specifically for RBAC. If the user is authenticated, we return
            # True (allow non-resource views if this perm is used).
            # But strictly for "resource access", if key is missing, maybe we
            # shouldn't apply this check? Let's return True and let other
            # permissions handle it, or assume it's public/generic.
            return True

        # 2. Check if user is authenticated
        if not request.user or not request.user.is_authenticated:
            return False

        # 3. Get User Role
        user_role = request.user.role
        if not user_role:
            # User has no role -> deny access to RBAC resources
            return False

        # 4. Get Rule
        try:
            # Optimize: Cache this or prefetech? For now, DB query.
            rule = AccessRoleRule.objects.get(
                role=user_role, resource__key=resource_key
            )
        except AccessRoleRule.DoesNotExist:
            return False

        # 5. Check Method -> Permission
        method = request.method

        if method in permissions.SAFE_METHODS:  # GET, HEAD, OPTIONS
            return rule.can_read or rule.can_read_all

        if method == 'POST':
            return rule.can_create

        if method in ['PUT', 'PATCH']:
            return rule.can_update or rule.can_update_all

        if method == 'DELETE':
            return rule.can_delete or rule.can_delete_all

        return False

    def has_object_permission(self, request, view, obj):
        # This is called for detail views (GET /ids/1, PUT /ids/1)
        # We need to verify "own" vs "all" rights.

        resource_key = getattr(view, 'resource_key', None)
        if not resource_key:
            return True

        # We assume has_permission already passed, so rule exists.
        user_role = request.user.role
        try:
            rule = AccessRoleRule.objects.get(
                role=user_role, resource__key=resource_key
            )
        except AccessRoleRule.DoesNotExist:
            return False

        # Check ownership if not "_all" permission
        # We assume the object has an 'owner' field as per prompt suggestion,
        # or we check if obj == request.user (for User resource).

        is_owner = False
        if hasattr(obj, 'owner'):
            is_owner = (obj.owner == request.user)
        elif isinstance(obj, type(request.user)):
            is_owner = (obj == request.user)

        method = request.method
        if method in permissions.SAFE_METHODS:
            if rule.can_read_all:
                return True
            return rule.can_read and is_owner

        if method in ['PUT', 'PATCH']:
            if rule.can_update_all:
                return True
            return rule.can_update and is_owner

        if method == 'DELETE':
            if rule.can_delete_all:
                return True
            return rule.can_delete and is_owner

        return False
