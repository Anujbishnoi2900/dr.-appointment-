from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Doctor
from appointments.models import Appointment
from functools import wraps

def doctor_required(func):
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'DOCTOR':
            messages.error(request, 'Access denied. Doctor accounts only.')
            return redirect('home')
        return func(request, *args, **kwargs)
    return wrapper

def doctor_list(request):
    q = request.GET.get('q', '')
    spec = request.GET.get('spec', '')
    doctors = Doctor.objects.filter(available=True).select_related('user')
    if q:
        doctors = doctors.filter(user__first_name__icontains=q) | doctors.filter(user__last_name__icontains=q) | doctors.filter(specialization__icontains=q)
    if spec:
        doctors = doctors.filter(specialization=spec)
    specializations = Doctor.objects.values_list('specialization', flat=True).distinct()
    return render(request, 'doctors/doctor_list.html', {'doctors': doctors, 'q': q, 'spec': spec, 'specializations': specializations})

def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    return render(request, 'doctors/doctor_detail.html', {'doctor': doctor})

@doctor_required
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    appointments = Appointment.objects.filter(doctor=doctor).select_related('patient__user').order_by('-date', '-time')
    pending = appointments.filter(status='PENDING')
    confirmed = appointments.filter(status='CONFIRMED')
    completed = appointments.filter(status='COMPLETED')
    cancelled = appointments.filter(status='CANCELLED')
    return render(request, 'doctors/doctor_dashboard.html', {
        'doctor': doctor,
        'appointments': appointments[:10],
        'total': appointments.count(),
        'pending_count': pending.count(),
        'confirmed_count': confirmed.count(),
        'completed_count': completed.count(),
        'cancelled_count': cancelled.count(),
    })

@doctor_required
def doctor_appointments(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    status_filter = request.GET.get('status', '')
    appointments = Appointment.objects.filter(doctor=doctor).select_related('patient__user')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    return render(request, 'doctors/appointments.html', {
        'appointments': appointments, 'doctor': doctor, 'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    })

@doctor_required
def doctor_update_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, doctor__user=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        doctor_notes = request.POST.get('doctor_notes', '')
        appt.status = new_status
        appt.doctor_notes = doctor_notes
        appt.save()
        messages.success(request, f'Appointment status updated to {new_status}.')
    return redirect('doctor_appointments')

@doctor_required
def doctor_profile(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()
        doctor.specialization = request.POST.get('specialization', doctor.specialization)
        doctor.experience = request.POST.get('experience', doctor.experience)
        doctor.fees = request.POST.get('fees', doctor.fees)
        doctor.phone = request.POST.get('phone', doctor.phone)
        doctor.bio = request.POST.get('bio', doctor.bio)
        doctor.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('doctor_profile')
    from .models import SPECIALIZATION_CHOICES
    return render(request, 'doctors/profile.html', {'doctor': doctor, 'specializations': SPECIALIZATION_CHOICES})
