from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import User
from django.views.generic import TemplateView
from django.urls import reverse


def home(request):
    return render(request, 'home.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'registration/login.html', {
                'error': 'Usuario o contraseña incorrectos.'
            })
    return render(request, 'registration/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_fbv(request):
    return render(request, 'dashboard.html')


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'


class AdminDashboardView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = 'admin_dashboard.html'
    permission_required = 'accounts.can_view_admin'
    raise_exception = False

    def handle_no_permission(self):
        return redirect('acceso_denegado')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        password_confirm = request.POST['password_confirm']
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')

        if password != password_confirm:
            return render(request, 'registration/signup.html', {
                'error': 'Las contraseñas no coinciden.'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'registration/signup.html', {
                'error': 'El nombre de usuario ya existe.'
            })

        User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            email=email,
        )
        return redirect('login')

    return render(request, 'registration/signup.html')


def acceso_denegado(request):
    return render(request, '403.html')
