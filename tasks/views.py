"""
tasks/views.py
All task-related views.

Access control pattern used throughout:
- @login_required ensures authenticated users only
- role checks redirect unauthorized users with an error message
- querysets are always filtered to show only what the user is allowed to see
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Task, Submission
from .forms import BossTaskForm, ManagerTaskForm, SubmissionForm, TaskStatusForm
from accounts.models import User


# ─── HELPER ────────────────────────────────────────────────────────────────────

def role_required(*roles):
    """
    Decorator factory: restricts view to users with specific roles.
    Usage: @role_required('boss') or @role_required('boss', 'manager')
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                messages.error(request, 'У вас нет доступа к этой странице.')
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        wrapper.__name__ = view_func.__name__
        return wrapper
    return decorator


# ─── DASHBOARD ─────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    """
    Smart dashboard: shows different data based on user role.
    Each role sees their own relevant stats.
    """
    user = request.user
    context = {'user': user}

    if user.is_boss:
        # Boss sees: all managers under them + tasks they created
        managers = User.objects.filter(role=User.MANAGER, boss=user)
        tasks = Task.objects.filter(created_by=user).select_related('assigned_to')
        context.update({
            'managers': managers,
            'tasks': tasks,
            'pending_count': tasks.filter(status='pending').count(),
            'in_progress_count': tasks.filter(status='in_progress').count(),
            'done_count': tasks.filter(status='done').count(),
        })

    elif user.is_manager:
        # Manager sees: tasks from Boss + tasks they created for employees
        tasks_from_boss = Task.objects.filter(assigned_to=user).select_related('created_by')
        tasks_for_employees = Task.objects.filter(created_by=user).select_related('assigned_to')
        employees = User.objects.filter(role=User.EMPLOYEE, manager=user)
        context.update({
            'tasks_from_boss': tasks_from_boss,
            'tasks_for_employees': tasks_for_employees,
            'employees': employees,
            'pending_count': tasks_from_boss.filter(status='pending').count(),
            'done_count': tasks_from_boss.filter(status='done').count(),
        })

    elif user.is_employee:
        # Employee sees only their own tasks
        tasks = Task.objects.filter(assigned_to=user).select_related('created_by')
        context.update({
            'tasks': tasks,
            'pending_count': tasks.filter(status='pending').count(),
            'in_progress_count': tasks.filter(status='in_progress').count(),
            'done_count': tasks.filter(status='done').count(),
        })

    return render(request, 'tasks/dashboard.html', context)


# ─── TASK LIST ─────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    """
    Shows tasks relevant to the current user with optional status filter.
    Boss → tasks they created
    Manager → tasks assigned TO them + tasks they created
    Employee → only tasks assigned to them
    """
    user = request.user
    status_filter = request.GET.get('status', '')  # Optional ?status=pending filter

    if user.is_boss:
        tasks = Task.objects.filter(created_by=user).select_related('assigned_to')
    elif user.is_manager:
        # Manager sees tasks from boss (assigned to them) and tasks for employees
        tasks = Task.objects.filter(
            assigned_to=user
        ).select_related('created_by') | Task.objects.filter(
            created_by=user
        ).select_related('assigned_to')
        tasks = tasks.distinct()
    else:
        # Employee — only their tasks
        tasks = Task.objects.filter(assigned_to=user).select_related('created_by')

    # Apply status filter if provided
    if status_filter in ['pending', 'in_progress', 'done']:
        tasks = tasks.filter(status=status_filter)

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'status_filter': status_filter,
    })


# ─── TASK DETAIL ───────────────────────────────────────────────────────────────

@login_required
def task_detail(request, pk):
    """
    Shows full details of a task.
    Access is restricted:
    - Boss can see tasks they created
    - Manager can see tasks assigned to them or tasks they created
    - Employee can only see tasks assigned to them
    """
    user = request.user
    task = get_object_or_404(Task, pk=pk)

    # Access control
    if user.is_boss and task.created_by != user:
        messages.error(request, 'Вы не можете просматривать эту задачу.')
        return redirect('task_list')

    if user.is_manager and task.assigned_to != user and task.created_by != user:
        messages.error(request, 'Вы не можете просматривать эту задачу.')
        return redirect('task_list')

    if user.is_employee and task.assigned_to != user:
        messages.error(request, 'Вы не можете просматривать эту задачу.')
        return redirect('task_list')

    submissions = task.submissions.select_related('employee')
    status_form = TaskStatusForm(instance=task)

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'submissions': submissions,
        'status_form': status_form,
    })


# ─── CREATE TASK (BOSS) ────────────────────────────────────────────────────────

@login_required
@role_required('boss')
def create_task_boss(request):
    """
    Boss creates a task and assigns it to one of their Managers.
    The form's assigned_to queryset is filtered to boss's managers only.
    """
    if request.method == 'POST':
        form = BossTaskForm(request.POST, boss=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user  # Set creator automatically
            task.save()
            messages.success(request, f'Задача "{task.title}" успешно создана!')
            return redirect('task_list')
    else:
        form = BossTaskForm(boss=request.user)

    return render(request, 'tasks/create_task.html', {
        'form': form,
        'form_title': 'Создать задачу для менеджера',
    })


# ─── CREATE TASK (MANAGER) ─────────────────────────────────────────────────────

@login_required
@role_required('manager')
def create_task_manager(request):
    """
    Manager creates a task and assigns it to one of their Employees.
    The form's assigned_to queryset is filtered to manager's employees only.
    """
    if request.method == 'POST':
        form = ManagerTaskForm(request.POST, manager=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            messages.success(request, f'Задача "{task.title}" успешно создана!')
            return redirect('task_list')
    else:
        form = ManagerTaskForm(manager=request.user)

    return render(request, 'tasks/create_task.html', {
        'form': form,
        'form_title': 'Создать задачу для сотрудника',
    })


# ─── SUBMIT RESULT (EMPLOYEE) ─────────────────────────────────────────────────

@login_required
@role_required('employee')
def submit_result(request, pk):
    """
    Employee submits a result for their assigned task.
    Validates that the task belongs to this employee.
    After submission, task status is set to 'in_progress' automatically.
    """
    task = get_object_or_404(Task, pk=pk, assigned_to=request.user)

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.task = task
            submission.employee = request.user
            submission.save()

            # Auto-update task status when employee submits
            if task.status == Task.STATUS_PENDING:
                task.status = Task.STATUS_IN_PROGRESS
                task.save()

            messages.success(request, 'Отчёт успешно отправлен!')
            return redirect('task_detail', pk=task.pk)
    else:
        form = SubmissionForm()

    return render(request, 'tasks/submit_result.html', {
        'form': form,
        'task': task,
    })


# ─── UPDATE TASK STATUS ────────────────────────────────────────────────────────

@login_required
def update_task_status(request, pk):
    """
    Allows Boss and Manager to update task status.
    Employee can only change their task to in_progress.
    """
    task = get_object_or_404(Task, pk=pk)
    user = request.user

    # Permission check
    can_update = (
        (user.is_boss and task.created_by == user) or
        (user.is_manager and (task.created_by == user or task.assigned_to == user)) or
        (user.is_employee and task.assigned_to == user)
    )

    if not can_update:
        messages.error(request, 'Нет прав для изменения статуса.')
        return redirect('task_detail', pk=pk)

    if request.method == 'POST':
        form = TaskStatusForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Статус задачи обновлён!')

    return redirect('task_detail', pk=pk)
