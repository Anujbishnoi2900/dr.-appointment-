from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
from doctors.models import Doctor
from patients.models import Patient
from appointments.models import Appointment

def home(request):
    doctors = Doctor.objects.filter(available=True)[:6]
    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    total_appointments = Appointment.objects.count()
    return render(request, 'home.html', {
        'doctors': doctors,
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
    })

def about(request):
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')

def contact(request):
    return render(request, 'contact.html')

def login_view(request):
    if request.user.is_authenticated:
        return _role_redirect(request.user)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return _role_redirect(user)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')

def _role_redirect(user):
    if user.role == 'DOCTOR':
        return redirect('doctor_dashboard')
    elif user.role == 'PATIENT':
        return redirect('patient_dashboard')
    elif user.role == 'ADMIN' or user.is_superuser:
        return redirect('admin_dashboard')
    return redirect('home')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        role = request.POST.get('role', 'PATIENT')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'register.html')

        user = User.objects.create_user(
            username=username, email=email,
            first_name=first_name, last_name=last_name,
            password=password, role=role
        )

        if role == 'DOCTOR':
            specialization = request.POST.get('specialization', 'General Physician')
            experience = request.POST.get('experience', 0)
            fees = request.POST.get('fees', 500)
            phone = request.POST.get('phone', '')
            Doctor.objects.create(user=user, specialization=specialization, experience=experience, fees=fees, phone=phone)
        elif role == 'PATIENT':
            age = request.POST.get('age', 0)
            phone = request.POST.get('phone', '')
            gender = request.POST.get('gender', 'Other')
            Patient.objects.create(user=user, age=age, phone=phone, gender=gender)

        messages.success(request, 'Account created! Please login.')
        return redirect('login')
    return render(request, 'register.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')

# ─── CUSTOM ADMIN DASHBOARD ───────────────────────────────────────────────────
def admin_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'ADMIN' and not request.user.is_superuser:
            messages.error(request, 'Access denied. Admin only.')
            return redirect('home')
        return func(request, *args, **kwargs)
    return wrapper

@admin_required
def admin_dashboard(request):
    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    total_appointments = Appointment.objects.count()
    pending = Appointment.objects.filter(status='PENDING').count()
    confirmed = Appointment.objects.filter(status='CONFIRMED').count()
    cancelled = Appointment.objects.filter(status='CANCELLED').count()
    completed = Appointment.objects.filter(status='COMPLETED').count()
    recent_appointments = Appointment.objects.select_related('doctor__user', 'patient__user').order_by('-created_at')[:10]
    recent_doctors = Doctor.objects.select_related('user').order_by('-created_at')[:5]
    recent_patients = Patient.objects.select_related('user').order_by('-created_at')[:5]
    return render(request, 'admin_panel/dashboard.html', {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'pending': pending, 'confirmed': confirmed,
        'cancelled': cancelled, 'completed': completed,
        'recent_appointments': recent_appointments,
        'recent_doctors': recent_doctors,
        'recent_patients': recent_patients,
    })

@admin_required
def admin_doctors(request):
    q = request.GET.get('q', '')
    doctors = Doctor.objects.select_related('user').all()
    if q:
        doctors = doctors.filter(user__username__icontains=q) | doctors.filter(user__first_name__icontains=q) | doctors.filter(specialization__icontains=q)
    return render(request, 'admin_panel/doctors.html', {'doctors': doctors, 'q': q})

@admin_required
def admin_add_doctor(request):
    from doctors.models import SPECIALIZATION_CHOICES
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        specialization = request.POST.get('specialization')
        experience = request.POST.get('experience', 0)
        fees = request.POST.get('fees', 500)
        phone = request.POST.get('phone', '')
        bio = request.POST.get('bio', '')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        else:
            user = User.objects.create_user(username=username, email=email,
                first_name=first_name, last_name=last_name, password=password, role='DOCTOR')
            Doctor.objects.create(user=user, specialization=specialization, experience=experience,
                fees=fees, phone=phone, bio=bio)
            messages.success(request, f'Doctor {first_name} {last_name} added successfully.')
            return redirect('admin_doctors')
    from doctors.models import SPECIALIZATION_CHOICES
    return render(request, 'admin_panel/add_doctor.html', {'specializations': SPECIALIZATION_CHOICES})

@admin_required
def admin_edit_doctor(request, pk):
    from django.shortcuts import get_object_or_404
    from doctors.models import SPECIALIZATION_CHOICES
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doctor.user.first_name = request.POST.get('first_name', doctor.user.first_name)
        doctor.user.last_name = request.POST.get('last_name', doctor.user.last_name)
        doctor.user.email = request.POST.get('email', doctor.user.email)
        doctor.user.save()
        doctor.specialization = request.POST.get('specialization', doctor.specialization)
        doctor.experience = request.POST.get('experience', doctor.experience)
        doctor.fees = request.POST.get('fees', doctor.fees)
        doctor.phone = request.POST.get('phone', doctor.phone)
        doctor.bio = request.POST.get('bio', doctor.bio)
        doctor.available = 'available' in request.POST
        doctor.save()
        messages.success(request, 'Doctor updated successfully.')
        return redirect('admin_doctors')
    return render(request, 'admin_panel/edit_doctor.html', {'doctor': doctor, 'specializations': SPECIALIZATION_CHOICES})

@admin_required
def admin_delete_doctor(request, pk):
    from django.shortcuts import get_object_or_404
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doctor.user.delete()
        messages.success(request, 'Doctor deleted.')
        return redirect('admin_doctors')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': doctor, 'type': 'Doctor'})

@admin_required
def admin_patients(request):
    q = request.GET.get('q', '')
    patients = Patient.objects.select_related('user').all()
    if q:
        patients = patients.filter(user__username__icontains=q) | patients.filter(user__first_name__icontains=q)
    return render(request, 'admin_panel/patients.html', {'patients': patients, 'q': q})

@admin_required
def admin_appointments(request):
    from django.core.paginator import Paginator
    q = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    appointments = Appointment.objects.select_related('doctor__user', 'patient__user').all()
    if q:
        appointments = appointments.filter(doctor__user__username__icontains=q) | appointments.filter(patient__user__username__icontains=q)
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    paginator = Paginator(appointments, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'admin_panel/appointments.html', {
        'appointments': page, 'q': q, 'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    })

@admin_required
def admin_update_appointment(request, pk):
    from django.shortcuts import get_object_or_404
    appt = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appt.status = request.POST.get('status', appt.status)
        appt.doctor_notes = request.POST.get('doctor_notes', appt.doctor_notes)
        appt.save()
        messages.success(request, 'Appointment updated.')
    return redirect('admin_appointments')

@admin_required
def admin_users(request):
    q = request.GET.get('q', '')
    role_filter = request.GET.get('role', '')
    users = User.objects.all()
    if q:
        users = users.filter(username__icontains=q) | users.filter(email__icontains=q)
    if role_filter:
        users = users.filter(role=role_filter)
    return render(request, 'admin_panel/users.html', {'users': users, 'q': q, 'role_filter': role_filter})
