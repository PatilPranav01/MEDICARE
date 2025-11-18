from django.contrib import admin
from .models import User, Specialty, PatientProfile, ProviderProfile, Availability, Appointment

import csv
from django.http import HttpResponse


def export_as_csv(modeladmin, request, queryset):
    """Admin action to export selected queryset to CSV."""
    meta = queryset.model._meta
    field_names = [field.name for field in meta.fields]

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename={meta.verbose_name_plural}.csv'
    writer = csv.writer(response)
    writer.writerow(field_names)
    for obj in queryset:
        row = [getattr(obj, f) for f in field_names]
        writer.writerow([str(v) for v in row])
    return response

export_as_csv.short_description = "Export selected as CSV"


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'first_name', 'last_name', 'is_active']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    actions = [export_as_csv]


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']
    actions = [export_as_csv]


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'date_of_birth']
    search_fields = ['user__username', 'user__email']
    actions = [export_as_csv]


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialty', 'clinic_address']
    list_filter = ['specialty']
    search_fields = ['user__username', 'user__email', 'clinic_address']
    actions = [export_as_csv]


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ['provider', 'day_of_week', 'start_time', 'end_time', 'is_blocked']
    list_filter = ['day_of_week', 'is_blocked']
    search_fields = ['provider__username']
    actions = [export_as_csv]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'provider', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'start_time']
    search_fields = ['patient__username', 'provider__username']
    date_hierarchy = 'start_time'
    actions = [export_as_csv]

