from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Appointment

@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related('doctor__user','patient__user').all()
    return render(request, 'appointments/list.html', {'appointments': appointments})
