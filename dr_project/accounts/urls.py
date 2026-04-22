from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    # Custom Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/doctors/', views.admin_doctors, name='admin_doctors'),
    path('admin-dashboard/doctors/add/', views.admin_add_doctor, name='admin_add_doctor'),
    path('admin-dashboard/doctors/<int:pk>/edit/', views.admin_edit_doctor, name='admin_edit_doctor'),
    path('admin-dashboard/doctors/<int:pk>/delete/', views.admin_delete_doctor, name='admin_delete_doctor'),
    path('admin-dashboard/patients/', views.admin_patients, name='admin_patients'),
    path('admin-dashboard/appointments/', views.admin_appointments, name='admin_appointments'),
    path('admin-dashboard/appointments/<int:pk>/update/', views.admin_update_appointment, name='admin_update_appointment'),
    path('admin-dashboard/users/', views.admin_users, name='admin_users'),
]
