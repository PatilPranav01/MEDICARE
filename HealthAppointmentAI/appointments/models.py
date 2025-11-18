from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid


class User(AbstractUser):
    PATIENT = 'PATIENT'
    PROVIDER = 'PROVIDER'
    
    ROLE_CHOICES = [
        (PATIENT, 'Patient'),
        (PROVIDER, 'Provider'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=PATIENT)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = 'Specialties'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    insurance_info = models.JSONField(null=True, blank=True)
    
    def __str__(self):
        return f"Patient: {self.user.get_full_name() or self.user.username}"


class ProviderProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='provider_profile')
    specialty = models.ForeignKey(Specialty, on_delete=models.SET_NULL, null=True, related_name='providers')
    bio = models.TextField(blank=True)
    qualifications = models.TextField(blank=True)
    clinic_address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='provider_pictures/', null=True, blank=True)
    # Provider rating (scale 0.0 - 5.0). Added to support provider ranking in searches.
    rating = models.FloatField(default=4.5)
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"


class Availability(models.Model):
    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    provider = models.ForeignKey(User, on_delete=models.CASCADE, related_name='availabilities', limit_choices_to={'role': 'PROVIDER'})
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_blocked = models.BooleanField(default=False)
    
    class Meta:
        verbose_name_plural = 'Availabilities'
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.provider.username} - {self.get_day_of_week_display()} {self.start_time} to {self.end_time}"


class Appointment(models.Model):
    BOOKED = 'BOOKED'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'
    
    STATUS_CHOICES = [
        (BOOKED, 'Booked'),
        (COMPLETED, 'Completed'),
        (CANCELLED, 'Cancelled'),
    ]
    
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='patient_appointments', limit_choices_to={'role': 'PATIENT'})
    provider = models.ForeignKey(User, on_delete=models.CASCADE, related_name='provider_appointments', limit_choices_to={'role': 'PROVIDER'})
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=BOOKED)
    notes = models.TextField(blank=True)
    ai_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_time']
    
    def __str__(self):
        return f"Appointment: {self.patient.username} with {self.provider.username} on {self.start_time}"

