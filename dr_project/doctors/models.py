from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

SPECIALIZATION_CHOICES = [
    ('Cardiologist', 'Cardiologist'),
    ('Dermatologist', 'Dermatologist'),
    ('Neurologist', 'Neurologist'),
    ('Orthopedic', 'Orthopedic'),
    ('Pediatrician', 'Pediatrician'),
    ('Psychiatrist', 'Psychiatrist'),
    ('General Physician', 'General Physician'),
    ('Gynecologist', 'Gynecologist'),
    ('Oncologist', 'Oncologist'),
    ('ENT Specialist', 'ENT Specialist'),
    ('Ophthalmologist', 'Ophthalmologist'),
    ('Dentist', 'Dentist'),
    ('Urologist', 'Urologist'),
    ('Diabetologist', 'Diabetologist'),
    ('Other', 'Other'),
]

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor')
    specialization = models.CharField(max_length=100, choices=SPECIALIZATION_CHOICES)
    experience = models.IntegerField(default=0)
    fees = models.DecimalField(max_digits=8, decimal_places=2, default=500)
    phone = models.CharField(max_length=15, blank=True)
    bio = models.TextField(blank=True)
    available = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.5)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"

    @property
    def total_appointments(self):
        return self.appointment_set.count()

    @property
    def pending_appointments(self):
        return self.appointment_set.filter(status='PENDING').count()
