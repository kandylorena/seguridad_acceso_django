from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home, name='home'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('dashboard-fbv/', views.dashboard_fbv, name='dashboard_fbv'),
    path('admin-dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('acceso-denegado/', views.acceso_denegado, name='acceso_denegado'),
]
