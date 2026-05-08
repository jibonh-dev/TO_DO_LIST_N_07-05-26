from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import AuthUserModel, TaskModel, Category


@admin.register(AuthUserModel)
class AuthUserAdmin(UserAdmin):
    list_display  = ['username', 'full_name', 'email', 'role', 'is_active', 'is_staff']
    list_filter   = ['role', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'full_name']
    ordering      = ['username']
    filter_horizontal = ()
    fieldsets = (
        (None,            {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'email', 'bio', 'profile_picture', 'role')}),
        ('Permissions',   {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {'fields': ('username', 'email', 'full_name', 'role', 'password1', 'password2')}),
    )


@admin.register(TaskModel)
class TaskAdmin(admin.ModelAdmin):
    list_display  = ['title', 'user', 'category', 'priority', 'status', 'due_date']
    list_filter   = ['status', 'priority', 'category']
    search_fields = ['title', 'user__username']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
