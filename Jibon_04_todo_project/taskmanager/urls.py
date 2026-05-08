from django.urls import path
from . import views

urlpatterns = [
    path('',                          views.home,               name='home'),
    path('register/',                 views.register,           name='register'),
    path('login/',                    views.user_login,         name='login'),
    path('logout/',                   views.user_logout,        name='logout'),
    path('dashboard/',                views.dashboard,          name='dashboard'),
    path('profile/',                  views.profile,            name='profile'),
    path('change-password/',          views.change_password,    name='change_password'),

    path('tasks/',                    views.task_list,          name='task_list'),
    path('tasks/add/',                views.add_task,           name='add_task'),
    path('tasks/<int:pk>/',           views.task_detail,        name='task_detail'),
    path('tasks/<int:pk>/update/',    views.update_task,        name='update_task'),
    path('tasks/<int:pk>/delete/',    views.delete_task,        name='delete_task'),
    path('tasks/<int:pk>/toggle/',    views.toggle_complete,    name='toggle_complete'),

    path('admin-panel/',              views.admin_dashboard,    name='admin_dashboard'),
    path('admin-panel/users/<int:pk>/toggle/', views.toggle_user_active, name='toggle_user_active'),
    path('admin-panel/categories/',   views.manage_categories,  name='manage_categories'),
    path('admin-panel/categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
]
