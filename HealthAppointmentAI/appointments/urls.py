from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('providers/', views.provider_list, name='provider_list'),
    path('providers/<int:provider_id>/', views.provider_detail, name='provider_detail'),
    path('register/patient/', views.register_patient, name='register_patient'),
    path('register/provider/', views.register_provider, name='register_provider'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('book/<int:provider_id>/', views.book_appointment, name='book_appointment'),
    path('appointment/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('availability/manage/', views.manage_availability, name='manage_availability'),
    path('availability/<int:availability_id>/delete/', views.delete_availability, name='delete_availability'),
    path('api/location-autocomplete/', views.location_autocomplete, name='location_autocomplete'),
    path('export/data/', views.export_data, name='export_data'),
    path('api/provider-match/', views.provider_match, name='provider_match'),
]
