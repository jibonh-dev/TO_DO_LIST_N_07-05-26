from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


class AuthUserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra):
        user = self.model(username=username, email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra):
        extra.setdefault('role', 'Admin')
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(username, email, password, **extra)


class AuthUserModel(AbstractBaseUser):
    ROLE_CHOICES = [('Admin', 'Admin'), ('User', 'User')]
    full_name        = models.CharField(max_length=150)
    username         = models.CharField(max_length=100, unique=True)
    email            = models.EmailField(unique=True)
    role             = models.CharField(max_length=10, choices=ROLE_CHOICES, default='User')
    profile_picture  = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio              = models.TextField(blank=True)
    is_active        = models.BooleanField(default=True)
    is_staff         = models.BooleanField(default=False)
    is_superuser     = models.BooleanField(default=False)
    date_joined      = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD  = 'username'
    REQUIRED_FIELDS = ['email']
    objects         = AuthUserManager()

    def has_perm(self, perm, obj=None): return self.is_superuser
    def has_module_perms(self, app_label): return self.is_superuser
    def __str__(self): return self.username


class Category(models.Model):
    name       = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self): return self.name
    class Meta: verbose_name_plural = 'Categories'


class TaskModel(models.Model):
    PRIORITY_CHOICES = [('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High'), ('Urgent', 'Urgent')]
    STATUS_CHOICES   = [('Pending', 'Pending'), ('In Progress', 'In Progress'), ('Completed', 'Completed')]

    user          = models.ForeignKey(AuthUserModel, on_delete=models.CASCADE, related_name='tasks')
    title         = models.CharField(max_length=200)
    description   = models.TextField(blank=True)
    category      = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    priority      = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    due_date      = models.DateField()
    status        = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Pending')
    attachment    = models.FileField(upload_to='attachments/', blank=True, null=True)
    reminder_time = models.DateTimeField(blank=True, null=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self): return self.title

    @property
    def is_overdue(self):
        from django.utils.timezone import now
        return self.due_date < now().date() and self.status != 'Completed'

    class Meta: ordering = ['-created_at']
