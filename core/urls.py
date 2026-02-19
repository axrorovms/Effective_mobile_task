from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (AccessRoleRuleViewSet, BusinessElementViewSet,
                    DeleteUserView, LoginView, LogoutView, ProfileView,
                    RegisterView, RoleViewSet)

router = DefaultRouter()
router.register(r'roles', RoleViewSet)
router.register(r'resources', BusinessElementViewSet)
router.register(r'rules', AccessRoleRuleViewSet)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('delete/', DeleteUserView.as_view(), name='delete_account'),

    # Admin API
    path('admin/', include(router.urls)),
]
