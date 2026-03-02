from django.urls import path
from django.contrib.auth import views as auth_views
from .views import home, register, create_application, base_view, StaffDashboardView, staff_edit_application, application_detail, profile_edit

urlpatterns = [
    path('', base_view, name='base'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='base'), name='logout'),
    path('register/', register, name='register'),
    path('home/', home, name='home'),
    path('create/', create_application, name='create_application'),
    path('staff/', StaffDashboardView.as_view(), name='staff_dashboard'),
    path('staff_application/<int:pk>/', staff_edit_application, name='staff_edit_application'),
    path('application/<int:pk>/', application_detail, name='application_detail'),
    path('profile/edit/', profile_edit, name='profile_edit'),
]

