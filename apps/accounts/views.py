from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.db.models import Q
from .models import User
from .forms import LoginForm, UserCreateForm, UserEditForm, ProfileEditForm
from .decorators import owner_required


def login_view(request):
    if request.user.is_authenticated:
        return redirect('/')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.full_name}!')
            next_url = request.GET.get('next', '/')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'profile_user': request.user})


@login_required
def profile_edit_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileEditForm(instance=user)
    return render(request, 'accounts/profile_edit.html', {'form': form})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully!')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)
    for field in form.fields.values():
        field.widget.attrs['class'] = 'form-control'
    return render(request, 'accounts/change_password.html', {'form': form})


@owner_required
def user_list_view(request):
    query = request.GET.get('q', '')
    role = request.GET.get('role', '')
    users = User.objects.all()
    if query:
        users = users.filter(Q(username__icontains=query) | Q(first_name__icontains=query) |
                             Q(last_name__icontains=query) | Q(email__icontains=query))
    if role:
        users = users.filter(role=role)
    return render(request, 'accounts/user_list.html', {
        'users': users, 'query': query, 'role_filter': role
    })


@owner_required
def user_create_view(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully!')
            return redirect('accounts:user_list')
    else:
        form = UserCreateForm()
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Create User'})


@owner_required
def user_edit_view(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.full_name} updated successfully!')
            return redirect('accounts:user_list')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'accounts/user_form.html', {'form': form, 'title': f'Edit: {user.full_name}'})


@owner_required
def user_delete_view(request, pk):
    user = get_object_or_404(User, pk=pk)
    next_url = request.GET.get('next') or request.POST.get('next') or '/accounts/users/'
    if request.method == 'POST':
        if user == request.user:
            messages.error(request, "You cannot delete yourself.")
        else:
            name = user.full_name
            user.delete()
            messages.success(request, f'User {name} has been deleted.')
        return redirect(next_url)
    return render(request, 'accounts/user_delete.html', {'user_to_delete': user, 'next_url': next_url})


@owner_required
def user_detail_view(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    from apps.attendance.models import AttendanceRecord
    from apps.tasks.models import Task
    from apps.reports.models import DailyReport
    attendance_records = AttendanceRecord.objects.filter(employee=profile_user).order_by('-date')[:10]
    tasks = Task.objects.filter(assigned_to=profile_user).order_by('-assigned_date')[:10]
    reports = DailyReport.objects.filter(employee=profile_user).order_by('-date')[:5]
    return render(request, 'accounts/user_detail.html', {
        'profile_user': profile_user,
        'attendance_records': attendance_records,
        'tasks': tasks,
        'reports': reports,
    })


@login_required
def update_status(request):
    import json
    from django.http import JsonResponse
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            new_status = data.get('status')
            if new_status in ['online', 'break', 'offline']:
                request.user.current_status = new_status
                request.user.save(update_fields=['current_status'])
                return JsonResponse({'status': 'success', 'new_status': new_status})
            return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)
