import uuid
from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractUser, PermissionsMixin


class UserManager(BaseUserManager):
    def _create_user(self, username, email, first_name, last_name, password, is_staff, is_superuser, **extra_fields):
        user = self.model(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_staff=is_staff,
            is_superuser=is_superuser,
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self.db)

        return user

    def create_user(self, username, email, password, first_name=None, last_name=None, **extra_fields):
        return self._create_user(username=username, email=email, password=password, first_name=first_name, last_name=last_name, is_staff=False, is_superuser=False, **extra_fields)

    def create_superuser(self, username, email, password, first_name=None, last_name=None, **extra_fields):
        return self._create_user(username=username, email=email, password=password, first_name=first_name, last_name=last_name, is_staff=True, is_superuser=True, **extra_fields)


class User(AbstractUser, PermissionsMixin):
    uuid = models.UUIDField(editable=False, default=uuid.uuid4, unique=True)
    username = models.CharField(max_length=255, unique=True)
    email = models.EmailField(max_length=255, unique=True)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to='media/profile/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    objects = UserManager()

    class meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['id']

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'password']

    def natural_key(self):
        return self.username

    def __str__(self):
        return self.username
