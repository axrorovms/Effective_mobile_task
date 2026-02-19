from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    """
    Role represents a user role in the system (e.g., admin, manager, user).
    """
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class BusinessElement(models.Model):
    """
    BusinessElement represents a resource or object in the system
    that needs access control (e.g., orders, products).
    """
    key = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique key to identify the resource in code"
    )
    description = models.TextField(blank=True)

    def __str__(self):
        return self.key


class AccessRoleRule(models.Model):
    """
    AccessRoleRule defines what a specific Role can do with a specific BusinessElement.
    """
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='access_rules'
    )
    resource = models.ForeignKey(
        BusinessElement,
        on_delete=models.CASCADE,
        related_name='access_rules'
    )

    # Permissions
    can_read = models.BooleanField(
        default=False, help_text="Can read own objects"
    )
    can_read_all = models.BooleanField(
        default=False, help_text="Can read all objects"
    )

    can_create = models.BooleanField(default=False)

    can_update = models.BooleanField(
        default=False, help_text="Can update own objects"
    )
    can_update_all = models.BooleanField(
        default=False, help_text="Can update all objects"
    )

    can_delete = models.BooleanField(
        default=False, help_text="Can delete own objects"
    )
    can_delete_all = models.BooleanField(
        default=False, help_text="Can delete all objects"
    )

    class Meta:
        unique_together = ('role', 'resource')

    def __str__(self):
        return f"{self.role.name} -> {self.resource.key}"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email field must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        # We need a default role for superuser or handle it logically
        # For now, let's assume the user must provide a role or we set a
        # default if available
        # But commonly createsuperuser doesn't ask for FKs easily without custom input.
        # We will set is_staff=True, is_superuser=True just for django compat
        # if we used PermissionsMixin, but here we aren't using PermissionsMixin.
        # We'll just ensure they have a role called 'admin'.

        # This might fail if 'admin' role doesn't exist yet.
        # For bootstrapping, we can create it or handle it in specific
        # management command. Given the requirements, standard createsuperuser
        # might not be the primary way to create admins.
        # But to be safe:
        extra_fields.setdefault('is_active', True)

        # Try to get or create admin role
        try:
            role, created = Role.objects.get_or_create(name='admin')
            extra_fields['role'] = role
        except Exception:
            pass  # DB usage might not be ready if migrating ??

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    """
    Custom User model using email as identifier.
    Includes soft delete via is_active.
    """
    email = models.EmailField(_('email address'), unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    patronymic = models.CharField(max_length=30, blank=True)

    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='users'
    )

    is_active = models.BooleanField(default=True)
    # is_staff is needed for Django Admin login if we were using it,
    # but since we are replacing auth system, we might not strictly need it
    # unless we use Django's default admin for the "User" model management.
    # Let's add it for compatibility / ease of debugging.
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        "Does the user have a specific permission?"
        # Simplest possible answer: Yes, always
        return True

    def has_module_perms(self, app_label):
        "Does the user have permissions to view the app `app_label`?"
        # Simplest possible answer: Yes, always
        return True

    @property
    def is_superuser(self):
        # Map is_superuser to role='admin'
        if self.role and self.role.name == 'admin':
            return True
        return False
