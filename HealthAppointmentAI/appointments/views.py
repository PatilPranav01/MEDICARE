from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from .models import User, Specialty, ProviderProfile, Appointment, PatientProfile, Availability
from .forms import PatientRegistrationForm, ProviderRegistrationForm, PatientProfileForm, ProviderProfileForm, AppointmentBookingForm
import uuid
from django.http import HttpResponseForbidden, HttpResponseBadRequest, HttpResponse, JsonResponse
from django.core import serializers
import csv
import io
import datetime as _datetime
import uuid as _uuid


def home(request):
    specialties = Specialty.objects.all()[:6]
    providers = ProviderProfile.objects.select_related('user', 'specialty').all()[:8]
    return render(request, 'home.html', {
        'specialties': specialties,
        'providers': providers
    })


@login_required
def dashboard(request):
    if request.user.role == 'PATIENT':
        appointments = Appointment.objects.filter(patient=request.user).select_related('provider', 'provider__provider_profile')
        return render(request, 'patient_dashboard.html', {'appointments': appointments})
    elif request.user.role == 'PROVIDER':
        appointments = Appointment.objects.filter(provider=request.user).select_related('patient')
        return render(request, 'provider_dashboard.html', {'appointments': appointments})
    return redirect('home')


def provider_list(request):
    providers = ProviderProfile.objects.select_related('user', 'specialty').all()

    search_query = request.GET.get('search', '').strip()
    specialty_filter = request.GET.get('specialty', '').strip()
    location_filter = request.GET.get('location', '').strip()

    if search_query:
        # split query into tokens and search across first/last name and clinic_address for each token
        tokens = [t for t in search_query.split() if t]
        q = Q()
        for tok in tokens:
            q &= (Q(user__first_name__icontains=tok) | Q(user__last_name__icontains=tok) | Q(clinic_address__icontains=tok))
        providers = providers.filter(q)

    if location_filter:
        providers = providers.filter(clinic_address__icontains=location_filter)

    if specialty_filter:
        providers = providers.filter(specialty_id=specialty_filter)
    
    specialties = Specialty.objects.all()
    
    return render(request, 'provider_list.html', {
        'providers': providers,
        'specialties': specialties,
        'search_query': search_query,
        'specialty_filter': specialty_filter,
        'location_filter': location_filter,
    })


def provider_detail(request, provider_id):
    provider_profile = get_object_or_404(
        ProviderProfile.objects.select_related('user', 'specialty'),
        user_id=provider_id
    )
    availabilities = provider_profile.user.availabilities.all()
    return render(request, 'provider_detail.html', {
        'provider': provider_profile,
        'availabilities': availabilities
    })


