from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import TaskModel, Category, AuthUserModel
from .forms import RegisterForm, LoginForm, TaskForm, PasswordChangeForm, ProfileForm, CategoryForm


# ─── Auth ────────────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    features = [
        ('📋', 'Task Management', 'Create, update, and organize tasks with priorities and categories.'),
        ('📊', 'Dashboard Analytics', 'Track productivity with real-time stats and progress indicators.'),
        ('🔔', 'Smart Reminders', 'Set due dates and reminders so you never miss a deadline.'),
    ]
    return render(request, 'taskmanager/home.html', {'features': features})


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.save()
        messages.success(request, "Account created successfully! Please log in.")
        return redirect('login')
    return render(request, 'taskmanager/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request,
                            username=form.cleaned_data['username'],
                            password=form.cleaned_data['password'])
        if user and user.is_active:
            login(request, user)
            messages.success(request, f"Welcome back, {user.full_name}!")
            return redirect('dashboard')
        messages.error(request, "Invalid username or password.")
    return render(request, 'taskmanager/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    today = timezone.now().date()
    if request.user.role == 'Admin':
        tasks = TaskModel.objects.select_related('user', 'category').all()
    else:
        tasks = TaskModel.objects.filter(user=request.user).select_related('category')

    total     = tasks.count()
    pending   = tasks.filter(status='Pending').count()
    in_prog   = tasks.filter(status='In Progress').count()
    completed = tasks.filter(status='Completed').count()
    overdue   = tasks.filter(due_date__lt=today).exclude(status='Completed').count()
    productivity = round((completed / total * 100), 1) if total else 0
    recent_tasks = tasks[:5]

    return render(request, 'taskmanager/dashboard.html', {
        'total': total, 'pending': pending, 'in_progress': in_prog,
        'completed': completed, 'overdue': overdue,
        'productivity': productivity, 'recent_tasks': recent_tasks,
    })


# ─── Tasks ───────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    today = timezone.now().date()
    if request.user.role == 'Admin':
        tasks = TaskModel.objects.select_related('user', 'category').all()
    else:
        tasks = TaskModel.objects.filter(user=request.user).select_related('category')

    # Search & Filter
    q        = request.GET.get('q', '')
    status   = request.GET.get('status', '')
    priority = request.GET.get('priority', '')
    category = request.GET.get('category', '')

    if q:        tasks = tasks.filter(title__icontains=q)
    if status:   tasks = tasks.filter(status=status)
    if priority: tasks = tasks.filter(priority=priority)
    if category: tasks = tasks.filter(category__id=category)

    categories = Category.objects.all()
    return render(request, 'taskmanager/task_list.html', {
        'tasks': tasks, 'categories': categories,
        'q': q, 'sel_status': status, 'sel_priority': priority, 'sel_category': category,
        'today': today,
    })


@login_required
def task_detail(request, pk):
    if request.user.role == 'Admin':
        task = get_object_or_404(TaskModel, pk=pk)
    else:
        task = get_object_or_404(TaskModel, pk=pk, user=request.user)
    return render(request, 'taskmanager/task_detail.html', {'task': task})


@login_required
def add_task(request):
    form = TaskForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        messages.success(request, "Task created successfully!")
        return redirect('task_list')
    return render(request, 'taskmanager/task_form.html', {'form': form, 'title': 'Add Task'})


@login_required
def update_task(request, pk):
    task = get_object_or_404(TaskModel, pk=pk, user=request.user)
    form = TaskForm(request.POST or None, request.FILES or None, instance=task)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Task updated successfully!")
        return redirect('task_list')
    return render(request, 'taskmanager/task_form.html', {'form': form, 'title': 'Update Task', 'task': task})


@login_required
def delete_task(request, pk):
    task = get_object_or_404(TaskModel, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, "Task deleted.")
    return redirect('task_list')


@login_required
def toggle_complete(request, pk):
    task = get_object_or_404(TaskModel, pk=pk, user=request.user)
    task.status = 'Completed' if task.status != 'Completed' else 'Pending'
    task.save()
    messages.success(request, f"Task marked as {task.status}.")
    return redirect('task_list')


# ─── Profile & Password ──────────────────────────────────────────────────────

@login_required
def profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile')
    return render(request, 'taskmanager/profile.html', {'form': form})


@login_required
def change_password(request):
    form = PasswordChangeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = request.user
        if not user.check_password(form.cleaned_data['old_password']):
            messages.error(request, "Current password is incorrect.")
        else:
            user.set_password(form.cleaned_data['new_password'])
            user.save()
            messages.success(request, "Password changed successfully. Please log in again.")
            return redirect('login')
    return render(request, 'taskmanager/change_password.html', {'form': form})


# ─── Admin Views ─────────────────────────────────────────────────────────────

@login_required
def admin_dashboard(request):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('dashboard')
    users      = AuthUserModel.objects.all()
    tasks      = TaskModel.objects.select_related('user', 'category').all()
    categories = Category.objects.all()
    total_users = users.count()
    total_tasks = tasks.count()
    completed   = tasks.filter(status='Completed').count()
    return render(request, 'taskmanager/admin_dashboard.html', {
        'users': users, 'tasks': tasks, 'categories': categories,
        'total_users': total_users, 'total_tasks': total_tasks, 'completed': completed,
    })


@login_required
def toggle_user_active(request, pk):
    if request.user.role != 'Admin':
        return redirect('dashboard')
    user = get_object_or_404(AuthUserModel, pk=pk)
    if user != request.user:
        user.is_active = not user.is_active
        user.save()
        status = "activated" if user.is_active else "blocked"
        messages.success(request, f"User {user.username} has been {status}.")
    return redirect('admin_dashboard')


@login_required
def manage_categories(request):
    if request.user.role != 'Admin':
        return redirect('dashboard')
    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Category added.")
        return redirect('manage_categories')
    categories = Category.objects.all()
    return render(request, 'taskmanager/manage_categories.html', {'form': form, 'categories': categories})


@login_required
def delete_category(request, pk):
    if request.user.role != 'Admin':
        return redirect('dashboard')
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, "Category deleted.")
    return redirect('manage_categories')
