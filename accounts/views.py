
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import RegisterForm


# REGISTRATION
def register(request):

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your Wiss account has been created!'
            )

            return redirect('login')

    else:
        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# LOGIN
def login_view(request):

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()

            profile = getattr(user, 'profile', None)

            if profile is None:
                messages.error(
                    request,
                    'Your account has no assigned role.'
                )
            else:
                login(request, user)

                return redirect('dashboard')

        else:
            messages.error(
                request,
                'Invalid username or password.'
            )

    else:
        form = AuthenticationForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# DASHBOARD REDIRECTION
@login_required
def dashboard(request):

    profile = getattr(request.user, 'profile', None)

    if profile is None:
        messages.error(request, 'No role assigned.')
        return redirect('login')

    if profile.role == 'STUDENT':
        return redirect('student_dashboard')

    elif profile.role == 'TEACHER':
        return redirect('teacher_dashboard')

    return redirect('login')


# STUDENT DASHBOARD
@login_required
def student_dashboard(request):

    if request.user.profile.role != 'STUDENT':
        messages.error(
            request,
            'You cannot access the Student dashboard.'
        )
        return redirect('dashboard')

    return render(
        request,
        'accounts/dashboard.html',
        {'role': 'Student'}
    )


# TEACHER DASHBOARD
@login_required
def teacher_dashboard(request):

    if request.user.profile.role != 'TEACHER':
        messages.error(
            request,
            'You cannot access the Teacher dashboard.'
        )
        return redirect('dashboard')

    return render(
        request,
        'accounts/dashboard.html',
        {'role': 'Teacher'}
    )


# PROFILE
@login_required
def profile(request):

    return render(
        request,
        'accounts/profile.html'
    )


# LOGOUT
@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)

        messages.success(
            request,
            'You have successfully logged out.'
        )

        return redirect('login')

    return redirect('dashboard')
