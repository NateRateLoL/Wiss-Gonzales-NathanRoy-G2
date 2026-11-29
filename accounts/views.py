
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from .forms import RegisterForm, UserUpdateForm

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
    profile = getattr(request.user, 'profile', None)

    if profile is None or profile.role != 'STUDENT':
        messages.error(request, 'You cannot access the Student dashboard.')
        return redirect('dashboard')

    return redirect('router_dashboard')


# TEACHER DASHBOARD
@login_required
def teacher_dashboard(request):
    profile = getattr(request.user, 'profile', None)

    if profile is None or profile.role != 'TEACHER':
        messages.error(
            request,
            'You cannot access the Teacher dashboard.'
        )
        return redirect('dashboard')

    return redirect('router_dashboard')

# PROFILE
@login_required
def profile(request):

    user = request.user

    if request.method == 'POST':

        user_form = UserUpdateForm(
            request.POST,
            instance=user
        )

        password_form = PasswordChangeForm(
            user,
            request.POST
        ) if request.POST.get('change_password') else None

        if password_form:
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, user)

                messages.success(
                    request,
                    'Your password has been changed successfully!'
                )

                return redirect('profile')

        elif user_form.is_valid():
            user_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('profile')

    else:
        user_form = UserUpdateForm(instance=user)
        password_form = None

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'password_form': password_form,
            'profile': getattr(user, 'profile', None)
        }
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

def custom_404(request, exception):
    return render(request, 'accounts/404.html', status=404)


def custom_500(request):
    return render(request, 'accounts/500.html', status=500)