def register_patient(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your patient account has been created.')
            return redirect('dashboard')
    else:
        form = PatientRegistrationForm()
    return render(request, 'register_patient.html', {'form': form})


def register_provider(request):
    if request.method == 'POST':
        form = ProviderRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your provider account has been created.')
            return redirect('dashboard')
    else:
        form = ProviderRegistrationForm()
    return render(request, 'register_provider.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile_edit(request):
    if request.user.role == 'PATIENT':
        profile, _ = PatientProfile.objects.get_or_create(user=request.user)
        if request.method == 'POST':
            form = PatientProfileForm(request.POST, instance=profile)
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('dashboard')
        else:
            form = PatientProfileForm(instance=profile)
        return render(request, 'edit_profile.html', {'form': form})
    
    elif request.user.role == 'PROVIDER':
        profile, _ = ProviderProfile.objects.get_or_create(user=request.user)
        if request.method == 'POST':
            form = ProviderProfileForm(request.POST, request.FILES, instance=profile)
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('dashboard')
        else:
            form = ProviderProfileForm(instance=profile)
        return render(request, 'edit_profile.html', {'form': form})
    
    return redirect('home')


@login_required
def book_appointment(request, provider_id):
    if request.user.role != 'PATIENT':
        messages.error(request, 'Only patients can book appointments.')
        return redirect('provider_list')
    
    provider = get_object_or_404(User, id=provider_id, role='PROVIDER')
    
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.provider = provider
            appointment.status = Appointment.BOOKED
            
            start_time = appointment.start_time
            end_time = appointment.end_time
            
            overlapping = Appointment.objects.filter(
                provider=provider,
                status=Appointment.BOOKED,
                start_time__lt=end_time,
                end_time__gt=start_time
            ).exists()
            
            if overlapping:
                messages.error(request, 'This time slot is already booked. Please select another time.')
                return render(request, 'book_appointment.html', {
                    'form': form,
                    'provider': provider,
                    'availabilities': provider.availabilities.filter(is_blocked=False)
                })
            
            day_of_week = start_time.weekday()
            available = provider.availabilities.filter(
                day_of_week=day_of_week,
                start_time__lte=start_time.time(),
                end_time__gte=end_time.time(),
                is_blocked=False
            ).exists()
            
            if not available:
                messages.error(request, 'Provider is not available at this time. Please check the availability schedule.')
                return render(request, 'book_appointment.html', {
                    'form': form,
                    'provider': provider,
                    'availabilities': provider.availabilities.filter(is_blocked=False)
                })
            
            appointment.save()
            messages.success(request, f'Appointment booked with Dr. {provider.get_full_name()}!')
            return redirect('dashboard')
    else:
        form = AppointmentBookingForm()
    
    availabilities = provider.availabilities.filter(is_blocked=False)
    return render(request, 'book_appointment.html', {
        'form': form,
        'provider': provider,
        'availabilities': availabilities
    })


@login_required
@require_http_methods(["POST"])
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    if request.user != appointment.patient and request.user != appointment.provider:
        messages.error(request, 'You do not have permission to cancel this appointment.')
        return redirect('dashboard')
    
    appointment.status = Appointment.CANCELLED
    appointment.save()
    messages.success(request, 'Appointment cancelled successfully.')
    return redirect('dashboard')


def location_autocomplete(request):
    """Return location suggestions based on provider clinic addresses."""
    import re
    
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse([], safe=False)

    # Direct contains match on clinic_address
    qs = ProviderProfile.objects.filter(clinic_address__icontains=q).values_list('clinic_address', flat=True).distinct()[:10]
    suggestions = [s for s in qs if s]

    if not suggestions:
        # Fallback: split addresses into meaningful parts and match
        parts = set()
        for addr in ProviderProfile.objects.all().values_list('clinic_address', flat=True):
            if not addr:
                continue
            for p in re_split(addr):
                if q.lower() in p.lower():
                    parts.add(p)
        suggestions = list(parts)[:10]

    return JsonResponse(suggestions, safe=False)


@login_required
def export_data(request):
    """Staff-only endpoint to export seeded data.

    Query params:
      - format: 'json' (default) or 'csv'
      - model: optional model name to export only that model (User, Specialty, ProviderProfile, Availability, PatientProfile, Appointment, AIChatHistory)
    """
    if not request.user.is_staff:
        return HttpResponseForbidden('Staff only')

    fmt = request.GET.get('format', 'json')
    model = request.GET.get('model')

    model_map = {
        'User': User,
        'Specialty': Specialty,
        'ProviderProfile': ProviderProfile,
        'Availability': Availability,
        'PatientProfile': PatientProfile,
        'Appointment': Appointment,
        'AIChatHistory': AIChatHistory,
    }

    def serialize_queryset(qs):
        rows = list(qs.values())
        # convert non-serializable types
        for row in rows:
            for k, v in list(row.items()):
                if isinstance(v, (_datetime.datetime, _datetime.date, _datetime.time)):
                    row[k] = v.isoformat()
                elif isinstance(v, _uuid.UUID):
                    row[k] = str(v)
        return rows

    if fmt == 'json':
        if model:
            model_cls = model_map.get(model)
            if not model_cls:
                return HttpResponseBadRequest('Unknown model')
            qs = model_cls.objects.all()
            return JsonResponse(serialize_queryset(qs), safe=False)

        # full export
        data = {name: serialize_queryset(cls.objects.all()) for name, cls in model_map.items()}
        return JsonResponse(data)

    if fmt == 'csv':
        if not model:
            return HttpResponseBadRequest('Specify ?model=ModelName for CSV export')
        model_cls = model_map.get(model)
        if not model_cls:
            return HttpResponseBadRequest('Unknown model')
        qs = model_cls.objects.all()
        rows = list(qs.values())
        if not rows:
            return HttpResponse('No data', content_type='text/plain')

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for r in rows:
            writer.writerow({k: (str(v) if v is not None else '') for k, v in r.items()})
        resp = HttpResponse(output.getvalue(), content_type='text/csv')
        resp['Content-Disposition'] = f'attachment; filename="{model}.csv"'
        return resp

    return HttpResponseBadRequest('Unsupported format')


@csrf_exempt
@require_http_methods(["POST"])
def provider_match(request):
    """Map symptoms -> suggested specialties -> top 3 providers by location and rating.

    POST JSON: {"symptoms": "...", "location": "optional location token"}
    """
    try:
        body = json.loads(request.body)
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')

    symptoms = (body.get('symptoms') or '').lower()
    location = (body.get('location') or '').lower()

    # simple keyword -> specialty mapping
    symptom_map = {
        'fever': ['General Practice', 'Infectious Disease', 'Pediatrics'],
        'cough': ['Pulmonology', 'General Practice'],
        'rash': ['Dermatology'],
        'headache': ['Neurology', 'General Practice'],
        'chest pain': ['Cardiology', 'Emergency Medicine'],
        'stomach': ['Gastroenterology'],
        'anxiety': ['Psychiatry'],
    }

    suggested = []
    for k, v in symptom_map.items():
        if k in symptoms:
            suggested.extend(v)

    # fallback: include general practice
    if not suggested:
        suggested = ['General Practice']

    # dedupe and keep order
    seen = set()
    suggested = [s for s in suggested if not (s in seen or seen.add(s))]

    # find specialties that match suggested names
    specialties_qs = Specialty.objects.filter(name__in=suggested)
    specialties_list = list(specialties_qs.values_list('name', flat=True))

    # collect top providers per specialty, filtered by location if provided
    providers_out = []
    for spec in specialties_list:
        qs = ProviderProfile.objects.select_related('user', 'specialty').filter(specialty__name=spec)
        if location:
            qs = qs.filter(clinic_address__icontains=location)
        qs = qs.order_by('-rating')[:3]
        for p in qs:
            providers_out.append({
                'id': p.user.id,
                'name': p.user.get_full_name() or p.user.username,
                'specialty': p.specialty.name if p.specialty else None,
                'clinic_address': p.clinic_address,
                'rating': p.rating,
            })

    # if not enough providers found, expand search ignoring location
    if len(providers_out) < 3:
        qs = ProviderProfile.objects.select_related('user', 'specialty').all().order_by('-rating')[:3]
        providers_out = providers_out + [
            {
                'id': p.user.id,
                'name': p.user.get_full_name() or p.user.username,
                'specialty': p.specialty.name if p.specialty else None,
                'clinic_address': p.clinic_address,
                'rating': p.rating,
            } for p in qs if p.user.id not in [x['id'] for x in providers_out]
        ]

    return JsonResponse({'specialties': specialties_list, 'providers': providers_out[:3]})


@login_required
def manage_availability(request):
    if request.user.role != 'PROVIDER':
        messages.error(request, 'Only providers can manage availability.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        day_of_week = request.POST.get('day_of_week')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        
        if day_of_week and start_time and end_time:
            Availability.objects.create(
                provider=request.user,
                day_of_week=int(day_of_week),
                start_time=start_time,
                end_time=end_time,
                is_blocked=False
            )
            messages.success(request, 'Availability added successfully!')
        return redirect('manage_availability')
    
    availabilities = Availability.objects.filter(provider=request.user)
    return render(request, 'manage_availability.html', {
        'availabilities': availabilities,
        'days': Availability.DAYS_OF_WEEK
    })


@login_required
@require_http_methods(["POST"])
def delete_availability(request, availability_id):
    if request.user.role != 'PROVIDER':
        messages.error(request, 'Only providers can manage availability.')
        return redirect('dashboard')
    
    availability = get_object_or_404(Availability, id=availability_id, provider=request.user)
    availability.delete()
    messages.success(request, 'Availability deleted successfully.')
    return redirect('manage_availability')
