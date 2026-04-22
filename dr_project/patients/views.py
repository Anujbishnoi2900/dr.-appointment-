from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from functools import wraps
from .models import Patient
from doctors.models import Doctor
from appointments.models import Appointment

def patient_required(func):
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'PATIENT':
            messages.error(request, 'Access denied. Patient accounts only.')
            return redirect('home')
        return func(request, *args, **kwargs)
    return wrapper

@patient_required
def patient_dashboard(request):
    patient = get_object_or_404(Patient, user=request.user)
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user').order_by('-date')
    pending = appointments.filter(status='PENDING').count()
    confirmed = appointments.filter(status='CONFIRMED').count()
    completed = appointments.filter(status='COMPLETED').count()
    cancelled = appointments.filter(status='CANCELLED').count()
    return render(request, 'patients/dashboard.html', {
        'patient': patient,
        'appointments': appointments[:5],
        'total': appointments.count(),
        'pending': pending, 'confirmed': confirmed,
        'completed': completed, 'cancelled': cancelled,
    })

@patient_required
def book_appointment(request):
    patient = get_object_or_404(Patient, user=request.user)
    doctors = Doctor.objects.filter(available=True).select_related('user')
    spec = request.GET.get('spec', '')
    if spec:
        doctors = doctors.filter(specialization=spec)
    specializations = Doctor.objects.values_list('specialization', flat=True).distinct()

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        date = request.POST.get('date')
        time = request.POST.get('time')
        notes = request.POST.get('notes', '')
        doctor = get_object_or_404(Doctor, pk=doctor_id)
        Appointment.objects.create(
            doctor=doctor, patient=patient,
            date=date, time=time, notes=notes, status='PENDING'
        )
        messages.success(request, f'Appointment booked with Dr. {doctor}!')
        return redirect('my_appointments')
    return render(request, 'patients/book_appointment.html', {
        'doctors': doctors, 'specializations': specializations, 'spec': spec
    })

@patient_required
def my_appointments(request):
    patient = get_object_or_404(Patient, user=request.user)
    status_filter = request.GET.get('status', '')
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    return render(request, 'patients/my_appointments.html', {
        'appointments': appointments, 'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    })

@patient_required
def cancel_appointment(request, pk):
    patient = get_object_or_404(Patient, user=request.user)
    appt = get_object_or_404(Appointment, pk=pk, patient=patient)
    if appt.status in ('PENDING', 'CONFIRMED'):
        appt.status = 'CANCELLED'
        appt.save()
        messages.success(request, 'Appointment cancelled successfully.')
    else:
        messages.error(request, 'This appointment cannot be cancelled.')
    return redirect('my_appointments')

@patient_required
def patient_profile(request):
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()
        patient.age = request.POST.get('age', patient.age)
        patient.phone = request.POST.get('phone', patient.phone)
        patient.gender = request.POST.get('gender', patient.gender)
        patient.blood_group = request.POST.get('blood_group', patient.blood_group)
        patient.address = request.POST.get('address', patient.address)
        patient.emergency_contact = request.POST.get('emergency_contact', patient.emergency_contact)
        patient.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('patient_profile')
    return render(request, 'patients/profile.html', {'patient': patient})
