from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Task, TaskUpdate
from .forms import TaskCreateForm, TaskUpdateForm, TaskEditForm
from apps.accounts.decorators import tl_required


@login_required
def task_list_view(request):
    user = request.user
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')

    if user.is_owner:
        tasks = Task.objects.all().select_related('assigned_to', 'assigned_by')
    elif user.is_team_leader:
        team_ids = user.team_members.values_list('id', flat=True)
        tasks = Task.objects.filter(
            Q(assigned_to_id__in=team_ids) | Q(assigned_by=user)
        ).select_related('assigned_to', 'assigned_by')
    else:
        tasks = Task.objects.filter(assigned_to=user).select_related('assigned_to', 'assigned_by')

    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)

    context = {
        'tasks': tasks,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'status_choices': Task.STATUS_CHOICES,
        'priority_choices': Task.PRIORITY_CHOICES,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_detail_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    user = request.user

    # Permission check
    can_update = (
        user == task.assigned_to or
        user == task.assigned_by or
        user.is_owner
    )

    updates = task.updates.all().select_related('updated_by')

    if request.method == 'POST' and can_update:
        form = TaskUpdateForm(request.POST, request.FILES)
        if form.is_valid():
            update = form.save(commit=False)
            update.task = task
            update.updated_by = user
            update.save()
            if update.new_status:
                task.status = update.new_status
            if update.new_progress is not None:
                task.progress = update.new_progress
            task.save()
            messages.success(request, 'Progress update saved!')
            return redirect('tasks:detail', pk=pk)
    else:
        form = TaskUpdateForm()

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'updates': updates,
        'form': form,
        'can_update': can_update,
    })


@tl_required
def task_create_view(request):
    if request.method == 'POST':
        form = TaskCreateForm(request.POST, tl_user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.assigned_by = request.user
            task.save()
            messages.success(request, f'Task "{task.title}" assigned successfully!')
            return redirect('tasks:list')
    else:
        form = TaskCreateForm(tl_user=request.user, initial={'assigned_date': timezone.localdate()})
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Assign New Task'})


@tl_required
def task_edit_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskEditForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('tasks:detail', pk=pk)
    else:
        form = TaskEditForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task', 'task': task})


@login_required
def task_delete_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    # Check permissions (Owner, TL who assigned it, or TL of the assigned team member)
    is_authorized = request.user.is_owner or task.assigned_by == request.user or (
        request.user.is_team_leader and task.assigned_to.team_leader == request.user
    )
    if not is_authorized:
        messages.error(request, "You do not have permission to delete this task.")
        return redirect('tasks:detail', pk=pk)

    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f'Task "{title}" has been deleted successfully.')
        return redirect('tasks:list')

    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

