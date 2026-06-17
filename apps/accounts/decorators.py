from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def owner_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_owner:
            messages.error(request, 'Access denied. Owner privileges required.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def tl_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not (request.user.is_team_leader or request.user.is_owner):
            messages.error(request, 'Access denied. Team Leader privileges required.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def employee_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper
